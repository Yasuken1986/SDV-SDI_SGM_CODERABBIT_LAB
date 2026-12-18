"""New bridge-only tests. All input WAVs are generated in temporary directories."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

from experimentos.consenso_4 import consenso as c4
from experimentos.consenso_4.tests.fixtures import CONFIG
from experimentos.consenso_5 import sintesis
from experimentos.consenso_5.tests import test_sintesis as c5_fixture
from experimentos.integracion_c1_c6 import revisados
from experimentos.integracion_c1_c6.consensos import BRANCHES, run_synthetic
from experimentos.integracion_c1_c6.preparacion import admit_c4_manifest
from experimentos.integracion_c1_c6.tests.test_preparacion import _seal, _spec
from test_flujo_sintetico import historico
import test_integracion_avg_wave as avg_fixtures


def hashes(root):
    return {p.relative_to(root): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob("*") if p.is_file()}


class Cierre(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def reviewed(self, method, tag, *, invalid=False, perturb=False):
        f = historico.Fixture(self.root / tag, core=True)
        if perturb:
            stem = f.stems["sdv"][0].copy()
            stem[:, 0] //= -2
            avg_fixtures.IntegracionAvgWave.replace_audio(self, f, "sdv", 0, stem)
        rows = _seal(f)
        if invalid:
            rows["branch_sdv"][0]["sha256"] = "0" * 64
        manifest = f.case / "reviewed.json"
        config_path = f.case / "c456.json"
        config = {n: _spec("c6", n) if method == "c6" else deepcopy(CONFIG) for n in BRANCHES}
        if method == "c4":
            for name in BRANCHES:
                config[name]["qp"]["max_active_sets"] = 15
        historico.dump(manifest, dict(admission_mode="reviewed_real",
                                    mix=f.cfg["mix_original"], branches=rows))
        historico.dump(config_path, config)
        kwargs = dict(manifest=manifest, configuration=config_path, trusted_review=f.registry)
        if method == "c6":
            kwargs["variant"] = "h3"
        return f, kwargs, config

    def verify(self, dest, report):
        self.assertEqual(json.loads((dest / "report.json").read_text()), report)
        self.assertEqual(report["C7"], "NOT_EXECUTED")
        for name in ("SDV.wav", "SDI.wav"):
            data, rate = sf.read(dest / name, always_2d=True)
            self.assertEqual(data.shape, (report["mix"]["frames"], 2))
            self.assertEqual(rate, report["mix"]["sample_rate"])
            self.assertTrue(np.isfinite(data).all())

    def test_c4_admission_distinct_then_real_interface_on_artificial_data(self):
        f, kwargs, config = self.reviewed("c4", "c4")
        before = hashes(f.case), hashes(f.trust)
        with patch.object(c4, "process_channel", side_effect=AssertionError("DSP")):
            admission = admit_c4_manifest(kwargs["manifest"], config, trusted_review_path=f.registry)
        self.assertEqual(admission["processing"], "NOT_EXECUTED")
        dest = self.root / "c4-out"
        report = revisados.run_reviewed("c4", destination=dest, **kwargs)
        self.assertEqual(report["status"], "PASS_LIMITED", report)
        self.verify(dest, report)
        for name in BRANCHES:
            branch = report["branches"][name]
            self.assertIn(branch["native"]["status"], {"SUCCESS", "FALLBACK_PRIOR"})
            self.assertEqual(set(branch["native"]["channels"]), {"L", "R"})
            self.assertEqual(hashes(dest)[Path(branch["export"]["path"])], branch["export"]["sha256"])
        self.assertEqual((hashes(f.case), hashes(f.trust)), before)
        f2, changed, _ = self.reviewed("c4", "c4-changed", perturb=True)
        other = self.root / "c4-other"
        self.assertEqual(revisados.run_reviewed("c4", destination=other, **changed)["status"],
                         "PASS_LIMITED")
        self.assertIsolated(dest, other)

    def assertIsolated(self, first, second):
        self.assertEqual((first / "SDI.wav").read_bytes(), (second / "SDI.wav").read_bytes())
        a, _ = sf.read(first / "SDV.wav")
        b, _ = sf.read(second / "SDV.wav")
        self.assertFalse(np.array_equal(a[:, 0], b[:, 0]))
        np.testing.assert_array_equal(a[:, 1], b[:, 1])

    def test_c6_explicit_h3_reuses_scores_and_exports_without_cross_talk(self):
        f, kwargs, _ = self.reviewed("c6", "c6")
        dest = self.root / "c6-out"
        with self.assertRaisesRegex(ValueError, "explicit_experimental_h3"):
            revisados.run_reviewed("c6", destination=dest, **(kwargs | {"variant": None}))
        self.assertFalse(dest.exists())
        with patch.object(revisados, "_c6", wraps=revisados._c6) as aggregate:
            report = revisados.run_reviewed("c6", destination=dest, **kwargs)
        self.assertEqual(report["status"], "PASS_LIMITED", report)
        self.verify(dest, report)
        self.assertEqual(aggregate.call_count, 2)
        for call in aggregate.call_args_list:
            spec = call.args[0]
            self.assertGreaterEqual(spec["total_scores"].shape[0], 3)
            self.assertTrue(np.any(spec["total_scores"][..., 1:, :] != spec["total_scores"][..., :-1, :]))
        for b in report["branches"].values():
            self.assertEqual(b["consensus"]["synthesis_status"], "NOT_EXECUTED")
        rep = self.root / "repeat"
        self.assertEqual(revisados.run_reviewed("c6", destination=rep, **kwargs), report)
        self.assertEqual(hashes(rep), hashes(dest))
        _, changed, _ = self.reviewed("c6", "c6-changed", perturb=True)
        other = self.root / "c6-other"
        self.assertEqual(revisados.run_reviewed("c6", destination=other, **changed)["status"], "PASS_LIMITED")
        self.assertIsolated(dest, other)

    def test_rejected_guide_only_leaves_other_valid_branch(self):
        for method in ("c4", "c6"):
            with self.subTest(method=method):
                _, kwargs, _ = self.reviewed(method, method, invalid=True)
                dest = self.root / f"{method}-partial"
                report = revisados.run_reviewed(method, destination=dest, **kwargs)
                self.assertEqual(report["status"], "BLOCKED", report)
                self.assertEqual(report["branches"]["branch_sdv"]["status"], "BLOCKED")
                self.assertEqual(report["branches"]["branch_sdi"]["status"], "PASS_LIMITED")
                self.assertEqual({p.name for p in dest.iterdir()}, {"SDI.wav", "report.json"})

    def test_reviewed_collision_never_replaces_existing_or_leaks_staging(self):
        _, kwargs, _ = self.reviewed("c4", "c4")
        dest = self.root / "occupied"
        original = revisados.publish

        def collide(src_fd, src, dest_fd, name):
            dest.mkdir()
            (dest / "previous").write_bytes(b"untouched")
            return original(src_fd, src, dest_fd, name)

        with patch.object(revisados, "publish", side_effect=collide):
            with self.assertRaises(FileExistsError):
                revisados.run_reviewed("c4", destination=dest, **kwargs)
        with self.assertRaises(FileExistsError):
            revisados.run_reviewed("c4", destination=dest, **kwargs)
        self.assertEqual(list(dest.iterdir()), [dest / "previous"])
        self.assertEqual((dest / "previous").read_bytes(), b"untouched")
        self.assertFalse(list(self.root.glob(".c456-*")))

    def test_reviewed_export_failure_preserves_other_branch(self):
        _, kwargs, _ = self.reviewed("c6", "c6-write")
        dest = self.root / "c6-partial"
        render = revisados._render_mask

        def fail_after_write(root, name, *args):
            record = render(root, name, *args)
            if name == "branch_sdi":
                raise OSError("induced failure after temporary WAV")
            return record

        with patch.object(revisados, "_render_mask", side_effect=fail_after_write):
            report = revisados.run_reviewed("c6", destination=dest, **kwargs)
        self.assertEqual(report["status"], "FAIL", report)
        self.assertEqual(report["branches"]["branch_sdi"]["stage"], "export")
        self.assertEqual({p.name for p in dest.iterdir()}, {"SDV.wav", "report.json"})
        self.assertFalse(list(self.root.glob(".c456-*")))

    def test_publication_refuses_linked_and_overlapping_destination(self):
        f, kwargs, _ = self.reviewed("c4", "c4")
        link = self.root / "aliased"
        link.symlink_to(f.case, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "overlap_inputs_or_follow_links"):
            revisados.run_reviewed("c4", destination=link / "written", **kwargs)
        req = self.c5()
        with self.assertRaisesRegex(ValueError, "overlap_inputs_or_follow_links"):
            run_synthetic("c5", req, Path(req["case_root"]) / "written")
        self.assertFalse((f.case / "written").exists())

    def c5(self):
        fixture = c5_fixture.Campaign()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        return dict(c5_mode="certified_synthesis", synthetic_fixture=True, case_root=fixture.f.case,
                    mix=fixture.f.cfg["mix_original"], wav_estimates=fixture.rows, branches=fixture.specs,
                    trusted_review=fixture.f.registry, output_subtype="PCM_16")

    def test_c5_certified_dispatch_and_native_atomic_collision(self):
        req = self.c5()
        dest = self.root / "c5-out"
        report = run_synthetic("c5", req, dest)
        self.assertEqual(report["status"], "PASS_LIMITED", report)
        self.verify(dest, report)
        previous = hashes(dest)
        failure = run_synthetic("c5", req, dest)
        self.assertEqual(failure["code"], "atomic_publish_failed", failure)
        self.assertNotIn("outputs", failure)
        self.assertEqual(hashes(dest), previous)
        self.assertEqual({p.name for p in self.root.iterdir()}, {"c5-out", "c5-out.failure.json"})

    def test_c5_selector_refuses_inactive_unproved_guide_before_cells(self):
        req = self.c5()
        del req["wav_estimates"]["branch_sdv"][0]["synthetic_provenance"]
        dest = self.root / "c5-abort"
        with patch.object(sintesis.Grid, "analyze", side_effect=AssertionError("STFT")):
            rejection = run_synthetic("c5", req, dest)
        self.assertEqual(rejection["code"], "synthetic_scope_rejected", rejection)
        self.assertEqual(rejection["counts"]["visited"], 0)
        self.assertFalse(dest.exists())
        self.assertEqual(list(self.root.iterdir()), [dest.with_name("c5-abort.failure.json")])
