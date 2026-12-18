"""Core-4 projected_real: synthetic contract cases, never provider audio."""

import json
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

import test_integracion_avg_wave as avg
from test_flujo_sintetico import c1, historico

PARAMS = dict(n_fft=8, hop_length=2, analysis_window="sqrt_hann_periodic",
              synthesis_window="sqrt_hann_periodic", center_padding="zero")
EPS = 0.25
# Existing direct DFT regression uses 2e-15 for the same FFT and scale.
DFT_ATOL = 2e-15


def direct_dft(mix, stems, epsilon):
    """Independent full DFT and windowed overlap-add reference for NFFT=8."""
    n, hop = PARAMS["n_fft"], PARAMS["hop_length"]
    window = np.sin(np.pi * np.arange(n) / n)
    matrix = np.exp(-2j * np.pi * np.outer(np.arange(n), np.arange(n)) / n)
    inputs = [np.pad(y, ((n, n), (0, 0))) for y in (mix, *stems)]
    output = np.zeros_like(inputs[0])
    mass = np.zeros(len(output))
    spectra = []
    for start in range(0, len(output) - n + 1, hop):
        sl = slice(start, start + n)
        x, *guides = [matrix @ (item[sl] * window[:, None]) for item in inputs]
        raw = np.real(np.array(guides) * x.conj()) / (np.abs(x)**2 + epsilon)
        residual = x * (1 - np.mean(np.minimum(1, np.maximum(0, raw)), axis=0))
        spectra.append(residual)
        output[sl] += (matrix.conj().T @ residual).real * window[:, None] / n
        mass[sl] += window**2
    return output[n:-n] / mass[n:-n, None], np.array(spectra)


