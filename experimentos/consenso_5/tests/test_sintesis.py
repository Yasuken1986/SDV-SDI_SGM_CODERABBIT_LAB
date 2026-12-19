"""Campaña integral C5. Solo expedientes generados en directorios efímeros."""
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

from experimentos.consenso_5 import sintesis as s
from experimentos.integracion_c1_c6.tests.test_preparacion import _seal, historico, avg_fixtures


def grid(n, hop, window="hann_periodic"):
    return dict(n_fft=n, hop_length=hop, window=window, padding="center_zero", scale="backward")


PARAMS = dict(num_eps=2.**-28, den_eps_amp=2.**-30, mix_energy_floor=2.**-40, Mmax=2.)


class Fourier(unittest.TestCase):
    def test_roundtrips(self):
        for n in (1, 16, 37, 61):
            t = np.arange(n)
            sine = np.sin(2*np.pi*t/9)
            for p in (grid(16, 8), grid(15, 4, "sqrt_hann_periodic"), grid(8, 3)):
                for x in (np.zeros(n), (t == 0)*1., (t == n-1)*1., sine, sine+.5*np.cos(t)):
                    with self.subTest(params=p, frames=n):
                        diag = {}
                        s.Grid(p, n).check(x, diag)
                        self.assertTrue(diag["nola_covered"])
                        if np.any(x):
                            self.assertLessEqual(diag["error"], 1e-10)
                        else:
                            self.assertTrue(diag["silent_exact"])

    def test_stable_extremes(self):
        for value in (math.ulp(0.), float.fromhex("0x1.fffffffffffffp1023")):
            x = np.full(4, value)
            self.assertEqual(s._relative(x, -x, 0.), 2.)

    def test_inclusive_limit_and_silence(self):
        g = s.Grid(grid(8, 4), 2)
        x = np.array([1., 0.])
        for error in (1e-10, math.nextafter(1e-10, math.inf)):
            with patch.object(g, "inverse", return_value=np.array([1., error])):
                diag = {}
                if error == 1e-10:
                    g.check(x, diag)
                else:
                    with self.assertRaisesRegex(ValueError, "relative_l2"):
                        g.check(x, diag)
                self.assertEqual(diag["error"], error)
        with patch.object(g, "inverse", return_value=np.array([math.ulp(0.), 0.])):
            with self.assertRaisesRegex(ValueError, "silence_changed"):
                g.check(np.zeros(2), {})

    def test_phase_gate_cap_and_range(self):
        x = np.array([[0j, .25j, .5j, 1j, -1j, 1+1j, 2j]])
        guides = np.array([[1., 1., 1., .5, 1., 2-2j, 8.]])
        diag, report = {}, dict(counts=dict(visited=0, normal=0, fallback=0, rejected=0))
        def run(values):
            return s._retire(values, [guides, guides], [1., 1.],
                             dict(PARAMS, mix_energy_floor=.25), diag, report)
        np.testing.assert_array_equal(run(x), [[0j, 0j, 0j, .5j, -1j, 2+2j, 4j]])
        self.assertEqual(report["counts"]["fallback"], 3)
        with self.assertRaisesRegex(s.cert.CellRejected, "energy_out_of_range"):
            run(np.array([[complex(2.**600)]]))
        guides = np.array([[float.fromhex("0x1.fffffffffffffp1023")]])
        with self.assertRaisesRegex(s.cert.CellRejected, "log_gain_above_range"):
            run(np.array([[.75+0j]]))


