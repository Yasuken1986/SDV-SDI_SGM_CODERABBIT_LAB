"""Run from the repository root. All inputs are generated here; no network."""
import ast
import hashlib
import json
import platform
import subprocess
import sys
import traceback
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path("experimentos/consenso_1").resolve()))
import consenso as c1

BASE = "824543bf023cea2aa84c238b10e08e3d51439922"
BEFORE = "286d7fd0e66ea23f30ca489c02d4015cafad8b65"
MODULE = "experimentos/consenso_1/consenso.py"
MODELS = dict(zip(("M01_BS124", "M02_MEL", "M03_POLAR124", "M04_SUB"),
                  ("BS Roformer 124 bands", "MelBand Roformer", "BS PolarFormer 124 bands",
                   "Sub Roformer")))
CHECKS = ("request_origin", "response_and_download_origin", "timeline_bounds",
          "timeline_continuity", "processing_history")
ROLES = {"sdv": "instrumental", "sdi": "vocal"}
SR, N = 8000, 512


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def desc(path):
    return {"file_path": path.name, "sha256": sha(path.read_bytes())}


def loc(keys):
    return {k: [k] for k in keys}


class Fixture:
    def __init__(self, root, *, core=False, left=False, mismatched_job=False):
        self.case, self.trust = root / "case", root / "trust"
        for path in (self.case, self.trust):
            path.mkdir(parents=True)
        self.output, self.registry = root / "out", self.trust / "registry.json"
        self.rows, self.records, self.reviews, self.stems = {}, {}, [], {}
        self.geometry = {"channels": 2, "frames": N, "sample_rate": SR,
                         "duration_seconds": N / SR, "format": "WAV", "subtype": "PCM_16"}
        n = np.arange(N) / N * 2 * np.pi
        self.mix = np.column_stack((np.rint(6000 * np.sin(7 * n)),
                                    np.rint(4000 * np.cos(13 * n)))).astype(np.int16)
        if left:
            self.mix[:, 0] += np.rint(1000 * np.cos(9 * n)).astype(np.int16)
        sf.write(self.case / "mix.wav", self.mix, SR, subtype="PCM_16")
        self.cfg = {"profile": "core4" if core else "custom",
                    "mix_original": {**desc(self.case / "mix.wav"), **self.geometry}}
        for offset, (branch, role) in enumerate(ROLES.items()):
            self.rows[branch], self.records[branch], self.stems[branch] = [], [], []
            k = 4 if core else 2 + offset
            wave = {"fusion_domain": "waveform", "weighting_scheme": "arithmetic"}
            config = wave if branch == "sdv" else {
                **wave, "fusion_domain": "mask_stft", "mask_extraction_mode": "projected_real",
                "epsilon": 1e-8, "stft_params": dict(n_fft=64, hop_length=16,
                    analysis_window="sqrt_hann_periodic", synthesis_window="sqrt_hann_periodic",
                    center_padding="zero")}
            self.cfg["branch_" + branch] = {"config": config}
            for i, (model_id, name) in enumerate(list(MODELS.items())[:k]):
                prefix = f"{branch}{i}"
                model = {"model_id": model_id, "model_name": name, "model_family": "synthetic"}
                job = f"job-{i}"
                if mismatched_job and branch == "sdi" and i == 0:
                    job += "-other"
                options = {"mvsep_sep_type": 10 + i, "add_opt1": True, "add_opt2": "synthetic"}
                common = {"job_id": job, "model": model, "mvsep_config": options}
                stem = np.rint(self.mix / (2 + 4 * offset + i)).astype(np.int16)
                self.stems[branch].append(stem)
                stem_path = self.case / f"{prefix}.wav"
                sf.write(stem_path, stem, SR, subtype="PCM_16")
                audio = desc(stem_path)
                out = {"name": f"synthetic-{role}", "role": role, "download_sha256": audio["sha256"]}
                request = {**common, "mix_sha256": self.cfg["mix_original"]["sha256"]}
                response = {**common, "output": out}
                req, res = [self.case / f"{prefix}-{kind}.json" for kind in ("req", "res")]
                dump(req, request)
                dump(res, response)
                rs, ps, os = loc(request), loc(response), loc(out)
                self.records[branch].append({
                    "request": {"artifact": desc(req), "locators": rs},
                    "response": {"artifact": desc(res), "locators": ps, "output_locators": os}})
                self.rows[branch].append({
                    **audio, **self.geometry, **model, "id": prefix, "branch": branch, "role": role,
                    "domain_origin": "waveform_file", "mvsep_job_id": job, "mvsep_config": options,
                    "source_output_name": out["name"]})
                backup = self.trust / f"{prefix}-support.json"
                dump(backup, {name: {"kind": "synthetic", "job": job, "output": out["name"]}
                              for name in CHECKS})
                self.reviews.append({
                    "request_sha256": desc(req)["sha256"], "response_sha256": desc(res)["sha256"],
                    "download_sha256": audio["sha256"], "reviewer_id": "synthetic-review-role",
                    "review_reference": f"synthetic-{prefix}", "reviewed_at": "2026-01-01",
                    "binding": {**common, "mix_sha256": request["mix_sha256"],
                                "source_output_name": out["name"], "role": role,
                                "download_sha256": audio["sha256"]},
                    "geometry": dict(self.geometry),
                    "artifact_locators": {"request": rs, "response": ps, "response_output": os},
                    "checks": {name: {"result": "consistent", "artifact": desc(backup),
                                      "reference": name} for name in CHECKS}})
        self.external = {"version": 1, "reviews": self.reviews}

    def run(self, context, registry_mode="valid"):
        for branch, rows in self.rows.items():
            for i, (row, record) in enumerate(zip(rows or (), self.records[branch])):
                evidence = self.case / f"{branch}{i}-evidence.json"
                dump(evidence, record)
                row["evidence"] = desc(evidence)
            manifest = self.case / f"{branch}.json"
            dump(manifest, {"estimates": rows})
            self.cfg["branch_" + branch]["manifest"] = desc(manifest)
        config = self.case / "config.json"
        dump(config, self.cfg)
        registry = self.registry
        if registry_mode == "malformed":
            registry.write_text("{ incompatible", encoding="utf-8")
        elif registry_mode == "internal":
            registry = self.case / "registry.json"
            dump(registry, self.external)
        elif registry_mode == "valid":
            dump(registry, self.external)
        elif registry_mode == "omitted":
            registry = None
        report = c1.render(config, self.output, trusted_review_path=registry)
        observed = context.setdefault("runs", [])
        observed.append({"report": str((self.output / "report.json").relative_to(ROOT)),
                         "branches": {b: {k: v for k, v in state.items()
                                          if k in ("status", "variant", "reason", "roundtrip")}
                                      for b, state in report["branches"].items()}})
        assert report == json.loads((self.output / "report.json").read_text())
        assert set(self.output.iterdir()) == {self.output / "report.json"} | {
            self.output / f"{b.upper()}.wav" for b, s in report["branches"].items()
            if s["status"] == "PASS_LIMITED"}
        assert report["validation"]["C7"] == report["validation"]["real_audio"] == "NOT_EXECUTED"
        return report

    def samples(self, branch):
        data, sr = sf.read(self.output / f"{branch.upper()}.wav", dtype="int16", always_2d=True)
        assert data.shape == (N, 2) and sr == SR
        return data


