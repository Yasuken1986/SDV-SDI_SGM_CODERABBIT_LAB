"""C2: consenso de cinco máscaras proyectadas por canal, con archivos locales."""

import argparse
import json
import shutil
from functools import cache
from pathlib import Path

import numpy as np
import soundfile as sf

from experimentos.consenso_1 import consenso as c1
from experimentos.consenso_2 import huber, tukey

TARGET_SCOPE = {"sdv": "instrumental_full", "sdi": "full_vocal_with_reverb"}
SPECIALIST = {"sdv": "142", "sdi": "143"}
CONFIG_KEYS = {"fusion_domain", "mask_extraction_mode", "robust_method", "stft_params", "epsilon"}


def median_mask(masks):
    """Aggregate the third order statistic across models, per bin."""
    return np.median(masks, axis=0)


def projected(transform, mix, guides, epsilon, *, sigma_min=None, diagnostics=None, estimator=huber):
    output = np.empty_like(mix)
    for channel in range(2):
        x = transform.pad_signal(mix[:, channel])
        stems = [transform.pad_signal(stem[:, channel]) for stem in guides]
        result = np.zeros(transform.length)
        for start in transform.offsets:
            spectrum = transform.analyze(x, start)
            denominator = np.abs(spectrum) ** 2 + epsilon
            masks = [np.clip((transform.analyze(stem, start) * spectrum.conj()).real
                             / denominator, 0, 1) for stem in stems]
            if sigma_min is None:
                mask = median_mask(masks)
            else:
                mask = estimator.aggregate(masks, sigma_min, diagnostics["LR"[channel]])
            transform.accumulate(result, start, (1 - mask) * spectrum)
        output[:, channel] = transform.crop(result)
    return output


def load_branch(root, rows, branch, mix_info, reviews):
    c1.require(len(rows) == 5, "Core-5 requiere exactamente cinco estimaciones por rama")
    ids, audio_hashes, models, jobs = set(), set(), set(), set()
    inputs, guides = [], []
    for item in rows:
        row = c1.mapping(item, "entrada")
        name = c1.field(row, "id")
        c1.require(name not in ids, f"{name}: ID repetido dentro de la rama")
        ids.add(name)
        model = c1.field(row, "model_id")
        job = c1.field(row, "mvsep_job_id")
        c1.require(row.get("branch") == branch and row.get("role") == c1.ROLES[branch]
                   and row.get("domain_origin") == "waveform_file", f"{name}: rama, rol u origen incompatible")
        c1.require(row.get("target_scope") == TARGET_SCOPE[branch], f"{name}: target_scope incompatible")
        config = c1.mapping(row.get("mvsep_config"), "mvsep_config")
        if model == "M05_HYPERACE":
            opt = config.get("add_opt1")
            valid = (set(config) == {"mvsep_sep_type", "add_opt1"}
                     and type(config["mvsep_sep_type"]) is int and config["mvsep_sep_type"] == 40
                     and type(opt) in (int, str) and str(opt) == SPECIALIST[branch])
        else:
            valid = c1.core4_config_valid(model, config) and row.get("model_name") == c1.CORE4.get(model)
        c1.require(valid, f"{name}: modelo o configuración incompatible con Core-5")
        c1.require(model not in models and job not in jobs, f"{name}: modelo o trabajo duplicado")
        models.add(model)
        jobs.add(job)
        _, audio, info = c1.audio(root, row)
        c1.require(info["sha256"] not in audio_hashes, f"{name}: SHA-256 de audio repetido dentro de la rama")
        audio_hashes.add(info["sha256"])
        c1.require(info["sha256"] != mix_info["sha256"], f"{name}: coincide con el Mix")
        c1.require(all(info[key] == mix_info[key] for key in ("sample_rate", "frames")),
                   f"{name}: frecuencia o longitud incompatible con el Mix")
        link = c1.evidence(root, row, info, mix_info, c1.ROLES[branch], reviews)
        inputs.append({"id": name, "file_path": c1.field(row, "file_path"),
                       "target_scope": row["target_scope"], "audio": info, "provenance": link})
        guides.append(audio)
    # With five distinct IDs drawn from exactly five allowed slots, all are present.
    return inputs, guides


