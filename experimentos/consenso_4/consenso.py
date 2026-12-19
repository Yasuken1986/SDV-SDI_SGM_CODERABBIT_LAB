"""Standalone C4-1B pilot. CLI: config.json manifest.json output_directory."""
import argparse
import ctypes
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from math import fsum, isfinite
import os
from pathlib import Path
import re
import secrets
import struct
import sys

import numpy as np
import soundfile as sf

if __package__:
    from .statistics_c4 import combine, correlation, covariance, ess, solve_qp
else:
    from statistics_c4 import combine, correlation, covariance, ess, solve_qp


BRANCHES = {"branch_sdv": "SDV", "branch_sdi": "SDI"}
PRECEDENCE = ("SUCCESS", "FALLBACK_PRIOR", "SUSPENDED", "FAILED")
MODES = dict(stat_mode="cov_gls_simplex", calibration_source="blind_per_window",
             fusion_domain="mask_stft", mask_extraction_mode="projected_real",
             shrinkage_mode="fixed_delta")
POSITIVE = ("projected_epsilon_power", "projection_min_mix_power", "stat_min_mean_mix_power",
            "min_model_weight", "shrinkage_delta", "min_variance_floor", "deg_variance_tol",
            "max_cov_cond", "sum_tol", "den_eps", "stft_roundtrip_tol", "tau_unc")


class Suspended(ValueError):
    """An unmet precondition prevents publishing audio."""


def require(ok, reason):
    if not ok:
        raise Suspended(reason)


def keys(obj, required, optional=()):
    require(isinstance(obj, dict) and set(required) <= obj.keys()
            and obj.keys() <= set(required) | set(optional), f"expected_keys: {sorted(required)}")


def number(value):
    if type(value) in (float, int):
        try:
            return isfinite(value)
        except OverflowError:
            pass
    return False


def positive(x):
    return number(x) and x > 0


def integer(x, minimum=1):
    return type(x) is int and x >= minimum


def read_json(path):
    def pairs(items):
        obj = dict(items)
        require(len(obj) == len(items), "duplicate_json_key")
        return obj

    raw = Path(path).read_bytes()
    return json.loads(raw, object_pairs_hook=pairs), sha256(raw).hexdigest()


