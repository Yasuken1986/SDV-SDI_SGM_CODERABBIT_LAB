"""Synthetic integration tests only; all WAVs are generated under TemporaryDirectory."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

from auditorias.validacion_inv3 import fixtures as c3_fixtures
from experimentos.consenso_4.tests.fixtures import fixture as fixture_c4
from experimentos.consenso_2.adaptador_mascaras import mask_sha256
from experimentos.integracion_c1_c6.consensos import BRANCHES, SCOPES, mask_grid, run_synthetic
import test_integracion_unificada as c1_fixtures
from test_flujo_sintetico import historico


def digest_file(path):
    return sha256(path.read_bytes()).hexdigest()


def snapshot(root):
    return {p.relative_to(root).as_posix(): digest_file(p)
            for p in root.rglob("*") if p.is_file()}


class Integration(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.inputs = self.root / "input"
        self.inputs.mkdir()

    def execute(self, method, request, name):
        initial = snapshot(self.inputs)
        out = self.root / name
        result = run_synthetic(method, {"synthetic_fixture": True, **request}, out)
        self.assertEqual(snapshot(self.inputs), initial)
        self.assertEqual(json.loads((out / "report.json").read_text()), result)
        self.assertEqual(result["C7"], "NOT_EXECUTED")
        self.assertEqual(result["method"], method)
        for state in result["branches"].values():
            if state["status"] != "PASS_LIMITED":
                self.assertNotIn("export", state)
            else:
                e = state["export"]
                path = out / e["path"]
                actual, sr = sf.read(path, always_2d=True)
                self.assertEqual(e["sample_rate"], sr)
                self.assertEqual((e["frames"], e["channels"]), actual.shape)
                self.assertEqual(e["sha256"], digest_file(path))
                self.assertEqual(e["sample_sha256_f64le"],
                                 sha256(actual.astype("<f8").tobytes()).hexdigest())
        return result, out

    def pair(self, result):
        self.assertEqual(result["status"], "PASS_LIMITED", result)
        for state in result["branches"].values():
            self.assertEqual(state["status"], "PASS_LIMITED")
            e = state["export"]
            self.assertEqual({k: e[k] for k in ("frames", "sample_rate", "channels")},
                             {k: result["mix"][k] for k in ("frames", "sample_rate", "channels")})

    def read(self, result, out, branch):
        return sf.read(out / result["branches"][branch]["export"]["path"],
                       always_2d=True)[0]

    def same_samples(self, a, b):
        self.assertEqual({k: v["export"]["sample_sha256_f64le"] for k, v in a["branches"].items()},
                         {k: v["export"]["sample_sha256_f64le"] for k, v in b["branches"].items()})

    def test_c1_both_variants_match_native_and_repeat(self):
        for variant in ("avg_wave", "projected_real"):
            with self.subTest(variant=variant):
                f = c1_fixtures.C1UnifiedTests.fixture(self, variant, variant)
                f.cfg["variant"] = variant
                with patch.object(historico, "ROOT", self.root, create=True):
                    native = f.run({})
                request = {"config": f.case / "config.json", "trusted_review": f.registry}
                case_before = snapshot(f.case)
                results, out = self.execute("c1", request, variant + "-integration")
                repeated, _ = self.execute("c1", request, variant + "-repeat")
                self.pair(results)
                self.same_samples(results, repeated)
                self.assertEqual(results["requested_variant"], variant)
                for name in BRANCHES:
                    short = name.removeprefix("branch_")
                    state = results["branches"][name]
                    self.assertEqual(state["dispatched_variant"], variant)
                    self.assertEqual(state["export"]["variant"], variant)
                    np.testing.assert_array_equal(self.read(results, out, name),
                        sf.read(f.output / native["branches"][short]["output"])[0])
                self.assertEqual(snapshot(f.case), case_before)

    def _mix(self):
        mix = np.column_stack((np.arange(1, 18) / 64, -np.arange(17, 0, -1) / 64))
        path = self.inputs / "mix.wav"
        sf.write(path, mix, 8000, subtype="FLOAT")
        desc = dict(file_path=path.name, sha256=digest_file(path), frames=len(mix),
                    sample_rate=8000, channels=2, duration_seconds=len(mix) / 8000, subtype="FLOAT")
        return mix, dict(case_root=self.inputs, mix=desc, branches={})

    def _masks(self, method):
        mix, request = self._mix()
        stft = dict(n_fft=8, hop_length=2, center_padding="zero", analysis_window="sqrt_hann_periodic",
                    synthesis_window="sqrt_hann_periodic")
        grid, shape = mask_grid(stft, request["mix"])
        for i, name in enumerate(BRANCHES):
            context = dict(branch=name, target_scope=SCOPES[name], mix_sha256=request["mix"]["sha256"],
                           grid_id=grid, channels=["L", "R"])
            values = np.empty((3, *shape), dtype=np.float64)
            for k, left in enumerate((0, .25, .5)):
                values[k, 0] = left + i * .25
                values[k, 1] = .125 + i * .5
            if method == "c2":
                context.update(mask_extraction_mode="projected_real", frames=shape[1],
                               bins=shape[2], dtype=values.dtype.str, branch_config_sha256="2" * 64)
                guides = [dict(**context, guide_id=f"{name}{k}", model_id=f"m{k}",
                               model_config_sha256="3" * 64, source_sha256=str(k) * 64,
                               mask_sha256=mask_sha256(mask), mask=mask)
                          for k, mask in enumerate(values)]
                spec = dict(guides=guides, method="median", params={})
            else:
                spec = dict(values=values, total_scores=np.zeros((3, 2, shape[1], 1)),
                            h3=dict(guide_ids=["a", "b", "c"], guide_domains=["soft_mask_proj"] * 3,
                                    stage_domain="soft_mask_proj", stage_aggregator="linear_within_des",
                                    margin_comp=0.0, band_edges=[0, shape[2]], band_kernel=[1],
                                    lambda_t=0.0))
            request["branches"][name] = dict(stft_params=stft, context=context, **spec)
        return mix, request

    def _verify_mask_bridge(self, method):
        mix, request = self._masks(method)
        # Snapshot the precise supplied buffers rather than only checking their shapes.
        arrays = [arr for spec in request["branches"].values() for arr in (
            [g["mask"] for g in spec["guides"]] if method == "c2"
            else [spec["values"], spec["total_scores"]])]
        before = [arr.tobytes() for arr in arrays]
        results, out = self.execute(method, request, "nominal")
        repeat, _ = self.execute(method, request, "repeat")
        self.pair(results)
        self.same_samples(results, repeat)
        self.assertEqual(results, repeat)
        for name, gain in zip(BRANCHES, ((.75, .875), (.5, .375))):
            # Constant residual gain is exact after FLOAT export for these dyadic samples.
            np.testing.assert_array_equal(self.read(results, out, name), mix * gain)
        self.assertEqual([arr.tobytes() for arr in arrays], before)
        changed = deepcopy(request)
        sdv = changed["branches"]["branch_sdv"]
        if method == "c2":
            for g in sdv["guides"]:
                g["mask"][0] += .125
                g["mask_sha256"] = mask_sha256(g["mask"])
        else:
            sdv["values"][:, 0] += .125
        after, after_dir = self.execute(method, changed, "perturbed")
        self.pair(after)
        np.testing.assert_array_equal(self.read(after, after_dir, "branch_sdv"),
                                      mix * (.625, .875))
        np.testing.assert_array_equal(self.read(after, after_dir, "branch_sdi"),
                                      self.read(results, out, "branch_sdi"))
        return request, results

    def test_c2_mask_bridge_and_declared_mix(self):
        request, results = self._verify_mask_bridge("c2")
        self.assertEqual(results["declared_mix_coordination"]["mix_identity"]["status"], "VALIDATED")
        request["branches"]["branch_sdv"]["context"]["mix_sha256"] = "a" * 64
        result, out = self.execute("c2", request, "wrong-mix")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["branches"]["branch_sdv"]["reason"], "mix_sha256_mismatch")
        self.assertEqual(result["branches"]["branch_sdi"]["status"], "PASS_LIMITED")
        self.assertFalse((out / "SDV.wav").exists())

    def test_c3_operational_dispatch_and_independence(self):
        manifest_path = self.inputs / "manifest.json"

        def prepare():
            manifest = c3_fixtures.corpus(self.inputs)
            for name in BRANCHES:
                manifest[name]["tau_config"] = 1e-12
            c3_fixtures.write_json(manifest_path, manifest)

        prepare()
        request = dict(manifest=manifest_path)
        result, out = self.execute("c3", request, "nominal")
        same, _ = self.execute("c3", request, "repeat")
        self.pair(result)
        self.same_samples(result, same)
        original = c3_fixtures.wav

        def perturb(root, name, index, n=c3_fixtures.N):
            record = original(root, name, index, n)
            if name == "sdv0":
                path = root / record["file_path"]
                signal, sr = sf.read(path)
                signal[:, 0] *= .5
                sf.write(path, signal, sr, subtype=record["subtype"])
                record["sha256"] = digest_file(path)
            return record

        with patch.object(c3_fixtures, "wav", side_effect=perturb):
            prepare()
        altered, altered_out = self.execute("c3", request, "perturbed")
        self.pair(altered)
        sdv = self.read(result, out, "branch_sdv")
        change = self.read(altered, altered_out, "branch_sdv")
        self.assertFalse(np.array_equal(sdv[:, 0], change[:, 0]))
        np.testing.assert_array_equal(sdv[:, 1], change[:, 1])
        np.testing.assert_array_equal(self.read(result, out, "branch_sdi"),
                                      self.read(altered, altered_out, "branch_sdi"))

    def test_c4_operational_dispatch_and_independence(self):
        _, manifest = fixture_c4(self.inputs)
        manifest_path = self.inputs / "manifest.json"
        request = dict(config=self.inputs / "config.json", manifest=manifest_path)
        result, out = self.execute("c4", request, "nominal")
        same, _ = self.execute("c4", request, "repeat")
        self.pair(result)
        self.same_samples(result, same)
        row = manifest["branch_sdv"][0]
        path = self.inputs / row["path"]
        signal, sr = sf.read(path)
        signal[:, 0] *= .5
        sf.write(path, signal, sr, subtype="DOUBLE")
        row["sha256"] = digest_file(path)
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        changed, changed_out = self.execute("c4", request, "perturbed")
        self.pair(changed)
        sdv = self.read(result, out, "branch_sdv")
        altered = self.read(changed, changed_out, "branch_sdv")
        self.assertFalse(np.array_equal(sdv[:, 0], altered[:, 0]))
        np.testing.assert_array_equal(sdv[:, 1], altered[:, 1])
        np.testing.assert_array_equal(self.read(result, out, "branch_sdi"),
                                      self.read(changed, changed_out, "branch_sdi"))

    def test_c5_intermediate_only(self):
        _, request = self._mix()
        request["branches"] = {
            name: {c: dict(log_ratios=[v, v + 1.], weights=[1., 1.])
                   for c, v in zip(("L", "R"), pair)}
            for name, pair in zip(BRANCHES, ((0., 2.), (4., 6.)))
        }
        saved = deepcopy(request)
        result, out = self.execute("c5", request, "nominal")
        repeat, repeated_dir = self.execute("c5", request, "repeat")
        self.assertEqual(result, repeat)
        self.assertEqual((out / "report.json").read_bytes(), (repeated_dir / "report.json").read_bytes())
        self.assertEqual(request, saved)
        self.assertEqual(result["status"], "BLOCKED")
        for name, values in zip(BRANCHES, ((.5, 2.5), (4.5, 6.5))):
            state = result["branches"][name]
            self.assertEqual(state["intermediate_status"], "PASS_LIMITED")
            self.assertEqual(tuple(state["intermediate"][c]["log_aggregate"] for c in ("L", "R")),
                             values)
        request["branches"]["branch_sdv"]["L"]["weights"] = [0., 0.]
        altered, _ = self.execute("c5", request, "local-error")
        self.assertEqual(altered["branches"]["branch_sdv"]["intermediate"]["L"]["code"],
                         "ZERO_WEIGHT_MASS")
        self.assertEqual(altered["branches"]["branch_sdv"]["intermediate"]["R"],
                         result["branches"]["branch_sdv"]["intermediate"]["R"])
        self.assertEqual(altered["branches"]["branch_sdi"], result["branches"]["branch_sdi"])
        self.assertFalse(list(out.glob("*.wav")))

    def test_c6_mask_bridge_grid_and_partial_output(self):
        request, _ = self._verify_mask_bridge("c6")
        request["branches"]["branch_sdi"]["context"]["grid_id"] = "incorrect"
        result, out = self.execute("c6", request, "wrong-grid")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["branches"]["branch_sdi"]["reason"], "mask_grid_mismatch")
        self.assertEqual(result["branches"]["branch_sdv"]["status"], "PASS_LIMITED")
        self.assertFalse((out / "SDI.wav").exists())

    def test_c2_and_c6_keep_native_irls_diagnostics(self):
        for method in ("c2", "c6"):
            with self.subTest(method=method):
                mix, request = self._masks(method)
                branch = request["branches"]["branch_sdv"]
                if method == "c2":
                    branch.update(method="huber_irls", params=dict(
                        delta=2.0, sigma_min=.5, max_iters=4, tol=1e-12, den_eps=1e-12))
                else:
                    branch["h3"]["guide_ids"] = tuple(branch["h3"]["guide_ids"])
                    branch["h3"].update(stage_aggregator="huber_within_des", huber=dict(
                        huber_delta=2.0, min_scale_floor=.5, max_iters=4,
                        conv_tol=1e-12, den_eps=1e-12))
                result, out = self.execute(method, request, f"{method}-huber")
                self.pair(result)
                diag = result["branches"]["branch_sdv"]["consensus"]
                if method == "c2":
                    self.assertEqual(diag["irls_convergence_status"], "FULL_CONVERGENCE")
                else:
                    counts = diag["channels"]["L"]["counts"]
                    self.assertGreater(counts["huber_within_des"], 0)
                    self.assertEqual(counts["irls_objective_tie"], counts["huber_within_des"])
                    self.assertEqual(diag["synthesis_status"], "NOT_EXECUTED")
                np.testing.assert_array_equal(self.read(result, out, "branch_sdv"),
                                              mix * (.75, .875))

    def test_unknown_selection_non_synthetic_and_existing_output(self):
        dest = self.root / "destination"
        with self.assertRaisesRegex(ValueError, "unknown_consensus"):
            run_synthetic("c7", {"synthetic_fixture": True}, dest)
        with self.assertRaisesRegex(ValueError, "synthetic_fixture_required"):
            run_synthetic("c1", {"synthetic_fixture": False}, dest)
        self.assertFalse(dest.exists())
        dest.mkdir()
        preserved = dest / "existing.txt"
        preserved.write_text("keep", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            run_synthetic("c1", {"synthetic_fixture": True}, dest)
        self.assertEqual(preserved.read_text(encoding="utf-8"), "keep")


if __name__ == "__main__":
    unittest.main()