class Campaign(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        with patch.object(historico, "N", 61):
            f = self.f = historico.Fixture(self.root, core=True)
        self.rows = _seal(f)
        self.add_provenance()
        self.specs = {}
        for branch, p in zip(s.BRANCHES, (grid(16, 8), grid(12, 5, "sqrt_hann_periodic"))):
            self.specs[branch] = dict(**PARAMS, fusion_representation="log_ratio_geom",
                low_energy_fallback_mode="zero_output", roundtrip_check="relative_l2_1e-10",
                stft_global_norm_floor=1e-12, stft_params=p,
                weights={r["model_id"]: float(i) for i, r in enumerate(self.rows[branch])})

    def add_provenance(self, mix_recipe="tones", variants=None):
        mix = self.f.cfg["mix_original"]
        mix["synthetic_provenance"] = dict(generator=s.SYNTHETIC_GENERATOR,
                                         recipe=mix_recipe, sha256=mix["sha256"])
        for branch, rows in self.rows.items():
            for row in rows:
                row["synthetic_provenance"] = dict(generator=s.SYNTHETIC_GENERATOR,
                    recipe=(variants or {}).get(row["id"], "scaled"), sha256=row["sha256"],
                    mix_sha256=mix["sha256"], branch=branch, guide_id=row["id"],
                    job_id=row["mvsep_job_id"], model_id=row["model_id"])

    def run_case(self, name, error=None):
        dest = self.root / name
        before = set(self.root.iterdir())
        report = s.synthesize(self.f.case, self.f.cfg["mix_original"], self.rows,
                              self.f.registry, self.specs, dest, output_subtype="PCM_16")
        counts = report["counts"]
        self.assertEqual(counts["visited"], sum(counts[k] for k in ("normal","fallback","rejected")))
        if error:
            self.assertEqual(report.get("code"), error, report.get("reason"))
            self.assertEqual(report["status"], "BLOCKED")
            self.assertNotIn("outputs", report)
            path = self.root / (name+".failure.json")
            self.assertEqual(set(self.root.iterdir()) - before, {path})
            self.assertFalse(list(dest.rglob("*.wav")))
            print(json.dumps(dict(case=name, code=error, stage=report["stage"], reason=report["reason"],
                branch=report["branch"], channel=report["channel"], coordinate=report["coordinate"],
                counts=counts, partial_wavs=0, roundtrip=report.get("branches", {}).get(
                    report["branch"], {}).get("channels", {}).get(report["channel"], {}).get("roundtrip")), sort_keys=True))
        else:
            self.assertEqual(report["status"], "PASS_LIMITED", report.get("reason"))
            self.assertEqual(counts["visited"], report["budget"]["planned_cells"])
            self.assertEqual(sorted(p.name for p in dest.iterdir()), ["SDI.wav","SDV.wav","report.json"])
            path = dest / "report.json"
        self.assertEqual(json.loads(path.read_text()), json.loads(json.dumps(report)))
        return report

    def test_repeat_and_consistency(self):
        first = self.run_case("one")
        self.assertEqual(first, self.run_case("two"))
        for path in (self.root/"one").iterdir():
            self.assertEqual(path.read_bytes(), (self.root/"two"/path.name).read_bytes())
        for branch in s.BRANCHES:
            for channel in s.CHANNELS:
                diag = first["branches"][branch]["channels"][channel]
                self.assertLessEqual(diag["roundtrip"]["error"], 1e-10)
                self.assertEqual(diag["delta_stft_status"], "evaluated")
                self.assertGreater(diag["delta_stft"], 0.)
                self.assertTrue(any("mpfr" in event for event in diag["events"]))
        print("REPORT_JSON", json.dumps(first, sort_keys=True))

    def test_silent_mix(self):
        f = self.f
        path = f.case / "mix.wav"
        sf.write(path, np.zeros_like(f.mix), historico.SR, subtype="PCM_16")
        f.cfg["mix_original"].update(historico.desc(path))
        digest = f.cfg["mix_original"]["sha256"]
        requests = f.records["sdv"] + f.records["sdi"]
        for record, review in zip(requests, f.reviews, strict=True):
            request = record["request"]
            path = f.case / request["artifact"]["file_path"]
            historico.dump(path, dict(json.loads(path.read_text()), mix_sha256=digest))
            request["artifact"] = historico.desc(path)
            review["request_sha256"] = request["artifact"]["sha256"]
            review["binding"]["mix_sha256"] = digest
        self.rows = _seal(f)
        self.add_provenance(mix_recipe="silence")
        result = self.run_case("silence")
        for name in s.BRANCHES:
            for diag in result["branches"][name]["channels"].values():
                self.assertTrue(diag["roundtrip"]["silent_exact"])
            self.assertFalse(sf.read(self.root/"silence"/result["outputs"][name]["file"])[0].any())

    def test_zero_retirement(self):
        for spec in self.specs.values():
            spec["mix_energy_floor"] = 1e6
        result = self.run_case("zero")
        self.assertEqual(result["counts"]["fallback"], result["counts"]["visited"])
        for branch in s.BRANCHES:
            for diag in result["branches"][branch]["channels"].values():
                self.assertIsNone(diag["delta_stft"])
                self.assertEqual(diag["delta_stft_status"], "below_norm_floor")
        for name in ("SDV", "SDI"):
            np.testing.assert_array_equal(sf.read(self.root/"zero"/(name+".wav"), dtype="int16")[0],
                                          self.f.mix)

    def test_temporal_subtraction(self):
        inverse = s.Grid.inverse
        estimates = []
        def observe(grid, spectrum):
            signal = inverse(grid, spectrum)
            estimates.append(signal.copy())
            return signal
        with patch.object(s.Grid, "inverse", observe), patch.object(s.c1, "encode", wraps=s.c1.encode) as writer:
            self.run_case("subtract")
        self.assertEqual(len(estimates), 8)
        for name, start in (("SDV", 4), ("SDI", 6)):
            original = self.f.mix.astype(float) / 32768
            expected_float = original - np.column_stack(estimates[start:start+2])
            np.testing.assert_array_equal(writer.call_args_list[(start-4)//2].args[1], expected_float)
            expected = np.rint(expected_float*32768)
            np.testing.assert_array_equal(sf.read(self.root/"subtract"/(name+".wav"), dtype="int16")[0],
                                          expected)

    def test_isolation(self):
        self.run_case("baseline")
        for short, other, channel in (("sdv","sdi",0), ("sdi","sdv",1)):
            stem = self.f.stems[short][1].copy()
            stem[:, channel] //= 3
            replace = avg_fixtures.IntegracionAvgWave.replace_audio
            replace(self, self.f, short, 1, stem)
            self.rows = _seal(self.f)
            self.add_provenance(variants={f"{short}1": ("scaled_left", "scaled_right")[channel]})
            self.run_case(short)
            for output in (short, other):
                def read(folder):
                    return sf.read(self.root/folder/(output.upper()+".wav"))[0]
                a, b = read("baseline"), read(short)
                if output == other:
                    np.testing.assert_array_equal(a, b)
                else:
                    np.testing.assert_array_equal(a[:,1-channel], b[:,1-channel])
                    self.assertTrue(np.any(a[:,channel] != b[:,channel]))
            replace(self, self.f, short, 1, self.f.stems[short][1])

    def test_review_and_config(self):
        check = self.f.reviews[-1]["checks"]["alignment_and_polarity"]
        check["result"] = "inconsistent"
        historico.dump(self.f.registry, self.f.external)
        r = self.run_case("polarity", "invalid_synthesis_input")
        self.assertIn("alignment_or_polarity", r["reason"])
        self.rows = _seal(self.f)
        spec = self.specs["branch_sdi"]
        for key, value in (("Mmax", .5), ("num_eps", math.nan), ("den_eps_amp", 0.),
                           ("fusion_representation", "logit_mask"), ("weights", {})):
            with patch.dict(spec, {key:value}):
                self.run_case(key, "invalid_synthesis_configuration")
        self.rows["branch_sdv"][0]["sha256"] = "f"*64
        self.run_case("hash", "synthetic_scope_rejected")

    def test_nola_and_coverage(self):
        for hop, reason in ((12,"nola"), (13,"coverage_gap")):
            self.specs["branch_sdi"]["stft_params"]["hop_length"] = hop
            r = self.run_case(reason, "stft_roundtrip_failed")
            self.assertEqual(r["reason"], reason)
            self.assertEqual(r["counts"]["visited"], 0)

    def test_failure_channels_and_inverse(self):
        inverse = s.Grid.inverse
        for fail, reason in ((1,"relative_l2"), (2,"length"), (4,"nonfinite_roundtrip"),
                             (7,"reconstruction_failed")):
            calls = 0
            def inject(grid, x):
                nonlocal calls
                calls += 1
                y = inverse(grid, x)
                if calls == fail:
                    if fail == 2:
                        return y[:-1]
                    y[0] = math.nan if fail >= 4 else 1.
                return y
            with patch.object(s.Grid, "inverse", inject):
                r = self.run_case(reason, reason if fail == 7 else "stft_roundtrip_failed")
            self.assertEqual(r["channel"], "L" if fail % 2 else "R")
            if fail < 5:
                self.assertEqual(r["counts"]["visited"], 0)
                self.assertEqual(r["reason"], reason)
                diag = r["branches"][r["branch"]]["channels"][r["channel"]]["roundtrip"]
                self.assertEqual(diag["subreason"], reason)
                self.assertEqual(diag["tolerance"], 1e-10)
                self.assertEqual(diag["stft_params"], self.specs[r["branch"]]["stft_params"])
                if fail == 1:
                    self.assertGreater(diag["error"], 1e-10)

    def test_rejection_prefix(self):
        real = s.cert.certify_cell
        calls = 0
        def reject(*args, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 5:
                raise s.cert.CellRejected("magnitude_precision_limit")
            return real(*args, **kwargs)
        with patch.object(s.cert, "certify_cell", reject):
            r = self.run_case("precision", "magnitude_precision_limit")
        self.assertEqual(r["counts"]["visited"], 5)
        self.assertEqual(r["counts"]["rejected"], 1)
        self.assertEqual(r["coordinate"], dict(frame=0, bin=4, ordinal=4))

    def test_corrupt_temporary(self):
        real = s.c1.encode
        def corrupt(path, values, info):
            recorded = real(path, values, info)
            path.write_bytes(path.read_bytes() + b"extra")
            return recorded
        with patch.object(s.c1, "encode", corrupt):
            result = self.run_case("corrupt", "output_verification_failed")
            self.assertEqual(result["reason"], "wav_readback")

    def test_export_abort(self):
        real = s.c1.encode
        def fail(path, values, info):
            if path.name == "SDI.wav":
                self.assertTrue((path.parent/"SDV.wav").is_file())
                self.assertFalse((self.root/"write").exists())
                raise OSError("synthetic write failure")
            return real(path, values, info)
        with patch.object(s.c1, "encode", fail):
            self.run_case("write", "output_verification_failed")

    def test_publish_abort_and_no_replace(self):
        publish = s._publish

        def fail(stage, dest):
            # Inject a WAV transaction failure and publish its JSON with the real syscall.
            if stage.is_file():
                return publish(stage, dest)
            self.assertEqual(len(list(stage.glob("*.wav"))), 2)
            self.assertTrue((stage/"report.json").is_file())
            self.assertFalse(dest.exists())
            raise OSError("synthetic publish failure")
        with patch.object(s, "_publish", fail):
            self.run_case("publish", "atomic_publish_failed")
        dest = self.root/"occupied"
        dest.mkdir()
        self.run_case("occupied", "atomic_publish_failed")
        self.assertEqual(list(dest.iterdir()), [])
