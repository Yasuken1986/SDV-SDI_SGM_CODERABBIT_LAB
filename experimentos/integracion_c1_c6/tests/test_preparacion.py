"""Only artificial WAVs and review artifacts in temporary directories."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from experimentos.consenso_4.tests.fixtures import CONFIG
from experimentos.integracion_c1_c6.consensos import BRANCHES, run_synthetic
from experimentos.integracion_c1_c6.preparacion import WavPreparation, admit_c4_manifest
import test_integracion_avg_wave as avg_fixtures
from test_flujo_sintetico import historico


def _seal(f):
    for name, rows in f.rows.items():
        for i, row in enumerate(rows):
            record = f.case / f"{name}{i}-evidence.json"
            historico.dump(record, f.records[name][i])
            row["evidence"] = historico.desc(record)
            review = f.reviews[i + (4 if name == "sdi" else 0)]
            artifact = f.trust / f"{name}{i}-alignment.json"
            historico.dump(artifact, dict(mix_sha256=f.cfg["mix_original"]["sha256"],
                estimate_sha256=row["sha256"], role=row["role"], residual_offset=0,
                residual_trim=0, residual_latency=0, polarity="coherent"))
            review["checks"]["alignment_and_polarity"] = dict(
                result="consistent", reference="synthetic test", artifact=historico.desc(artifact))
    historico.dump(f.registry, f.external)
    return {"branch_" + name: rows for name, rows in f.rows.items()}


def _spec(method, name):
    spec = dict(stft_params=dict(n_fft=64, hop_length=16, center_padding="zero",
                                 analysis_window="hann_periodic", synthesis_window="hann_periodic"),
                fusion_domain="mask_stft", mask_extraction_mode="projected_real",
                projected_epsilon_power=1e-8)
    if method == "c2":
        return dict(**spec, method="median", params={})
    scales = dict(mix_energy_floor=1e-7, proj_excess_scale=1.0)
    transient = dict(hpss_time_kernel=3, hpss_freq_kernel=3, hpss_gamma=2.0,
                     flux_scale=1.0, flux_mix_weight=.5)
    if name == "branch_sdv":
        scales.update(decay_slope_scale=1.0, rel_span_scale=.5)
        transient.update(vad_attack_ms=2.0, vad_release_ms=6.0)
    else:
        scales["sil_ratio_scale"] = 1.0
    return dict(**spec, des=dict(
        band_edges_hz=[0.0, 1250., 4000.], vocal_band_hz=[125., 2500.],
        energy_floors_and_scales=scales, transient_params=transient, des_scale=3.0,
        alpha_reg=1.0, alpha_pen=1.0, safety_fallback=dict(den_eps=1e-12, sum_tol=1e-12),
        prior_weights="uniform", model_profiles={}, penalty_convex_weights={"e_quad": .5,
            "e_decay" if name == "branch_sdv" else "e_sil": .5}, tau_config=1e-12),
        h3=dict(stage_domain="soft_mask_proj", stage_aggregator="huber_within_des",
                margin_comp=100.0, band_kernel=[1.0], lambda_t=0.0, huber=dict(huber_delta=1.5,
                    min_scale_floor=1e-6, max_iters=8, conv_tol=1e-12, den_eps=1e-12)))


class PreparationTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def fixture(self, name, *, changed=False):
        f = historico.Fixture(self.root / name, core=True)
        if changed:
            stem = f.stems["sdv"][0].copy()
            stem[:, 0] //= -2
            avg_fixtures.IntegracionAvgWave.replace_audio(self, f, "sdv", 0, stem)
        rows = _seal(f)
        return f, rows

    def execute(self, f, rows, method, output, specs=None):
        return run_synthetic(method, dict(synthetic_fixture=True, case_root=f.case,
            mix=f.cfg["mix_original"], wav_estimates=rows, trusted_review=f.registry,
            branches=specs if specs is not None else {n: _spec(method, n) for n in BRANCHES}),
            self.root / output)

    def test_c2_projection_matches_direct_fft_and_runs_both_branches(self):
        f, rows = self.fixture("baseline")
        producer = WavPreparation(f.case, f.cfg["mix_original"], rows,
                                  trusted_review_path=f.registry)
        spec = _spec("c2", "branch_sdv")
        prepared, info = producer.prepare("c2", "branch_sdv", spec)
        self.assertEqual(info["status"], "PASS_LIMITED")
        hann = np.hanning(65)[:-1]
        frame = 7
        for c in range(2):
            start = frame * 16
            mix = np.pad(f.mix[:, c] / 32768., (64, 64))[start:start+64]
            guide = np.pad(f.stems["sdv"][0][:, c] / 32768., (64, 64))[start:start+64]
            x, g = np.fft.rfft(mix * hann), np.fft.rfft(guide * hann)
            expected = np.maximum(0., np.minimum(1., (g*x.conj()).real / (
                np.abs(x)**2 + spec["projected_epsilon_power"])))
            np.testing.assert_array_equal(prepared["guides"][0]["mask"][c, frame], expected)
        result = self.execute(f, rows, "c2", "c2")
        self.assertEqual(result["status"], "PASS_LIMITED", result)
        changed, changed_rows = self.fixture("changed", changed=True)
        changed_producer = WavPreparation(changed.case, changed.cfg["mix_original"], changed_rows,
                                          trusted_review_path=changed.registry)
        altered, _ = changed_producer.prepare("c2", "branch_sdv", spec)
        a, b = [p["guides"][0]["mask"] for p in (prepared, altered)]
        np.testing.assert_array_equal(a[1], b[1])
        self.assertFalse(np.array_equal(a[0], b[0]))
        self.assertEqual(self.execute(changed, changed_rows, "c2", "c2-changed")["branches"]
                         ["branch_sdi"]["export"], result["branches"]["branch_sdi"]["export"])

    def test_c2_rejects_geometry_hash_and_unreviewed_alignment(self):
        for fault in ("samplerate", "hash", "alignment", "list"):
            with self.subTest(fault=fault):
                f, rows = self.fixture(fault)
                if fault == "samplerate":
                    rows["branch_sdv"][0]["sample_rate"] += 1
                    expected = "sample_rate"
                elif fault == "hash":
                    rows["branch_sdv"][0]["sha256"] = "3" * 64
                    expected = "SHA-256"
                elif fault == "alignment":
                    del f.reviews[0]["checks"]["alignment_and_polarity"]
                    historico.dump(f.registry, f.external)
                    expected = "alignment_and_polarity"
                else:
                    rows["branch_sdv"] = None
                    expected = "invalid_guide_list"
                r = self.execute(f, rows, "c2", fault+"-out")
                self.assertEqual(r["status"], "BLOCKED")
                self.assertIn(expected, r["branches"]["branch_sdv"]["reason"])
                self.assertEqual(r["branches"]["branch_sdi"]["status"], "PASS_LIMITED")
                self.assertFalse((self.root / (fault+"-out") / "SDV.wav").exists())

    def test_h3_scores_vary_repeat_and_preserve_channel_and_branch(self):
        f, rows = self.fixture("h3")
        cfg = _spec("c6", "branch_sdv")
        producer = WavPreparation(f.case, f.cfg["mix_original"], rows,
                                  trusted_review_path=f.registry)
        p, _ = producer.prepare("c6", "branch_sdv", cfg)
        repeated, _ = producer.prepare("c6", "branch_sdv", cfg)
        q = p["total_scores"]
        self.assertEqual(q.tobytes(), repeated["total_scores"].tobytes())
        self.assertGreater(np.ptp(q[0, 0]), 0)
        self.assertGreater(np.ptp(q[:, 0, 10]), 0)
        self.assertEqual(p["h3"]["guide_ids"], [row["id"] for row in rows["branch_sdv"]])
        new, nrows = self.fixture("h3-changed", changed=True)
        changed_producer = WavPreparation(new.case, new.cfg["mix_original"], nrows,
                                          trusted_review_path=new.registry)
        altered, _ = changed_producer.prepare("c6", "branch_sdv", cfg)
        np.testing.assert_array_equal(q[:, 1], altered["total_scores"][:, 1])
        self.assertFalse(np.array_equal(q[:, 0], altered["total_scores"][:, 0]))
        r = self.execute(f, rows, "c6", "h3-output")
        self.assertEqual(r["status"], "PASS_LIMITED", r)
        diag = r["branches"]["branch_sdv"]["consensus"]["channels"]["L"]
        self.assertTrue(all(len(cell["support"]) == 4 for cell in diag["bins"]))
        self.assertGreater(diag["counts"]["huber_within_des"], 0)
        self.assertIn("termination", diag["bins"][0]["irls"])
        changed_report = self.execute(new, nrows, "c6", "h3-changed-output")
        self.assertEqual(r["branches"]["branch_sdi"]["export"],
                         changed_report["branches"]["branch_sdi"]["export"])
        specs = {n: _spec("c6", n) for n in BRANCHES}
        specs["branch_sdv"]["h3"]["margin_comp"] = 0.0
        narrow = self.execute(f, rows, "c6", "h3-narrow", specs)["branches"]["branch_sdv"]
        self.assertTrue(any(len(cell["support"]) == 1 and cell["route"] == "linear_within_des"
                            for cell in narrow["consensus"]["channels"]["L"]["bins"]))

    def test_h3_rejects_cardinality_domain_and_nonpositive_des_scale(self):
        f, rows = self.fixture("h3-bad")
        for label in ("K", "domain", "des_scale"):
            with self.subTest(label=label):
                selected = deepcopy(rows)
                specs = {n: _spec("c6", n) for n in BRANCHES}
                if label == "K":
                    selected["branch_sdv"] = selected["branch_sdv"][:2]
                    expected = "insufficient_models"
                elif label == "domain":
                    specs["branch_sdv"]["h3"]["stage_domain"] = "soft_mask_mag"
                    expected = "invalid_h3_parameters_or_domain"
                else:
                    specs["branch_sdv"]["des"]["des_scale"] = 0.
                    expected = "des_scale"
                r = self.execute(f, selected, "c6", label, specs)
                a, b = (r["branches"][k] for k in BRANCHES)
                self.assertIn(expected, a["reason"])
                self.assertEqual(b["status"], "PASS_LIMITED")

    def test_c4_reviewed_mode_checks_evidence_contents_and_is_admission_only(self):
        f, rows = self.fixture("c4")
        path = f.case / "manifest.json"
        manifest = dict(admission_mode="reviewed_real", mix=f.cfg["mix_original"], branches=rows)
        historico.dump(path, manifest)
        config = {n: CONFIG for n in BRANCHES}
        result = admit_c4_manifest(path, config, trusted_review_path=f.registry)
        self.assertEqual(result["status"], "PASS_LIMITED", result)
        self.assertEqual(result["processing"], "NOT_EXECUTED")
        self.assertTrue(all(len(b["guides"]) == 4 for b in result["branches"].values()))
        # Even with updated hashes in the external registry, inverted polarity blocks intake.
        artifact = f.trust / "sdv0-alignment.json"
        alignment = json.loads(artifact.read_text())
        alignment["polarity"] = "inverted"
        historico.dump(artifact, alignment)
        f.reviews[0]["checks"]["alignment_and_polarity"]["artifact"] = historico.desc(artifact)
        historico.dump(f.registry, f.external)
        blocked = admit_c4_manifest(path, config, trusted_review_path=f.registry)
        self.assertEqual(blocked["status"], "BLOCKED")
        self.assertIn("alignment_polarity", blocked["branches"]["branch_sdv"]["reason"])
        self.assertEqual(blocked["branches"]["branch_sdi"]["status"], "PASS_LIMITED")
        manifest["synthetic_fixture"] = True
        historico.dump(path, manifest)
        with self.assertRaisesRegex(ValueError, "invalid_c4_admission_manifest"):
            admit_c4_manifest(path, config, trusted_review_path=f.registry)

    def test_c4_rejects_self_review_and_cross_branch_duplicate(self):
        f, rows = self.fixture("c4-bad")
        path = f.case / "manifest.json"
        manifest = dict(admission_mode="reviewed_real", mix=f.cfg["mix_original"], branches=rows)
        historico.dump(path, manifest)
        config = {n: CONFIG for n in BRANCHES}
        inside = f.case / "registry.json"
        historico.dump(inside, f.external)
        result = admit_c4_manifest(path, config, trusted_review_path=inside)
        self.assertTrue(all("separado" in b["reason"] for b in result["branches"].values()))
        rows["branch_sdv"][0]["id"] = rows["branch_sdi"][0]["id"]
        historico.dump(path, manifest)
        result = admit_c4_manifest(path, config, trusted_review_path=f.registry)
        self.assertTrue(all(b["reason"] == "duplicate_estimate_id_or_sha256"
                            for b in result["branches"].values()))
