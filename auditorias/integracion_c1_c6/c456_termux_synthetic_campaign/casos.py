"""Campaign assertions using only the pinned repository's artificial fixtures."""
import hashlib
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import soundfile as sf

from experimentos.consenso_5 import sintesis
from experimentos.integracion_c1_c6.tests.test_cierre_c456 import Cierre, hashes, revisados, run_synthetic


class Campaign(Cierre):
    def test_c6_default_policy_does_not_dispatch(self):
        _, args, _ = self.reviewed("c6", "policy")
        target = self.root / "disabled"
        with patch.object(revisados, "_execute", side_effect=AssertionError("unexpected DSP")):
            for variant in (None, "none_single_family"):
                with self.subTest(variant=variant), self.assertRaisesRegex(
                    ValueError, "explicit_experimental_h3"
                ):
                    revisados.run_reviewed("c6", destination=target, **(args | {"variant": variant}))
        self.assertFalse(target.exists())

    def test_c5_repeat_and_verify_exports(self):
        request = self.c5()
        source = Path(request["case_root"]) / request["mix"]["file_path"]
        mix, rate = sf.read(source, dtype="int16", always_2d=True)
        before = hashes(Path(request["case_root"])), hashes(Path(request["trusted_review"]).parent)
        roots = [self.root / name for name in ("nominal", "repeat", "identity")]
        reports = [run_synthetic("c5", request, target) for target in roots[:2]]
        self.assertEqual(reports[0], reports[1])
        self.assertEqual(hashes(roots[0]), hashes(roots[1]))
        self.assertGreater(reports[0]["counts"]["normal"], 0)
        fallback = request | {"branches": {k: v | {"mix_energy_floor": 1e6}
                                           for k, v in request["branches"].items()}}
        reports.append(run_synthetic("c5", fallback, roots[2]))
        self.assertEqual(reports[2]["counts"]["fallback"], reports[2]["counts"]["visited"])
        self.measurements = {}
        for target, report in zip(roots, reports, strict=True):
            self.assertEqual(report["status"], "PASS_LIMITED")
            self.verify(target, report)
            self.assertEqual(set(p.name for p in target.iterdir()), {"SDV.wav", "SDI.wav", "report.json"})
            for branch, name in (("branch_sdv", "SDV.wav"), ("branch_sdi", "SDI.wav")):
                path = target / name
                header = sf.info(path)
                self.assertEqual((header.format, header.subtype, header.frames, header.channels,
                                  header.samplerate), ("WAV", "PCM_16", len(mix), 2, rate))
                audio, _ = sf.read(path, dtype="int16", always_2d=True)
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                self.assertEqual(report["outputs"][branch], {"file": name, "sha256": digest})
                self.assertFalse(np.array_equal(audio[:, 0], audio[:, 1]))
                if target == roots[2]:
                    # Zero retirement: exact Mix identity, including channel order and alignment.
                    np.testing.assert_array_equal(audio, mix)
                else:
                    self.assertFalse(np.array_equal(audio, mix))
                self.measurements[f"{target.name}/{name}"] = {
                    "sha256": digest, "rate": rate, "frames": len(audio), "channels": 2,
                }
        self.assertEqual((hashes(Path(request["case_root"])), hashes(Path(request["trusted_review"]).parent)),
                         before)
        self.assertFalse(list(self.root.glob(".c456-*")))

    def test_c5_second_writer_abort(self):
        request = self.c5()
        previous = self.root / "previous"
        previous.mkdir()
        (previous / "report.json").write_text('{"prior":true}')
        before = hashes(previous)
        encode = sintesis.c1.encode
        calls = []

        def fail_second(path, *args):
            calls.append(path.name)
            if len(calls) == 2:
                self.assertTrue((path.parent / calls[0]).is_file())
                path.write_bytes(b"artificial incomplete output")
                raise OSError("injected second WAV write error")
            return encode(path, *args)

        target = self.root / "aborted"
        with patch.object(sintesis.c1, "encode", side_effect=fail_second):
            report = run_synthetic("c5", request, target)
        self.assertEqual(set(calls), {"SDV.wav", "SDI.wav"})
        self.assertEqual((report["status"], report["code"]), ("BLOCKED", "output_verification_failed"))
        self.assertNotIn("outputs", report)
        self.assertFalse(target.exists())
        self.assertEqual(json.loads(target.with_suffix(".failure.json").read_text()), report)
        self.assertEqual(hashes(previous), before)
        self.assertFalse(list(self.root.glob(".c456-*")))
