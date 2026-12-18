"""C5 log_ratio_geom: síntesis exclusivamente para expedientes sintéticos."""
import ctypes
import io
import json
import math
import os
import shutil
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp

import numpy as np
import soundfile as sf

from experimentos.consenso_1 import consenso as c1
from experimentos.integracion_c1_c6.preparacion import BRANCHES, _ReviewedCase
from . import certificador as cert


LIMIT = 1e-10
PARAMS = ("num_eps", "den_eps_amp", "mix_energy_floor", "Mmax")
CHANNELS = ("L", "R")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


class SyntheticCase(_ReviewedCase):
    """Reuse the reviewed guide chain; C5 permits a completely silent Mix."""

    def __init__(self, root, mix, branches, registry):
        self.root = Path(root).resolve(strict=True)
        self.branches = branches
        require(set(branches) == set(BRANCHES), "branch_slots")
        self.duplicates = c1.duplicates(branches)
        _, data = c1.local_bytes(self.root, mix)
        with sf.SoundFile(io.BytesIO(data)) as wav:
            require(wav.format == "WAV" and wav.subtype in c1.SUBTYPES
                    and wav.channels == 2 and wav.frames > 0 and wav.samplerate > 0, "mix_format")
            self.info = dict(format="WAV", subtype=wav.subtype, channels=2, frames=wav.frames,
                             sample_rate=wav.samplerate, duration_seconds=wav.frames/wav.samplerate,
                             sha256=c1.digest(data))
            self.mix = wav.read(dtype="float64", always_2d=True)
        for key in sorted(self.info):
            require(c1.config_identity(mix[key]) == c1.config_identity(self.info[key]), key)
        require(self.mix.shape == (self.info["frames"], 2) and np.isfinite(self.mix).all(),
                "invalid_mix_samples")
        self.reviews = cache(lambda: c1.read_reviews(registry, self.root))


def _norm(x):
    """Euclidean/Frobenius norm as mantissa and power of two, including subnormals."""
    parts = np.ascontiguousarray(x).view(np.float64)
    peak = float(np.max(np.abs(parts)))
    require(math.isfinite(peak), "nonfinite_norm")
    if not peak:
        return 0., 0
    exponent = math.frexp(peak)[1]
    scaled = np.ldexp(parts, -exponent)
    mantissa, shift = math.frexp(math.sqrt(math.fsum(float(v)**2 for v in scaled.flat)))
    return mantissa, exponent + shift


def _relative(original, rebuilt, floor):
    m, e = _norm(original)
    fm, fe = math.frexp(floor)
    if not m or (floor and (e, m) <= (fe, fm)):
        return None
    with np.errstate(over="ignore"):
        diff = original - rebuilt
    extra = 0
    if not np.isfinite(diff).all():
        diff = original * .5 - rebuilt * .5
        extra = 1
    a, b = _norm(diff)
    return math.ldexp(a/m, b + extra - e)