def status(report, **expected):
    for branch, value in expected.items():
        state = report["branches"][branch]
        if value is None:
            assert state["status"] == "PASS_LIMITED", state
        else:
            assert state["status"] == "BLOCKED" and value in state["reason"], state


CASES = []


def case(tag, expected, fn):
    CASES.append((tag, expected, fn))


def simple(tag, expected, change=lambda f: None, mode="valid", *, core=False,
           mismatched_job=False):
    def run(root, context):
        f = Fixture(root, core=core, mismatched_job=mismatched_job)
        change(f)
        report = f.run(context, mode)
        status(report, **expected)
        return f, report
    case(tag, expected, run)
    return run


def positive(run, context):
    f, rep = run
    for branch, state in rep["branches"].items():
        assert len(state["inputs"]) == len(f.rows[branch])
        assert state["weights_shared_lr"] == [1 / len(f.rows[branch])] * len(f.rows[branch])
        for entry in state["inputs"]:
            review = entry["provenance"]["operational_review"]
            assert review["registry_sha256"] == desc(f.registry)["sha256"]
            source = next(row for row in f.reviews
                          if row["review_reference"] == review["review_reference"])
            assert review["reviewer_id"] == source["reviewer_id"]
            assert set(review["checks"]) == set(CHECKS)
            for name, check in review["checks"].items():
                assert check["artifact_sha256"] == source["checks"][name]["artifact"]["sha256"]
    assert rep["branches"]["sdv"]["variant"] == "avg_wave"
    assert rep["branches"]["sdi"]["variant"] == "projected_real"
    assert "no garantiza alineación acústica perfecta" in rep["alignment_limit"]
    assert set(rep["branches"]["sdi"]["roundtrip"]) == {"L", "R"}
    for metrics in rep["branches"]["sdi"]["roundtrip"].values():
        assert metrics["relative_rms"] <= 1e-6 and metrics["normalized_max"] <= 1e-5
    np.testing.assert_array_equal(f.samples("sdv"), np.rint(f.mix - np.mean(f.stems["sdv"], axis=0)))
    # A particular scalar-multiple fixture has projected removal near mean(stems).
    projected_delta = np.max(np.abs(f.samples("sdi") - (f.mix - np.mean(f.stems["sdi"], axis=0))))
    context["projected_oracle_max_pcm_lsb"] = float(projected_delta)
    assert projected_delta <= 2, projected_delta