def check_config(c):
    keys(c, {*MODES, *POSITIVE, "gamma_prior", "analysis_window_frames", "band_edges_bins",
             "stat_min_valid_cells", "stft", "qp"}, {"prior_weights"})
    for key, value in MODES.items():
        require(c[key] == value, f"unsupported_{key}")
    for key in POSITIVE:
        require(positive(c[key]), f"invalid_{key}")
    require(c["shrinkage_delta"] <= 1 and c["max_cov_cond"] >= 1
            and c["sum_tol"] < 1 and c["den_eps"] < 1, "parameter_out_of_range")
    require(number(c["gamma_prior"]) and c["gamma_prior"] >= 0, "invalid_gamma_prior")
    require(all(integer(c[k]) for k in ("analysis_window_frames", "stat_min_valid_cells")),
            "invalid_statistical_window")
    stft = c["stft"]
    keys(stft, {"n_fft", "hop_length", "window", "center_padding"})
    n, hop = stft["n_fft"], stft["hop_length"]
    require(integer(n, 2) and n % 2 == 0 and integer(hop) and hop <= n
            and stft["window"] == "hann_periodic" and stft["center_padding"] == "zero",
            "invalid_stft_profile")
    edges = c["band_edges_bins"]
    require(isinstance(edges, list) and len(edges) >= 2 and all(integer(x, 0) for x in edges)
            and edges[0] == 0 and edges[-1] == n // 2 + 1, "invalid_band_edges")
    for lo, hi in zip(edges, edges[1:]):
        require(lo < hi and c["stat_min_valid_cells"] <= (hi-lo)*c["analysis_window_frames"],
                "invalid_band_capacity")
    qp = c["qp"]
    keys(qp, {"max_active_sets", "stationarity_tol", "complementarity_tol"})
    require(integer(qp["max_active_sets"]) and positive(qp["stationarity_tol"])
            and positive(qp["complementarity_tol"]), "invalid_qp_settings")


def prior_weights(c, ids):
    k, bands = len(ids), len(c["band_edges_bins"]) - 1
    low = c["min_model_weight"]
    require(k >= 3, "insufficient_models")
    require(0 < low < 1 / k, "infeasible_min_model_weight")
    if "prior_weights" not in c:
        return np.full((bands, k), 1 / k), "uniform"
    p = c["prior_weights"]
    keys(p, ids)
    explicit = [p[i] for i in ids]
    if all(isinstance(v, list) and len(v) == bands for v in explicit):
        vectors = list(zip(*explicit))
    else:
        vectors = [explicit] * bands
    require(all(all(number(v) and low <= v <= 1 for v in row)
                and abs(fsum(row)-1) <= c["sum_tol"] for row in vectors), "invalid_prior")
    return np.array(vectors, dtype=float), "explicit"


class STFT:
    def __init__(self, c, length):
        n, hop = c["stft"]["n_fft"], c["stft"]["hop_length"]
        self.n, self.left, self.length = n, n//2, length
        self.window = np.hanning(n+1)[:-1]
        self.size = length + n + (-(length % hop)) % hop
        self.starts = range(0, self.size-n+1, hop)
        self.mass = np.zeros(self.size)
        for t in self.starts:
            self.mass[t:t+n] += self.window**2
        self.keep = slice(self.left, self.left+length)
        require(np.all(self.mass[self.keep] > 0), "nola_uncovered_sample")

    def analyze(self, signal):
        padded = np.zeros(self.size)
        padded[self.keep] = signal
        return np.fft.rfft(np.array([padded[t:t+self.n]*self.window for t in self.starts]))

    def synthesize(self, spectrum):
        result = np.zeros(self.size)
        for t, row in zip(self.starts, np.fft.irfft(spectrum, n=self.n), strict=True):
            result[t:t+self.n] += row*self.window
        return result[self.keep] / self.mass[self.keep]


def condition(matrix):
    try:
        value = float(np.linalg.cond(matrix))
    except np.linalg.LinAlgError:
        return None
    return value if isfinite(value) else None


def projected(stems, x, power, epsilon):
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        raw = (stems * x.conj()[:, None]).real / (power + epsilon)[:, None]
    if not np.isfinite(raw).all():
        raise FloatingPointError("nonfinite_projection")
    # Clipping is the specified extraction formula, never a repair of a mixture.
    return np.clip(raw, 0, 1)


def process_channel(x, stems, config, priors, ids, report):
    with np.errstate(over="raise", invalid="raise"):
        power = x.real**2 + x.imag**2
    if not (np.isfinite(power).all() and np.isfinite(stems).all()):
        raise FloatingPointError("nonfinite_spectrum")
    exact_null = x == 0
    reliable = power > config["projection_min_mix_power"]
    unresolved = ~reliable & ~exact_null
    out = x.copy()
    report.update(valid_cells=int(reliable.sum()), unresolved_cells=int(unresolved.sum()),
                  exact_mix_null=int(exact_null.sum()), blocks=[])
    frames = config["analysis_window_frames"]
    edges = config["band_edges_bins"]
    for start in range(0, len(x), frames):
        stop = min(start + frames, len(x))
        for band, (lo, hi) in enumerate(zip(edges, edges[1:])):
            area = np.s_[start:stop, lo:hi]
            valid = reliable[area]
            p = power[area]
            count = int(valid.sum())
            # Divide first so the mean of finite nonnegative powers cannot overflow.
            mean_power = fsum((p / p.size).flat)
            enough_cells = count >= config["stat_min_valid_cells"]
            enough_power = mean_power > config["stat_min_mean_mix_power"]
            b = dict(frames=[start, stop], band=band, bins=[lo, hi], total=p.size,
                     valid=count, fraction=count/p.size, mean_mix_power=mean_power,
                     enough_cells=enough_cells, enough_power=enough_power,
                     exact_mix_null=int(exact_null[area].sum()),
                     unresolved=int(unresolved[area].sum()),
                     unresolved_bins=(np.argwhere(unresolved[area]) + [start, lo]).tolist(),
                     exact_null_bins=(np.argwhere(exact_null[area]) + [start, lo]).tolist(),
                     omega=None, omega_reg=None, r_reg=None, r_diff=None, ess=None)
            report["blocks"].append(b)
            masks = projected(stems[area][valid], x[area][valid], p[valid],
                              config["projected_epsilon_power"]) if count else None
            offset = 0
            b["disagreement"] = []
            for local_frame, selected in enumerate(valid.sum(axis=1).tolist()):
                item = dict(frame=start+local_frame, valid=selected, D=None, u_dis=None,
                            denominator=None, reason="no_observations")
                if selected:
                    rows = masks[offset:offset+selected]
                    d = float(np.mean((rows-rows.mean(axis=1, keepdims=True))**2))
                    den = d + config["tau_unc"]
                    item.update(D=d, u_dis=d/den, denominator=den, reason=None)
                b["disagreement"].append(item)
                offset += selected
            if not count:
                b["support"] = "no_observations"
                continue
            prior = priors[band]
            candidate = None
            if not (enough_cells and enough_power):
                cause = "insufficient_statistical_support"
                b["support"] = cause
            else:
                b["support"] = "reliable_mask_cells"
                a, reg = covariance(masks, config["shrinkage_delta"], config["min_variance_floor"])
                if not (np.isfinite(a).all() and np.isfinite(reg).all()):
                    raise FloatingPointError("nonfinite_covariance")
                r = correlation(reg, config["den_eps"])
                positive_definite = None
                if r is not None:
                    try:
                        np.linalg.cholesky(r)
                        positive_definite = True
                    except np.linalg.LinAlgError:
                        positive_definite = False
                diff, value, tag = ess(a, config["deg_variance_tol"], config["den_eps"])
                cond = condition(r) if r is not None else None
                b.update(omega=a.tolist(), omega_reg=reg.tolist(), omega_divisor=count,
                         r_reg=None if r is None else r.tolist(),
                         r_diff=None if diff is None else diff.tolist(), ess=value, ess_status=tag,
                         omega_reg_condition=condition(reg), r_reg_condition=cond,
                         r_reg_positive_definite=positive_definite,
                         shrinkage_delta=config["shrinkage_delta"])
                if r is None:
                    cause = "regularized_correlation_denominator"
                elif not positive_definite:
                    cause = "regularized_correlation_not_positive_definite"
                elif cond is None or cond > config["max_cov_cond"]:
                    cause = "regularized_correlation_condition"
                else:
                    candidate, cause = solve_qp(r, prior, ids, config)
            weights = prior.tolist() if candidate is None else candidate["weights"]
            b.update(weights=weights, weights_origin="prior" if candidate is None else "qp",
                     fallback_cause=cause, qp_certificate=candidate)
            combined, problem = combine(masks, weights)
            if problem:
                pos, exact = problem
                point = np.argwhere(valid)[pos] + [start, lo]
                b["mask_out_of_range"] = dict(cell=point.tolist(), exact_value=exact,
                                              weight_mass=fsum(weights), origin=b["weights_origin"])
                raise FloatingPointError("mask_out_of_range")
            out[area][valid] = (1-combined)*x[area][valid]
            b["prior_cells"] = count if candidate is None else 0
    return out


def read_wav(root, entry):
    require(isinstance(entry["path"], str) and entry["path"], "invalid_path")
    path = (root / entry["path"]).resolve()
    require(path.is_relative_to(root), "wav_outside_fixture")
    raw = path.read_bytes()
    digest = sha256(raw).hexdigest()
    require(isinstance(entry["sha256"], str) and digest == entry["sha256"], "wav_hash_mismatch")
    stream = BytesIO(raw)
    info = sf.info(stream)
    require(info.format in {"WAV", "WAVEX"} and info.channels == 2 and info.frames > 0
            and info.samplerate > 0, "invalid_wav_geometry")
    stream.seek(0)
    data, rate = sf.read(stream, always_2d=True)
    require(data.shape == (info.frames, 2) and np.isfinite(data).all(), "invalid_wav_samples")
    return data, rate


def admit(root, entries, scope, mix_entry, mix, rate, report):
    require(isinstance(entries, list), "invalid_manifest_list")
    model_counts = Counter(row["model_id"] for row in entries if isinstance(row, dict)
                           and isinstance(row.get("model_id"), str))
    hash_counts = Counter(row["sha256"] for row in entries if isinstance(row, dict)
                          and isinstance(row.get("sha256"), str))
    ids, guides = [], []
    report.update(admitted=[], rejected=[])
    for index, row in enumerate(entries):
        try:
            keys(row, {"model_id", "path", "sha256", "target_scope", "source_mix_sha256",
                       "residual_offset", "residual_trim", "residual_latency", "polarity"})
            model = row["model_id"]
            require(isinstance(model, str) and re.fullmatch(r"[A-Za-z0-9_.-]+", model),
                    "invalid_model_identity")
            require(model_counts[model] == 1, "duplicate_model_identity")
            digest = row["sha256"]
            require(isinstance(digest, str) and hash_counts[digest] == 1
                    and digest != mix_entry["sha256"], "duplicate_or_invalid_file_hash")
            require(row["source_mix_sha256"] == mix_entry["sha256"], "source_mix_mismatch")
            require(row["target_scope"] == scope, "target_scope_mismatch")
            require(all(type(row[k]) is int and row[k] == 0 for k in
                        ("residual_offset", "residual_trim", "residual_latency"))
                    and row["polarity"] == "coherent", "alignment_or_polarity_not_attested")
            data, samplerate = read_wav(root, row)
            require(samplerate == rate and data.shape == mix.shape, "mix_geometry_mismatch")
        except (Suspended, OSError, sf.LibsndfileError) as exc:
            report["rejected"].append(dict(index=index, reason=str(exc)))
            continue
        ids.append(model)
        guides.append(data)
        ncc = []
        for channel in range(2):
            a, b = (v[:, channel] for v in (mix, data))
            peak_a, peak_b = np.max(np.abs(a)), np.max(np.abs(b))
            if peak_a and peak_b:
                a, b = a/peak_a, b/peak_b
                ncc.append(float((a @ b)/(np.linalg.norm(a)*np.linalg.norm(b))))
            else:
                ncc.append(None)
        report["admitted"].append({**row, "diagnostic_ncc_lr": ncc})
    report["K"] = len(ids)
    return ids, guides


def write_verified(path, data, rate):
    # RAW little-endian binary64 plus a WAV header avoids timestamp metadata.
    # WAVE_FORMAT_IEEE_FLOAT, with a fact chunk declaring the exact frame count.
    if data.nbytes > 2**32 - 57 or rate > (2**32 - 1)//16:
        raise OSError("output_exceeds_wav_container_limits")
    payload = data.astype("<f8", copy=False).tobytes()
    fmt = struct.pack("<HHIIHH", 3, 2, rate, rate*16, 16, 64)
    content = (b"WAVEfmt " + struct.pack("<I", len(fmt)) + fmt + b"fact\x04\x00\x00\x00"
               + struct.pack("<I", len(data)) + b"data" + struct.pack("<I", len(payload)) + payload)
    raw = b"RIFF" + struct.pack("<I", len(content)) + content
    # Keep standalone C4 independent of the Termux adapter. Use the same
    # renameat2 primitive, with both names relative to the held directory.
    try:
        rename = ctypes.CDLL(None, use_errno=True).renameat2
    except AttributeError as exc:
        raise OSError("renameat2_unavailable") from exc
    rename.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p,
                       ctypes.c_uint)
    rename.restype = ctypes.c_int
    target = os.fsencode(path.name)
    if not target or target in (b".", b"..") or b"\0" in target:
        raise ValueError("invalid_wav_destination")
    parent_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        staged = ".c4-wav-" + secrets.token_hex(16)
        fd = os.open(staged, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     0o600, dir_fd=parent_fd)
        published = False
        try:
            with os.fdopen(fd, "w+b") as tmp:
                tmp.write(raw)
                tmp.flush()
                tmp.seek(0)
                observed, observed_rate = sf.read(tmp, always_2d=True)
                if observed_rate != rate or not np.array_equal(data, observed):
                    raise OSError("output_wav_verification_failed")
            if rename(parent_fd, os.fsencode(staged), parent_fd, target, 1) != 0:
                error = ctypes.get_errno()
                raise OSError(error, os.strerror(error), path)
            published = True
        finally:
            if not published:
                os.unlink(staged, dir_fd=parent_fd)
    finally:
        os.close(parent_fd)
    return sha256(raw).hexdigest()


