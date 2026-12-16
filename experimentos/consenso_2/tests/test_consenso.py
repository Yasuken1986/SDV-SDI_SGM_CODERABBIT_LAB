"""Synthetic-only C2 fixtures and end-to-end checks."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import soundfile as sf

from experimentos.consenso_2 import consenso as c2

N, SR = 77, 8000
OPTIONS = [(40, "171", {"add_opt2": "2", "add_opt3": "0"}),
           (48, "11", {"add_opt2": "2"}), (123, "163", {"add_opt2": "2"}),
           (146, "189", {})]
SCOPE = {"sdv": "instrumental_full", "sdi": "full_vocal_with_reverb"}


def dump(path, value):
    path.write_text(json.dumps(value), encoding="utf-8")
    return descriptor(path)


def descriptor(path):
    return {"file_path": path.name, "sha256": c2.c1.digest(path.read_bytes())}


def selectors(obj):
    return {key: [key] for key in obj}


class Fixture:
    def __init__(self, root, *, change_left=False, change_sdv=False, spectral=False):
        self.root = root
        self.case, self.trust = root / "case", root / "trust"
        self.case.mkdir(parents=True)
        self.trust.mkdir()
        self.registry, self.config, self.out = self.trust / "registry.json", self.case / "config.json", root / "out"
        self.rows, self.records, self.reviews = {}, {}, []
        t = np.arange(N)
        self.mix = np.column_stack((0.4 * np.sin(0.21 * t + 0.3), 0.3 * np.cos(0.39 * t))).astype("float32")
        self.cfg = {"profile": "core5", "mix_original": self.audio("mix", self.mix)}
        support = dump(self.trust / "synthetic.json", {"synthetic": True})
        for branch, role in (("sdv", "instrumental"), ("sdi", "vocal")):
            self.rows[branch], self.records[branch] = [], []
            self.cfg["branch_" + branch] = {"config": {
                "fusion_domain": "mask_stft", "mask_extraction_mode": "projected_real",
                "robust_method": "median", "epsilon": 1e-15, "stft_params": {
                    "n_fft": 16, "hop_length": 4, "analysis_window": "sqrt_hann_periodic",
                    "synthesis_window": "sqrt_hann_periodic", "center_padding": "zero"}}}
            options = [*OPTIONS, (40, "142" if branch == "sdv" else "143", {})]
            ids = [*c2.c1.CORE4, "M05_HYPERACE"]
            for i, (model_id, (sep, variant, extra)) in enumerate(zip(ids, options, strict=True)):
                name = f"{branch}{i}"
                if i == 1 and branch == "sdi":
                    variant = "4"  # Independent variant selection.
                model = {"model_id": model_id, "model_name": c2.c1.CORE4.get(model_id, "HyperACE v2"),
                         "model_family": "synthetic"}
                common = {"job_id": name, "model": model, "mvsep_config":
                          {"mvsep_sep_type": sep, "add_opt1": variant, **extra}}
                median = 0.4 if branch == "sdv" else 0.6
                ratio = [2, 0.1, median, 0.2, 0.85][i]
                values = self.mix * (ratio + (0.07 if branch == "sdi" and i != 2 else 0))
                if spectral:
                    tones = np.column_stack((np.sin((0.5 + 0.13 * i) * t + i),
                                             np.cos((0.7 + 0.17 * i) * t - i)))
                    values = ([-0.9, 1.8, 0.38, 0.42, 0.46][i] * self.mix
                              + 0.13 * np.roll(self.mix, i + 1, axis=0) + 0.09 * tones)
                    if branch == "sdi":
                        values *= 0.7
                if branch == "sdv" and i == 2:
                    if change_left or change_sdv:
                        values[:, 0] *= 1.25
                    if change_sdv:
                        values[:, 1] *= 1.25
                audio = self.audio(name, values)
                mix_sha = self.cfg["mix_original"]["sha256"]
                out = {"name": f"synthetic-{role}", "role": role, "download_sha256": audio["sha256"]}
                request, response = {**common, "mix_sha256": mix_sha}, {**common, "output": out}
                packet = {kind: {"artifact": dump(self.case / f"{name}-{kind}.json", data),
                                 "locators": selectors(data)}
                          for kind, data in (("request", request), ("response", response))}
                packet["response"]["output_locators"] = selectors(out)
                self.records[branch].append(packet)
                self.rows[branch].append({**audio, **model, "id": name, "branch": branch, "role": role,
                                          "domain_origin": "waveform_file", "target_scope": SCOPE[branch],
                                          "mvsep_job_id": name, "mvsep_config": common["mvsep_config"],
                                          "source_output_name": out["name"]})
                self.reviews.append({
                    **{kind + "_sha256": packet[kind]["artifact"]["sha256"] for kind in packet},
                    "download_sha256": audio["sha256"], "reviewer_id": "synthetic",
                    "review_reference": name, "reviewed_at": "2026-01-01",
                    "binding": {**common, "mix_sha256": mix_sha, "source_output_name": out["name"],
                                "role": role, "download_sha256": audio["sha256"]},
                    "artifact_locators": {"request": selectors(request), "response": selectors(response),
                                          "response_output": selectors(out)},
                    "geometry": {**{k: v for k, v in audio.items() if k not in {"file_path", "sha256"}},
                                 "format": "WAV"},
                    "checks": {key: {"result": "consistent", "artifact": support, "reference": name}
                               for key in c2.c1.REVIEW_CHECKS}})

    def audio(self, name, samples, rate=SR):
        path = self.case / (name + ".wav")
        sf.write(path, samples, rate, subtype="FLOAT")
        return {**descriptor(path), "sample_rate": rate, "duration_seconds": len(samples) / rate,
                "frames": len(samples), "channels": samples.shape[1], "subtype": "FLOAT"}

    def write_inputs(self):
        for branch, rows in self.rows.items():
            for i, (row, record) in enumerate(zip(rows, self.records[branch])):
                row["evidence"] = dump(self.case / f"{branch}{i}-evidence.json", record)
            self.cfg["branch_" + branch]["manifest"] = dump(self.case / (branch + ".json"), {"estimates": rows})
        dump(self.config, self.cfg)
        dump(self.registry, {"version": 1, "reviews": self.reviews})

    def run(self):
        self.write_inputs()
        return self.read_run(self.out)

    def read_run(self, output):
        report = c2.render(self.config, output, trusted_review_path=self.registry)
        assert report == json.loads((output / "report.json").read_text())
        return report

    def samples(self, branch, output=None):
        path = (output or self.out) / (branch.upper() + ".wav")
        header = sf.info(path)
        assert (header.frames, header.channels, header.samplerate, header.subtype) == (N, 2, SR, "FLOAT")
        return sf.read(path, always_2d=True)[0]


class TestC2CLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.fixture = Fixture(Path(temp.name))
        for branch in ("sdv", "sdi"):
            self.fixture.cfg["branch_" + branch]["config"].update(
                robust_method="huber_irls", sigma_min=0.025)

    def run_cli(self, expected_code):
        fixture = self.fixture
        fixture.write_inputs()
        result = subprocess.run(
            [sys.executable, "-m", "experimentos.consenso_2.consenso",
             str(fixture.config), str(fixture.out), "--trusted-review-path", str(fixture.registry)],
            cwd=Path(__file__).resolve().parents[3], capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, expected_code, (result.stdout, result.stderr))
        return json.loads((fixture.out / "report.json").read_text(encoding="utf-8"))

    def assert_wav_geometry(self, branch):
        header = sf.info(self.fixture.out / f"{branch}.wav")
        self.assertEqual((header.format, header.subtype, header.frames, header.channels, header.samplerate),
                         ("WAV", "FLOAT", N, 2, SR))

    def test_cli_ejecucion_sintetica_valida(self):
        report = self.run_cli(0)
        self.assertEqual((report["consensus"], report["profile"], report["status"]),
                         ("C2", "core5", "PASS_LIMITED"))
        for branch in ("SDV", "SDI"):
            state = report["branches"][branch.lower()]
            self.assertEqual((state["status"], state["K"], state["output"]),
                             ("PASS_LIMITED", 5, f"{branch}.wav"))
            self.assert_wav_geometry(branch)

    def test_cli_bloqueo_por_sigma_min(self):
        self.fixture.cfg["branch_sdv"]["config"]["sigma_min"] = 0
        report = self.run_cli(2)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertEqual(report["branches"]["sdv"]["status"], "BLOCKED")
        self.assertIn("sigma_min", report["branches"]["sdv"]["reason"])
        self.assertFalse((self.fixture.out / "SDV.wav").exists())
        self.assertEqual(report["branches"]["sdi"]["status"], "PASS_LIMITED")
        self.assert_wav_geometry("SDI")


class TestC2(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_mediana_orden_y_atipicos(self):
        for row in ([0, 0.2, 0.4, 0.8, 1], [1, 0.2, 0.8, 0.4, 0],
                    [0, 0.4, 0.4, 0.4, 1], [0.4, 1, 0.4, 1, 0.4]):
            self.assertEqual(c2.median_mask(row), 0.4)

    def test_mascara_rango_y_perdida_de_detalle_minoritario(self):
        masks = [[0, 1, 0], [0, 1, 0], [0, 1, 0.5], [0.5, 1, 0.5], [1, 1, 0]]
        result = c2.median_mask(masks)
        np.testing.assert_array_equal(result, [0, 1, 0])
        self.assertTrue(np.all((result >= 0) & (result <= 1)))

    def test_flujo_completo_y_reproducible(self):
        fixture = Fixture(self.root / "ok")
        report = fixture.run()
        self.assertEqual(report["status"], "PASS_LIMITED")
        self.assertEqual(c2.main([str(fixture.config), str(self.root / "cli"),
                                  "--trusted-review-path", str(fixture.registry)]), 0)
        for branch, fraction in (("sdv", 0.4), ("sdi", 0.6)):
            state = report["branches"][branch]
            self.assertEqual(state["status"], "PASS_LIMITED")
            self.assertEqual(state["K"], 5)
            inputs = state["inputs"]
            for values in ({entry["id"] for entry in inputs},
                           {entry["audio"]["sha256"] for entry in inputs},
                           {entry["provenance"]["model"]["model_id"] for entry in inputs},
                           {entry["provenance"]["job_id"] for entry in inputs}):
                self.assertEqual(len(values), 5)
            self.assertTrue(state["stft_geometry"]["cola"] and state["stft_geometry"]["nola"])
            self.assertEqual(state["stft_geometry"]["crop_frames"], N)
            self.assertEqual(set(state["roundtrip"]), {"L", "R"})
            for metrics in state["roundtrip"].values():
                self.assertLessEqual(metrics["relative_rms"], 1e-6)
                self.assertLessEqual(metrics["normalized_max"], 1e-5)
            path = fixture.out / state["output"]
            self.assertEqual(state["output_sha256"], descriptor(path)["sha256"])
            np.testing.assert_allclose(fixture.samples(branch), (1 - fraction) * fixture.mix, atol=1e-7)
            np.testing.assert_array_equal(fixture.samples(branch), fixture.samples(branch, self.root / "cli"))
        self.assertEqual(set(report["diagnostic_residual"]), {"L", "R"})

    def test_independencia_canales_y_ramas(self):
        base = Fixture(self.root / "base")
        base.run()
        for name, change in (("left", {"change_left": True}), ("sdv", {"change_sdv": True})):
            fixture = Fixture(self.root / name, **change)
            self.assertEqual(fixture.run()["status"], "PASS_LIMITED")
            np.testing.assert_array_equal(base.samples("sdi"), fixture.samples("sdi"))
            self.assertTrue(np.any(base.samples("sdv")[:, 0] != fixture.samples("sdv")[:, 0]))
            self.assertEqual(np.array_equal(base.samples("sdv")[:, 1], fixture.samples("sdv")[:, 1]),
                             name == "left")

    def test_duplicados_internos_bloquean_solo_la_rama_afectada(self):
        for key, expected in (("id", "ID repetido"), ("sha256", "SHA-256 de audio repetido")):
            with self.subTest(key=key):
                f = Fixture(self.root / key)
                first, second = f.rows["sdv"][:2]
                second[key] = first[key]
                if key == "sha256":
                    second["file_path"] = first["file_path"]
                    second["sha256"] = first["sha256"].upper()
                # Exercise the admission guard itself, independently of the
                # preliminary comparison of declared hashes.
                with patch.object(c2.c1, "duplicates", return_value=set()):
                    self.assert_blocked_sdv(f, expected)

    def test_hash_compartido_entre_ramas_bloquea_ambas(self):
        f = Fixture(self.root / "shared")
        first = f.rows["sdv"][0]
        f.rows["sdi"][0].update(file_path=first["file_path"], sha256=first["sha256"].upper())
        report = f.run()
        self.assertEqual(report["status"], "BLOCKED")
        for branch in ("sdv", "sdi"):
            state = report["branches"][branch]
            self.assertEqual(state["status"], "BLOCKED")
            self.assertIn("SHA-256 repetido", state["reason"])
            self.assertFalse((f.out / (branch.upper() + ".wav")).exists())

    def test_flujo_espectral_con_oraculo_dft(self):
        f = Fixture(self.root / "spectral", spectral=True)
        with patch.object(c2, "median_mask", wraps=c2.median_mask) as aggregate:
            report = f.run()
        self.assertEqual(report["status"], "PASS_LIMITED")
        calls = iter(aggregate.call_args_list)
        for branch in ("sdv", "sdi"):
            guides = [sf.read(f.case / row["file_path"], always_2d=True)[0] for row in f.rows[branch]]
            config = f.cfg["branch_" + branch]["config"]
            n, hop = (config["stft_params"][key] for key in ("n_fft", "hop_length"))
            dft = np.exp(-2j * np.pi * np.outer(np.arange(n), np.arange(n)) / n)
            window = np.sin(np.pi * np.arange(n) / n)
            expected = np.empty_like(f.mix)
            below, above, varying, different_from_mean = False, False, False, False
            for channel in range(2):
                mix = np.pad(f.mix[:, channel].astype(float), n)
                stems = np.array([np.pad(g[:, channel], n) for g in guides])
                acc, coverage = np.zeros_like(mix), np.zeros_like(mix)
                for start in range(0, len(mix) - n + 1, hop):
                    sl = slice(start, start + n)
                    x = dft @ (mix[sl] * window)
                    s = (stems[:, sl] * window) @ dft.T
                    raw = (s * x.conj()).real / (x.real**2 + x.imag**2 + config["epsilon"])
                    masks = np.maximum(0, np.minimum(1, raw))
                    # Exclude numerically empty bins of the direct DFT when
                    # comparing the two transforms near zero Mix energy.
                    half = slice(0, n // 2 + 1)
                    active = np.abs(x[half]) > 1e-6
                    observed = np.asarray(next(calls).args[0])
                    self.assertTrue(np.all((observed >= 0) & (observed <= 1)))
                    np.testing.assert_allclose(observed[:, active], masks[:, half][:, active], atol=2e-8,
                                               rtol=0)
                    median = np.sort(masks, axis=0)[2]
                    below |= bool(np.any(raw[:, half][:, active] < 0))
                    above |= bool(np.any(raw[:, half][:, active] > 1))
                    if active.any():
                        varying |= bool(np.ptp(median[half][active]) > 0.1)
                    different_from_mean |= bool(np.any(np.abs(median - masks.mean(axis=0)) * np.abs(x) > 0.01))
                    acc[sl] += (dft.conj().T @ ((1 - median) * x)).real / n * window
                    coverage[sl] += window**2
                expected[:, channel] = acc[n:n+N] / coverage[n:n+N]
            self.assertTrue(below and above and varying and different_from_mean)
            self.assertEqual(report["branches"][branch]["stft_geometry"]["crop_frames"], N)
            np.testing.assert_allclose(f.samples(branch), expected, atol=1e-7, rtol=0)
        self.assertIsNone(next(calls, None))
        repeated = self.root / "spectral-repeated"
        self.assertEqual(f.read_run(repeated)["status"], "PASS_LIMITED")
        for branch in ("sdv", "sdi"):
            np.testing.assert_array_equal(f.samples(branch), f.samples(branch, repeated))

    def assert_blocked_sdv(self, fixture, reason):
        report = fixture.run()
        self.assertEqual(report["status"], "BLOCKED")
        self.assertIn(reason, report["branches"]["sdv"]["reason"])
        self.assertEqual(report["branches"]["sdv"]["status"], "BLOCKED")
        self.assertEqual(report["branches"]["sdi"]["status"], "PASS_LIMITED")
        self.assertFalse((fixture.out / "SDV.wav").exists())
        self.assertIsNone(report["diagnostic_residual"])
        np.testing.assert_allclose(fixture.samples("sdi"), 0.4 * fixture.mix, atol=1e-7)

    def test_admision_incompatible(self):
        for tag, reason in (("k", "cinco"), ("specialist", "Core-5"), ("scope", "target_scope"),
                            ("rate", "frecuencia"), ("length", "longitud"), ("mono", "geometría"),
                            ("nan", "no finitas"), ("inf", "no finitas"), ("multichannel", "geometría")):
            with self.subTest(tag=tag):
                f = Fixture(self.root / tag)
                row = f.rows["sdv"][0]
                if tag == "k":
                    f.rows["sdv"].append(copy.deepcopy(row) | {"id": "extra", "sha256": "1" * 64})
                elif tag == "specialist":
                    f.rows["sdv"][4]["mvsep_config"]["add_opt1"] = "143"
                elif tag == "scope":
                    row["target_scope"] = "full_vocal_with_reverb"
                else:
                    samples = np.ones((N - 1 if tag == "length" else N,
                                       {"mono": 1, "multichannel": 3}.get(tag, 2))) * 0.2
                    if tag in ("nan", "inf"):
                        samples[0, 0] = np.nan if tag == "nan" else np.inf
                    row.update(f.audio(tag, samples, 16000 if tag == "rate" else SR))
                self.assert_blocked_sdv(f, reason)

    def test_fallos_stft_aislados(self):
        for tag, parameters, reason in (
            ("hop", {"hop_length": 3}, "hop_length"), ("nola", {"hop_length": 16}, "NOLA"),
            ("cola", {"hop_length": 8, "analysis_window": "hann"}, "COLA"),
        ):
            with self.subTest(tag=tag):
                f = Fixture(self.root / tag)
                f.cfg["branch_sdv"]["config"]["stft_params"].update(parameters)
                self.assert_blocked_sdv(f, reason)

    def test_fallo_de_roundtrip_aislado(self):
        f = Fixture(self.root / "roundtrip")
        original = c2.c1.Transform.roundtrip
        f.cfg["branch_sdv"]["config"]["stft_params"].update(n_fft=32)

        def check(transform, mix, metrics):
            if transform.n == 32:
                with patch.object(c2.c1, "RMS_LIMIT", 0.0):
                    return original(transform, mix, metrics)
            return original(transform, mix, metrics)

        with patch.object(c2.c1.Transform, "roundtrip", check):
            self.assert_blocked_sdv(f, "error de reconstrucción")


if __name__ == "__main__":
    unittest.main()