def render_branch(config, mix, guides, state):
    method = config.get("robust_method")
    iterative = method in ("huber_irls", "tukey_biweight")
    keys = CONFIG_KEYS | {"sigma_min"} if iterative else CONFIG_KEYS
    c1.require(set(config) == keys and config["fusion_domain"] == "mask_stft"
               and config["mask_extraction_mode"] == "projected_real"
               and (method == "median" or iterative),
               "se requiere mask_stft/projected_real con median, huber_irls o tukey_biweight (IRLS requiere sigma_min)")
    sigma_min = None
    if iterative:
        sigma_min = c1.number(config["sigma_min"], "sigma_min")
        c1.require(sigma_min > 0, "sigma_min debe ser estrictamente positivo")
    params = c1.mapping(config["stft_params"], "stft_params")
    c1.require(set(params) == {"n_fft", "hop_length", "analysis_window", "synthesis_window",
                               "center_padding"}, "stft_params incompletos o desconocidos")
    epsilon = c1.number(config["epsilon"], "epsilon")
    c1.require(epsilon > 0, "epsilon de potencia debe ser positivo")
    transform = c1.Transform(params, len(mix))
    state["stft_geometry"] = {"padding_each_edge": transform.pad, "crop_frames": transform.frames,
                             "cola": True, "nola": True}
    state["roundtrip"] = {}
    transform.roundtrip(mix, state["roundtrip"])
    if sigma_min is None:
        return projected(transform, mix, guides, epsilon)
    if method == "tukey_biweight":
        diagnostics = {channel: dict.fromkeys(tukey.COUNTERS, 0) for channel in "LR"}
        state[method] = {
            "c": tukey.C, "mad_factor": tukey.MAD_FACTOR, "prior": [tukey.PRIOR] * 5,
            "sigma_min": sigma_min, "max_iters": tukey.MAX_ITERS, "tol": tukey.TOL,
            "den_eps": tukey.DEN_EPS, "channels": diagnostics,
        }
        return projected(transform, mix, guides, epsilon, sigma_min=sigma_min,
                         diagnostics=diagnostics, estimator=tukey)
    diagnostics = {channel: dict.fromkeys(huber.COUNTERS, 0) for channel in "LR"}
    state["huber_irls"] = {
        "delta": huber.DELTA, "mad_factor": huber.MAD_FACTOR, "prior": [huber.PRIOR] * 5,
        "sigma_min": sigma_min, "max_iters": huber.MAX_ITERS, "tol": huber.TOL,
        "den_eps": huber.DEN_EPS, "channels": diagnostics,
    }
    return projected(transform, mix, guides, epsilon, sigma_min=sigma_min, diagnostics=diagnostics)


def render(config_path, output_dir, *, trusted_review_path=None):
    target = Path(output_dir)
    branches = {name: {"status": "NOT_EXECUTED"} for name in c1.ROLES}
    report = {"consensus": "C2", "profile": "core5", "status": "BLOCKED",
              "configuration_sha256": None, "mix_original": None, "branches": branches,
              "alignment_limit": "Acreditación documental; no garantiza alineación acústica.",
              "validation": {"real_audio": "NOT_EXECUTED", "C7": "NOT_EXECUTED"}}
    manifests, configs, outputs = {}, {}, {}
    mix = None
    try:
        source = Path(config_path).resolve(strict=True)
        root = source.parent
        raw = source.read_bytes()
        report["configuration_sha256"] = c1.digest(raw)
        config = c1.parse(raw, "configuración")
        c1.require(set(config) <= {"profile", "mix_original", "branch_sdv", "branch_sdi"}
                   and config.get("profile") == "core5", "se requiere profile=core5")
        descriptor = c1.mapping(config.get("mix_original"), "Mix")
        _, mix, info = c1.audio(root, descriptor)
        report["mix_original"] = {**info, "file_path": c1.field(descriptor, "file_path")}
        report["validation"]["mix_integrity"] = "PASS"
    except (c1.Blocked, OSError, sf.LibsndfileError) as exc:
        for state in branches.values():
            state.update(status="BLOCKED", reason=str(exc))
    else:
        for branch, state in branches.items():
            try:
                spec = c1.mapping(config.get("branch_" + branch), branch)
                c1.require(set(spec) == {"manifest", "config"}, "rama requiere manifest y config")
                branch_config = c1.mapping(spec["config"], "configuración de rama")
                _, raw = c1.local_bytes(root, c1.mapping(spec["manifest"], "manifest"))
                manifest = c1.parse(raw, "manifest")
                rows = manifest.get("estimates")
                c1.require(set(manifest) == {"estimates"} and isinstance(rows, list),
                           "manifiesto requiere lista estimates")
                manifests[branch], configs[branch] = rows, branch_config
                state.update(manifest_sha256=c1.digest(raw), configuration=branch_config)
            except (c1.Blocked, OSError) as exc:
                state.update(status="BLOCKED", reason=str(exc))

    @cache
    def reviews():
        return c1.read_reviews(trusted_review_path, root)

    duplicated = c1.duplicates(manifests)
    target.mkdir(exist_ok=False)
    try:
        for branch, rows in manifests.items():
            state = branches[branch]
            path = target / f"{branch.upper()}.wav"
            try:
                c1.require(branch not in duplicated, "ID o SHA-256 repetido")
                inputs, guides = load_branch(root, rows, branch, info, reviews)
                state.update(inputs=inputs, K=len(inputs),
                             validations={"admission": "PASS", "provenance_and_temporal_review": "PASS_LIMITED"})
                values = render_branch(configs[branch], mix, guides, state)
                output_sha, exported = c1.encode(path, values, info)
                state.update(status="PASS_LIMITED", output=path.name, output_sha256=output_sha,
                             correlation_lr=c1.correlate(exported))
                outputs[branch] = exported
            except (c1.Blocked, OSError, sf.LibsndfileError) as exc:
                path.unlink(missing_ok=True)
                state.update(status="BLOCKED", reason=str(exc))
        report["diagnostic_residual"] = c1.diagnostics(mix, outputs)
        if set(outputs) == set(c1.ROLES):
            report["status"] = "PASS_LIMITED"
        (target / "report.json").write_text(json.dumps(report, allow_nan=False, indent=2) + "\n",
                                            encoding="utf-8")
    except BaseException:
        shutil.rmtree(target)
        raise
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="C2: consenso de máscaras proyectadas")
    parser.add_argument("config")
    parser.add_argument("output_dir")
    parser.add_argument("--trusted-review-path")
    args = parser.parse_args(argv)
    report = render(args.config, args.output_dir, trusted_review_path=args.trusted_review_path)
    return 0 if report["status"] == "PASS_LIMITED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