def render_branch(name, config, entries, root, mix_entry, mix, rate, output, report):
    check_config(config)
    stem = BRANCHES[name]
    ids, guides = admit(root, entries, "instrumental" if stem == "SDV" else "vocal",
                        mix_entry, mix, rate, report)
    return render_admitted_branch(name, config, ids, guides, mix, rate, output, report)


def render_admitted_branch(name, config, ids, guides, mix, rate, output, report):
    """Render ordered finite stereo guides; provenance remains the caller's responsibility."""
    require(isinstance(name, str) and name in BRANCHES, "invalid_branch")
    check_config(config)
    require(isinstance(ids, (list, tuple)) and all(isinstance(i, str) and i.strip() for i in ids)
            and len(set(ids)) == len(ids), "invalid_model_ids")
    require(isinstance(guides, (list, tuple)) and len(ids) == len(guides), "guide_count_mismatch")
    require(integer(rate), "invalid_sample_rate")
    require(isinstance(mix, np.ndarray) and mix.dtype.kind == "f" and mix.ndim == 2
            and mix.shape[0] > 0 and mix.shape[1] == 2 and np.isfinite(mix).all(), "invalid_mix_stereo")
    require(all(isinstance(g, np.ndarray) and g.dtype.kind == "f" and g.shape == mix.shape
                and np.isfinite(g).all() for g in guides), "invalid_guide_stereo")
    stem = BRANCHES[name]
    prior, origin = prior_weights(config, ids)
    report.update(config=config, model_order=ids, prior=prior.tolist(), prior_origin=origin,
                  band_edges_hz=[i*rate/config["stft"]["n_fft"] for i in config["band_edges_bins"]],
                  window_duration_seconds=config["analysis_window_frames"] *
                  config["stft"]["hop_length"] / rate)
    stft = STFT(config, len(mix))
    result = np.empty_like(mix)
    report["channels"] = {}
    failures = []
    for i, channel in enumerate(("L", "R")):
        diag = report["channels"][channel] = {}
        try:
            x = stft.analyze(mix[:, i])
            rebuilt = stft.synthesize(x)
            error = float(np.max(np.abs(rebuilt-mix[:, i])))
            diag["roundtrip_peak"] = error if isfinite(error) else None
            require(isfinite(error) and error <= config["stft_roundtrip_tol"], "mix_roundtrip_failed")
            spectra = np.stack([stft.analyze(g[:, i]) for g in guides], axis=-1)
            cooked = process_channel(x, spectra, config, prior, ids, diag)
            if diag["unresolved_cells"]:
                failures.append(("SUSPENDED", channel, "unresolved_nonzero_coefficient"))
            else:
                result[:, i] = stft.synthesize(cooked)
                if not np.isfinite(result[:, i]).all():
                    raise FloatingPointError("nonfinite_synthesis")
        except Suspended as exc:
            failures.append(("SUSPENDED", channel, str(exc)))
        except (ArithmeticError, np.linalg.LinAlgError) as exc:
            failures.append(("FAILED", channel, str(exc)))
        applied = [b for b in diag.get("blocks", ()) if "prior_cells" in b]
        total_applied = sum(b["valid"] for b in applied)
        diag["weights_cell_mean"] = (
            [fsum(b["weights"][i] * (b["valid"]/total_applied) for b in applied)
             for i in range(len(ids))] if total_applied else None
        )
        diag["weights_cell_mean_denominator"] = total_applied
        values = [b["ess"] for b in diag.get("blocks", ()) if b.get("ess_status") == "valid"]
        diag["ess_summary"] = dict(valid=len(values), mean=fsum(values)/len(values) if values else None,
                                   min=min(values) if values else None,
                                   zeros=sum(b.get("ess_status") == "zero_discrepancy_consensus"
                                             for b in diag.get("blocks", ())),
                                   unavailable=sum(b["ess"] is None for b in diag.get("blocks", ())))
    if not sum(c.get("valid_cells", 0) for c in report["channels"].values()):
        failures.append(("SUSPENDED", None, "no_observations"))
    report["incidents"] = [dict(status=s, channel=c, reason=r) for s, c, r in failures]
    if failures:
        report["status"] = max((s for s, _, _ in failures), key=PRECEDENCE.index)
        return None
    cells = sum(b.get("prior_cells", 0) for c in report["channels"].values() for b in c["blocks"])
    wav = output / f"{stem}.wav"
    report.update(wav=wav.name, wav_sha256=write_verified(wav, result, rate),
                  prior_cells=cells, status="FALLBACK_PRIOR" if cells else "SUCCESS")
    return result