class C1ProjectedReal(unittest.TestCase):
    setUp = avg.IntegracionAvgWave.setUp
    replace_audio = avg.IntegracionAvgWave.replace_audio
    expect = avg.IntegracionAvgWave.expect

    def fixture(self, name="case"):
        with patch.object(historico, "N", 19):
            f = avg.IntegracionAvgWave.fixture(self, name)
        for branch in ("sdv", "sdi"):
            f.cfg["branch_" + branch]["config"] = {
                "fusion_domain": "mask_stft", "mask_extraction_mode": "projected_real",
                "weighting_scheme": "arithmetic", "epsilon": EPS, "stft_params": dict(PARAMS)}
        return f

    def state(self, f, reason, *, common=False):
        report = f.run({})
        self.expect(report, "BLOCKED", "BLOCKED" if common else "PASS_LIMITED")
        self.assertIn(reason, report["branches"]["sdv"]["reason"])
        self.assertFalse((f.output / "SDV.wav").exists())
        self.assertIsNone(report["diagnostic_residual"])
        self.assertEqual(report["validation"]["C7"], "NOT_EXECUTED")
        return report

    def change_mix(self, f, data, subtype):
        path = f.case / "mix.wav"
        sf.write(path, data, historico.SR, subtype=subtype)
        f.cfg["mix_original"].update(historico.desc(path), subtype=subtype)
        for branch in ("sdv", "sdi"):
            for i, record in enumerate(f.records[branch]):
                req = record["request"]
                req_path = f.case / req["artifact"]["file_path"]
                payload = json.loads(req_path.read_text())
                payload["mix_sha256"] = f.cfg["mix_original"]["sha256"]
                historico.dump(req_path, payload)
                req["artifact"] = historico.desc(req_path)
                review = f.reviews[i + (4 if branch == "sdi" else 0)]
                review["request_sha256"] = req["artifact"]["sha256"]
                review["binding"]["mix_sha256"] = payload["mix_sha256"]

    def test_B01_roundtrip(self):
        active = np.linspace(-0.25, 0.375, 19)
        for right in (np.zeros(19), active[::-1] * 0.5):
            with self.subTest(null=not np.any(right)):
                mix = np.column_stack((active, right))
                metrics = {}
                c1.Transform(PARAMS, len(mix)).roundtrip(mix, metrics)
                for m in metrics.values():
                    self.assertLessEqual(m["relative_rms"], c1.RMS_LIMIT)
                    self.assertLessEqual(m["normalized_max"], c1.PEAK_LIMIT)
                if not np.any(right):
                    self.assertEqual(metrics["R"], {"relative_rms": 0, "normalized_max": 0})

    def test_B02_overlap(self):
        t = c1.Transform(PARAMS, 19)
        np.testing.assert_allclose(t.mass[t.keep], 2, atol=DFT_ATOL, rtol=0)
        for params, reason in (({"hop_length": 8}, "NOLA"),
                               ({"hop_length": 4, "analysis_window": "hann"}, "COLA"),
                               ({"hop_length": 3}, "debe dividir")):
            with self.subTest(params=params), self.assertRaisesRegex(c1.Blocked, reason):
                c1.Transform({**PARAMS, **params}, 19)
        # Force a coverage defect independently of the periodic window test.
        with patch.object(c1, "range", return_value=range(1), create=True):
            with self.assertRaisesRegex(c1.Blocked, "NOLA incumplida en muestras de borde"):
                c1.Transform(PARAMS, 19)

    def test_B03_independence_direction(self):
        original, changed = self.fixture("original"), self.fixture("changed")
        stem = changed.stems["sdv"][0].copy()
        stem[:, 0] += 1024
        self.replace_audio(changed, "sdv", 0, stem)
        changed.stems["sdv"][0] = stem
        outputs = []
        for f in (original, changed):
            report = f.run({})
            self.expect(report)
            result = {}
            for branch in ("sdv", "sdi"):
                state = report["branches"][branch]
                self.assertEqual(state["configuration"], f.cfg["branch_" + branch]["config"])
                self.assertEqual(state["weights_shared_lr"], [0.25] * 4)
                self.assertEqual(state["variant"], "projected_real")
                self.assertEqual(state["stft_geometry"]["crop_frames"], 19)
                self.assertEqual(state["stft_geometry"]["padding_each_edge"], 8)
                self.assertEqual(state["output_sha256"],
                                 historico.desc(f.output / state["output"])["sha256"])
                actual, rate = sf.read(f.output / state["output"], dtype="int16")
                self.assertEqual(rate, historico.SR)
                expected, _ = direct_dft(f.mix / 32768,
                                         [s / 32768 for s in f.stems[branch]], EPS)
                np.testing.assert_array_equal(actual, np.rint(expected * 32768))
                result[branch] = actual
            outputs.append(result)
        np.testing.assert_array_equal(outputs[0]["sdv"][:, 1], outputs[1]["sdv"][:, 1])
        np.testing.assert_array_equal(outputs[0]["sdi"], outputs[1]["sdi"])
        self.assertFalse(np.array_equal(outputs[0]["sdv"][:, 0], outputs[1]["sdv"][:, 0]))
        self.assertFalse(np.array_equal(outputs[0]["sdv"], outputs[0]["sdi"]))

    def test_B04_analytic_bin(self):
        t = c1.Transform(PARAMS, 1)
        values = np.ones((1, 2))
        # Inject one bin (all slots alike); observe the residual before synthesis.
        for x in (1, 0):
            with self.subTest(x=x):
                coeffs = [np.full(5, v, dtype=complex) for v in (x, 1, 1j, -1, 4)]
                with patch.object(t, "analyze", side_effect=coeffs * (2 * len(t.offsets))), \
                        patch.object(t, "accumulate") as accumulate:
                    t.projected(values, [values] * 4, 1.0)
                self.assertEqual(accumulate.call_count, 2 * len(t.offsets))
                for call in accumulate.call_args_list:
                    np.testing.assert_array_equal(call.args[2], x * 5 / 8)

    def test_B05_energy_silence_epsilon(self):
        mix = np.column_stack((np.zeros(9), np.linspace(1, 2, 9) * 1e-15))
        result = c1.Transform(PARAMS, 9).projected(mix, [mix / 2] * 4, EPS)
        np.testing.assert_array_equal(result[:, 0], 0)
        np.testing.assert_allclose(result[:, 1], mix[:, 1], atol=1e-28, rtol=0)
        for i, (epsilon, reason) in enumerate(((None, "epsilon"), (0, "positivo"),
                                               (-1, "positivo"), ("NaN", "epsilon"))):
            with self.subTest(epsilon=epsilon):
                f = self.fixture(f"epsilon-{i}")
                cfg = f.cfg["branch_sdv"]["config"]
                if epsilon is None:
                    cfg.pop("epsilon")
                    reason = "configuración incompatible"
                else:
                    cfg["epsilon"] = epsilon
                self.state(f, reason)
        for epsilon in (np.nextafter(0.0, 1.0), np.finfo(float).max):
            t = c1.Transform(PARAMS, 9)
            expected, _ = direct_dft(mix, [mix / 2] * 4, epsilon)
            np.testing.assert_allclose(t.projected(mix, [mix / 2] * 4, epsilon),
                                       expected, atol=1e-28, rtol=0)
        f = self.fixture("silent-mix")
        self.change_mix(f, np.zeros_like(f.mix), "PCM_16")
        self.state(f, "silencio digital completo", common=True)

    def test_B06_edges_consistency(self):
        for n in (3, 9):
            with self.subTest(n=n):
                mix = np.zeros((n, 2))
                mix[0], mix[-1] = [0.5, -0.25], [-0.125, 0.25]
                stems = [np.roll(mix, i + 1, axis=0) / 2 for i in range(4)]
                expected, target = direct_dft(mix, stems, EPS)
                t = c1.Transform(PARAMS, n)
                actual = t.projected(mix, stems, EPS)
                self.assertEqual(actual.shape, (n, 2))
                np.testing.assert_allclose(actual, expected, atol=DFT_ATOL, rtol=0)
                _, reanalysis = direct_dft(actual, [actual * 0] * 4, EPS)
                self.assertFalse(np.allclose(target, reanalysis, atol=DFT_ATOL, rtol=0))

    def test_B07_wav_formats_and_range(self):
        for subtype in ("PCM_16", "PCM_24", "FLOAT"):
            with self.subTest(subtype=subtype):
                f = self.fixture(subtype)
                self.change_mix(f, f.mix / 32768, subtype)
                report = f.run({})
                self.expect(report)
                for branch in ("sdv", "sdi"):
                    p = f.output / report["branches"][branch]["output"]
                    samples, rate = sf.read(p, always_2d=True)
                    self.assertEqual((sf.info(p).subtype, samples.shape, rate),
                                     (subtype, (19, 2), historico.SR))
                    expected, _ = direct_dft(f.mix / 32768,
                                             [s / 32768 for s in f.stems[branch]], EPS)
                    if subtype == "FLOAT":
                        expected = expected.astype(np.float32)
                    else:
                        scale = 1 << (int(subtype.split("_")[1]) - 1)
                        expected = np.rint(expected * scale) / scale
                    np.testing.assert_array_equal(samples, expected)
                path = self.root / f"overflow-{subtype}.wav"
                info = dict(subtype=subtype, frames=1, channels=2, sample_rate=8000, format="WAV")
                maximum = 1.0 if subtype != "FLOAT" else float(np.finfo(np.float32).max) * 2
                for value, reason in ((maximum, "fuera del rango"), (np.inf, "no finita")):
                    with self.assertRaisesRegex(c1.Blocked, reason):
                        c1.encode(path, np.array([[value, 0.0]]), info)
                    self.assertFalse(path.exists())
        f = self.fixture("nan-guide")
        guide = f.stems["sdv"][0].astype(float) / 32768
        guide[1, 0] = np.nan
        self.replace_audio(f, "sdv", 0, guide, subtype="FLOAT")
        self.state(f, "muestras no finitas")

    def test_B07_nonfinite_before_clip(self):
        # Inject spectra only after the SDV roundtrip. The unaffected SDI
        # still runs the real transforms and publishes its WAV.
        projected = c1.Transform.projected
        for label, x, stem, epsilon in (
                ("denominador", 1e200, 1, EPS),
                ("numerador", 1, np.inf, EPS),
                ("cociente", 1e-160, 1e200, np.nextafter(0.0, 1.0))):
            with self.subTest(label=label):
                f = self.fixture(label)
                calls = iter((True, False))

                def inject(transform, mix, guides, original_epsilon):
                    if next(calls):
                        coeffs = [np.full(5, v, dtype=complex) for v in (x, stem, 0, 0, 0)]
                        with patch.object(transform, "analyze",
                                          side_effect=coeffs * (2 * len(transform.offsets))), \
                                np.errstate(over="raise", invalid="raise", divide="raise"):
                            return projected(transform, mix, guides, epsilon)
                    return projected(transform, mix, guides, original_epsilon)

                with patch.object(c1.Transform, "projected", inject):
                    report = self.state(f, f"{label} no finito")
                self.assertIn("canal L, trama 0", report["branches"]["sdv"]["reason"])

    def test_B08_residual(self):
        f = self.fixture()
        report = f.run({})
        self.expect(report)
        sdv, sdi = (sf.read(f.output / f"{b}.wav")[0] for b in ("SDV", "SDI"))
        residual = f.mix / 32768 - (sdv + sdi)
        for index, label in enumerate(("L", "R")):
            m = report["diagnostic_residual"][label]
            r = residual[:, index]
            self.assertGreater(m["peak"], 0)
            self.assertEqual(m["peak"], np.max(np.abs(r)))
            self.assertEqual(m["rms"], np.sqrt(np.mean(r**2)))

    def test_B09_blocking(self):
        f = self.fixture("partial")
        f.cfg["branch_sdv"]["config"]["stft_params"]["hop_length"] = 8
        self.state(f, "NOLA")
        self.assertTrue((f.output / "SDI.wav").exists())
        f = self.fixture("common")
        f.cfg["mix_original"]["sha256"] = "0" * 64
        self.state(f, "SHA-256 no coincide", common=True)
        self.assertFalse((f.output / "SDI.wav").exists())