class Grid:
    """One-sided unscaled rFFT, same window on analysis and synthesis."""

    def __init__(self, params, frames):
        require(set(params) == {"n_fft", "hop_length", "window", "padding", "scale"},
                "stft_params")
        n, hop = params["n_fft"], params["hop_length"]
        require(type(n) is int and n >= 2 and type(hop) is int and hop > 0, "fft_or_hop")
        require(params["padding"] == "center_zero" and params["scale"] == "backward"
                and params["window"] in ("hann_periodic", "sqrt_hann_periodic"), "stft_profile")
        self.params = params
        self.n, self.hop, self.frames = n, hop, frames
        self.pad = n // 2
        steps = (frames + 2*self.pad - n + hop - 1) // hop
        self.length = steps*hop + n
        self.shape = (steps + 1, n//2 + 1)
        self.keep = slice(self.pad, self.pad + frames)

    def prepare(self):
        require(self.hop <= self.n, "coverage_gap")
        self.window = c1.window(self.params["window"], self.n)
        self.mass = np.zeros(self.length)
        for start in range(0, self.length-self.n+1, self.hop):
            self.mass[start:start+self.n] += self.window**2
        require(np.all(self.mass[self.keep] > 0), "nola")

    def analyze(self, signal):
        require(signal.shape == (self.frames,) and np.isfinite(signal).all(), "analysis_input")
        padded = np.pad(signal, (self.pad, self.length-self.frames-self.pad))
        frames = np.lib.stride_tricks.sliding_window_view(padded, self.n)[::self.hop]
        return np.fft.rfft(frames*self.window, norm="backward")

    def inverse(self, spectrum):
        require(spectrum.shape == self.shape and np.isfinite(spectrum).all(), "invalid_spectrum")
        require(not spectrum[:, 0].imag.any() and
                (self.n % 2 or not spectrum[:, -1].imag.any()), "invalid_real_symmetry")
        out = np.zeros(self.length)
        for t, frame in enumerate(np.fft.irfft(spectrum, n=self.n, norm="backward")):
            start = t*self.hop
            out[start:start+self.n] += frame*self.window
        return out[self.keep] / self.mass[self.keep]

    def check(self, x, diag):
        diag.update(stft_params=self.params, shape=list(self.shape), tolerance=LIMIT, error=None)
        self.prepare()
        spectrum = self.analyze(x)
        rebuilt = self.inverse(spectrum)
        require(rebuilt.shape == x.shape, "length")
        require(np.isfinite(rebuilt).all(), "nonfinite_roundtrip")
        if np.any(x):
            diag["error"] = _relative(x, rebuilt, 0.)
            require(diag["error"] <= LIMIT, "relative_l2")
        else:
            require(not np.any(rebuilt), "silence_changed")
            diag["silent_exact"] = True
        diag["nola_covered"] = True
        return spectrum


def _plan(spec, metadata, frames):
    fields = {*PARAMS, "fusion_representation", "low_energy_fallback_mode", "weights",
              "stft_global_norm_floor", "stft_params", "roundtrip_check"}
    require(set(spec) == fields, "branch_schema")
    for key in sorted(fields):
        value = spec[key]
        if key in (*PARAMS, "stft_global_norm_floor"):
            require(type(value) is float and math.isfinite(value) and value > 0
                    and (key != "Mmax" or value >= 1), key)
        elif key == "fusion_representation":
            require(value == "log_ratio_geom", key)
        elif key == "low_energy_fallback_mode":
            require(value == "zero_output", key)
        elif key == "roundtrip_check":
            require(value == "relative_l2_1e-10", key)
        elif key == "stft_params":
            grid = Grid(value, frames)
        elif key == "weights":
            ids = [entry["provenance"]["model"]["model_id"] for entry in metadata]
            require(isinstance(value, dict) and set(value) == set(ids), "model_ids")
            weights = [value[i] for i in ids]
            require(all(type(w) is float and math.isfinite(w) and w >= 0 for w in weights)
                    and any(weights), "weights")
    return grid, weights


def _event(diag, result, reason, precision, coord):
    key = f"{result}:{reason}:{precision}"
    event = diag["events"].setdefault(key, dict(stage="certification", mode="log_ratio_geom",
        result=result, reason=reason, precision_bits=precision, first=coord, count=0))
    event["count"] += 1


def _retire(x, guides, weights, params, diag, report):
    out = np.empty_like(x)
    counts = report["counts"]
    diag["events"] = {}
    for t, f in np.ndindex(x.shape):
        coord = dict(frame=t, bin=f, ordinal=counts["visited"])
        mix = complex(x[t, f])
        try:
            cell = cert.certify_cell(mix, [complex(s[t, f]) if s is not None else None for s in guides], weights, **params)
            if cell["status"] == "fallback":
                out[t, f] = cell["retirement"]
            else:
                out[t, f] = cert.certified_retirement(mix, cell["gain"])
        except cert.CellRejected as exc:
            if exc.code != "log_synthesis_resource_exhausted":
                report["coordinate"] = coord
                counts["visited"] += 1
                counts["rejected"] += 1
                _event(diag, "rejected", exc.code,
                       cert.PRECISIONS[-1] if exc.code == "magnitude_precision_limit" else None, coord)
            raise
        _event(diag, cell["status"], cell.get("certificate", cell.get("reason")),
               cell.get("precision_bits"), coord)
        counts["visited"] += 1
        counts[cell["status"]] += 1
    return out


def _process(case, specs, output_subtype, report):
    guides, plans, spectra = {}, {}, {}
    for name in sorted(BRANCHES):
        report["branch"] = name
        entries, guides[name] = case.admit(name, 2)
        report["branches"][name] = dict(inputs=entries, channels={})
    report.update(stage="configuration", branch=None)
    require(output_subtype == case.info["subtype"] and output_subtype in ("PCM_16", "PCM_24"),
            "synthetic_pcm_matching_mix_required")
    report["output_subtype"] = output_subtype
    require(set(specs) == set(BRANCHES), "configuration_slots")
    for name in sorted(BRANCHES):
        report["branch"] = name
        plans[name] = _plan(specs[name], report["branches"][name]["inputs"], len(case.mix))
    report.update(stage="budget", branch=None, configuration=specs)
    report["budget"] = cert.budget([(2*math.prod(g.shape), len(w)) for g, w in plans.values()])
    report["stage"] = "roundtrip"
    for name in BRANCHES:
        grid, _ = plans[name]
        for c, channel in enumerate(CHANNELS):
            report.update(branch=name, channel=channel)
            diag = report["branches"][name]["channels"][channel] = {"roundtrip": {}}
            spectra[name, c] = grid.check(case.mix[:, c], diag["roundtrip"])

    outputs = {}
    for name in BRANCHES:
        grid, weights = plans[name]
        spec = specs[name]
        params = {k: spec[k] for k in PARAMS}
        output = outputs[name] = np.empty_like(case.mix)
        for c, channel in enumerate(CHANNELS):
            report.update(branch=name, channel=channel, stage="certification")
            diag = report["branches"][name]["channels"][channel]
            stems = [grid.analyze(s[:, c]) if w else None for s, w in zip(guides[name], weights)]
            # Keep declared cardinality and order, even for zero-weight guides.
            removed = _retire(spectra[name, c], stems, weights, params, diag, report)
            report["stage"] = "reconstruction"
            estimate = grid.inverse(removed)
            require(estimate.shape == (len(case.mix),) and np.isfinite(estimate).all(),
                    "invalid_estimate")
            delta = _relative(removed, grid.analyze(estimate), spec["stft_global_norm_floor"])
            diag.update(delta_stft=delta,
                        delta_stft_status="below_norm_floor" if delta is None else "evaluated")
            report["stage"] = "subtraction"
            output[:, c] = case.mix[:, c] - estimate
            require(np.isfinite(output[:, c]).all(), "nonfinite_subtraction")
    return outputs


def _publish(source, target):
    """Linux renameat2(RENAME_NOREPLACE), including an existing empty directory."""
    rename = ctypes.CDLL(None, use_errno=True).renameat2
    rename.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    rename.restype = ctypes.c_int
    if rename(-100, os.fsencode(source), -100, os.fsencode(target), 1):
        errno = ctypes.get_errno()
        raise OSError(errno, os.strerror(errno))


def _write_report(path, report):
    data = json.dumps(report, allow_nan=False, sort_keys=True, indent=2) + "\n"
    path.write_text(data, encoding="utf-8")
    require(path.read_text(encoding="utf-8") == data, "report_readback")


def _export(stage, outputs, case, report):
    exported, files = {}, {}
    for name in BRANCHES:
        report.update(stage="export", branch=name, channel=None)
        short = name.removeprefix("branch_")
        path = stage / (short.upper() + ".wav")
        digest, expected = c1.encode(path, outputs[name], case.info)
        samples, rate = sf.read(path, dtype="float64", always_2d=True)
        require(rate == case.info["sample_rate"] and np.array_equal(samples, expected)
                and c1.digest(path.read_bytes()) == digest, "wav_readback")
        exported[short] = samples
        files[name] = dict(file=path.name, sha256=digest)
    report.update(branch=None, stage="report", outputs=files,
                  residual=c1.diagnostics(case.mix, exported))


ERRORS = dict(admission="invalid_synthesis_input", configuration="invalid_synthesis_configuration",
              roundtrip="stft_roundtrip_failed", reconstruction="reconstruction_failed",
              subtraction="subtraction_out_of_range", export="output_verification_failed",
              report="output_verification_failed", publication="atomic_publish_failed",
              certification="invalid_cell_structure", budget="log_synthesis_resource_limit")


def synthesize(root, mix, branches, registry, specs, destination, *, output_subtype):
    """Publish to a new directory. On failure return the diagnostic even if disk is unavailable."""
    dest = Path(destination)
    report = dict(C7="NOT_EXECUTED", scope="synthetic", stage="admission", branches={},
                  counts=dict(visited=0, normal=0, fallback=0, rejected=0), coordinate=None,
                  branch=None, channel=None, prefix_complete=False)
    try:
        case = SyntheticCase(root, mix, branches, registry)
        report["mix"] = case.info
        outputs = _process(case, specs, output_subtype, report)
        report.update(stage="export", branch=None, channel=None)
        require(report["counts"]["visited"] == report["budget"]["planned_cells"], "prefix")
        report["prefix_complete"] = True
        # Rename the staging directory itself: no cleanup step after commit.
        stage = Path(mkdtemp(dir=dest.parent))
        try:
            _export(stage, outputs, case, report)
            success = dict(report, status="PASS_LIMITED", stage="complete")
            _write_report(stage / "report.json", success)
            report["stage"] = "publication"
            _publish(stage, dest)
            return success
        except BaseException:
            shutil.rmtree(stage)
            raise
    except Exception as exc:
        code = ERRORS[report["stage"]]
        if isinstance(exc, cert.CellRejected):
            code = exc.code
        elif isinstance(exc, MemoryError):
            code = "log_synthesis_resource_exhausted"
        report.pop("outputs", None)
        if code == "stft_roundtrip_failed":
            channel = report["branches"][report["branch"]]["channels"][report["channel"]]
            channel["roundtrip"]["subreason"] = str(exc) or type(exc).__name__
        report.update(status="BLOCKED", code=code, reason=str(exc) or type(exc).__name__)
        if "budget" in report:
            report["prefix_complete"] = report["counts"]["visited"] == report["budget"]["planned_cells"]
        # Hard link publishes a complete diagnostic without replacing any previous report.
        try:
            with TemporaryDirectory(dir=dest.parent) as tmp:
                path = Path(tmp) / "failure.json"
                _write_report(path, report)
                os.link(path, dest.with_name(dest.name + ".failure.json"))
        except (OSError, ValueError, TypeError, MemoryError) as failure:
            report["diagnostic_write_error"] = str(failure)
        return report