def run(config_path, manifest_path, destination):
    output = Path(destination)
    output.mkdir(exist_ok=False)
    report = dict(branches={key: {} for key in BRANCHES}, residual=None,
                  execution_scope="synthetic_pilot", C7="NOT_EXECUTED")
    rendered = {}
    try:
        config, report["config_sha256"] = read_json(config_path)
        keys(config, BRANCHES)
        manifest, report["manifest_sha256"] = read_json(manifest_path)
        keys(manifest, {"synthetic_fixture", "mix", *BRANCHES})
        require(manifest["synthetic_fixture"] is True, "synthetic_fixture_required")
        root = Path(manifest_path).resolve().parent
        keys(manifest["mix"], {"path", "sha256"})
        mix, rate = read_wav(root, manifest["mix"])
        report["mix"] = {**manifest["mix"], "frames": len(mix), "rate": rate, "channels": 2}
    except (ValueError, OSError, sf.LibsndfileError) as exc:
        for branch in report["branches"].values():
            branch.update(status="FAILED", reason=str(exc))
    else:
        for name, state in report["branches"].items():
            try:
                rendered[name] = render_branch(name, config[name], manifest[name], root,
                                               manifest["mix"], mix, rate, output, state)
            except Suspended as exc:
                state.update(status="SUSPENDED", reason=str(exc))
            except (ArithmeticError, OSError, sf.LibsndfileError, np.linalg.LinAlgError) as exc:
                state.update(status="FAILED", reason=str(exc))
        if all(rendered.get(name) is not None for name in BRANCHES):
            sdv, sdi = rendered.values()
            with np.errstate(over="ignore", invalid="ignore"):
                peak = np.max(np.abs(mix-sdv-sdi), axis=0)
            report["residual"] = dict(peak=[float(v) if np.isfinite(v) else None for v in peak])
    report["status"] = max((b["status"] for b in report["branches"].values()), key=PRECEDENCE.index)
    (output / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n",
                                        encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("config", "manifest", "output"):
        parser.add_argument(key)
    args = parser.parse_args()
    try:
        report = run(args.config, args.manifest, args.output)
    except (OSError, ValueError) as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        return 1
    return 0 if report["status"] in PRECEDENCE[:2] else 1


if __name__ == "__main__":
    sys.exit(main())