def valid(root, context):
    f = Fixture(root)
    report = f.run(context)
    status(report, sdv=None, sdi=None)
    positive((f, report), context)


case("A01", "Registro completo, dos vías y cotejo de identidad y respaldos", valid)
simple("B01", {"sdv": "SHA-256 no coincide", "sdi": None},
       lambda f: f.records["sdv"][0]["request"]["artifact"].update(sha256="0" * 64))
simple("B02", {"sdv": "contenido de la respuesta no coincide", "sdi": None},
       lambda f: f.records["sdv"][0]["response"].update(artifact=f.records["sdi"][0]["response"]["artifact"]))
for i, (key, value) in enumerate((
    ("mix_sha256", "0" * 64), ("job_id", "otro"), ("model", {}),
    ("mvsep_config", {"mvsep_sep_type": 10, "add_opt1": 1, "add_opt2": "synthetic"}),
    ("source_output_name", "otra"), ("role", "vocal"), ("download_sha256", "0" * 64)
), 3):
    simple(f"B{i:02}", {"sdv": "la revisión no corresponde", "sdi": None},
           lambda f, k=key, v=value: f.reviews[0]["binding"].update({k: v}))
simple("B10", {"sdv": "sin revisión independiente para solicitud", "sdi": None},
       lambda f: f.reviews[0].update(download_sha256="0" * 64))
simple("B11", {"sdv": "SHA-256 no coincide", "sdi": None},
       lambda f: (f.trust / "sdv0-support.json").write_text("alterado"))
for tag, msg, mode in (
    ("C01", "falta el registro externo", "omitted"), ("C02", "no se puede resolver", "nonexistent"),
    ("C03", "JSON ilegible", "malformed"), ("C06", "directorio separado", "internal")
):
    simple(tag, dict.fromkeys(ROLES, msg), mode=mode)
simple("C04", dict.fromkeys(ROLES, "lista reviews"), lambda f: f.external.pop("reviews"))
simple("C05", {"sdv": "reviewer_id", "sdi": None}, lambda f: f.reviews[0].pop("reviewer_id"))
simple("C07", {"sdv": "manifiesto requiere", "sdi": None}, lambda f: f.rows.update(sdv=None))
simple("C08", dict.fromkeys(ROLES, "entrada duplicada"), lambda f: f.reviews.append(f.reviews[0]))
simple("D01", {"sdv": None, "sdi": None})
simple("D02", {"sdv": "timeline_bounds", "sdi": None}, lambda f: f.reviews[0]["checks"].pop("timeline_bounds"))
simple("D03", {"sdv": "metadatos revisados no coinciden", "sdi": None},
       lambda f: f.reviews[0]["geometry"].update(frames=N - 1))
for tag, control, result in (("D04", "timeline_continuity", "contradictory"),
                             ("D05", "processing_history", "insufficient")):
    simple(tag, {"sdv": control, "sdi": None},
           lambda f, c=control, r=result: f.reviews[0]["checks"][c].update(result=r))
simple("E01", {"sdv": "sin revisión independiente", "sdi": None}, lambda f: f.reviews.pop(0))
simple("E02", {"sdv": None, "sdi": "sin revisión independiente"}, lambda f: f.reviews.pop())
simple("E03", dict.fromkeys(ROLES, "SHA-256 no coincide"),
       lambda f: f.cfg["mix_original"].update(sha256="0" * 64))
simple("E04", dict.fromkeys(ROLES, "profile debe ser"), lambda f: f.cfg.update(profile="otro"))
simple("F01", dict.fromkeys(ROLES), core=True)
simple("F02", dict.fromkeys(ROLES, "mismos cuatro trabajos"), core=True, mismatched_job=True)
simple("F03", {"sdv": "Core-4 exige cuatro", "sdi": None}, lambda f: f.rows["sdv"].pop(), core=True)


def channels(root, context):
    f, changed = Fixture(root / "ref"), Fixture(root / "left", left=True)
    for fixture in (f, changed):
        status(fixture.run(context), sdv=None, sdi=None)
    context["channels"] = {}
    for branch in ROLES:
        a, b = f.samples(branch), changed.samples(branch)
        context["channels"][branch] = {
            "left_changed_frames": int(np.count_nonzero(a[:, 0] != b[:, 0])),
            "right_sha256": [sha(x[:, 1].astype("<i2").tobytes()) for x in (a, b)]}
        assert context["channels"][branch]["left_changed_frames"] > 0
        np.testing.assert_array_equal(a[:, 1], b[:, 1])


case("F04", "Perturbación solo de L cambia L y conserva R bit a bit en ambas vías", channels)


def static(root, context):
    def nodes(src):
        return {n.name: ast.dump(n) for n in ast.parse(src).body
                if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    old = nodes(subprocess.check_output(["git", "show", f"{BEFORE}:{MODULE}"]))
    current = nodes(Path(MODULE).read_bytes())
    names = ("window", "Transform", "waveform", "render_branch", "encode", "audio", "paired_jobs")
    assert all(old[name] == current[name] for name in names)
    assert c1.CORE4 == MODELS
    context["unchanged_definitions"] = names


case("F05", "AST de las fórmulas, estéreo, STFT y Core-4 igual a la revisión anterior", static)


def main():
    global ROOT
    ROOT = Path(sys.argv[1]).resolve()
    ROOT.mkdir(parents=True, exist_ok=False)
    source = Path(MODULE).read_bytes()
    assert source == subprocess.check_output(["git", "show", f"{BASE}:{MODULE}"])
    cases = []
    for tag, expected, run in sorted(CASES):
        item = {"id": tag, "expected": expected}
        try:
            run(ROOT / tag, item)
            item["status"] = "PASS"
        except Exception:
            item.update(status="FAIL", traceback=traceback.format_exc())
        print(tag, item["status"], flush=True)
        cases.append(item)
    dump(ROOT / "resultados.json", {"base": BASE, "module_sha256": sha(source),
         "environment": {"python": platform.python_version(), "numpy": np.__version__,
                         "soundfile": sf.__version__, "libsndfile": sf.__libsndfile_version__,
                         "platform": platform.platform()}, "cases": cases})
    return int(any(item["status"] != "PASS" for item in cases))


if __name__ == "__main__":
    sys.exit(main())
