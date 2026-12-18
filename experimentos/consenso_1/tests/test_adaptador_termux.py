"""Validación íntegramente sintética del adaptador con el CLI real."""

import errno
import fcntl
import hashlib
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

import adaptador_termux as adapter
import test_integracion_avg_wave as avg
import test_integracion_projected_real as projected
from test_flujo_sintetico import historico


class AdaptadorTermuxTests(unittest.TestCase):
    setUp = avg.IntegracionAvgWave.setUp

    def fixture(self, variant="avg_wave", fault=None):
        cls = avg.IntegracionAvgWave if variant == "avg_wave" else projected.C1ProjectedReal
        fixture = cls.fixture(self, "expediente")
        fixture.cfg["variant"] = variant
        if fault == "guide":
            fixture.rows["sdv"][0]["sha256"] = "0" * 64
        elif fault == "mix":
            fixture.cfg["mix_original"]["sha256"] = "0" * 64
        # Materializar con el fixture existente sin ejecutar un segundo motor.
        def serialize_only(config, output, **kwargs):
            self.assertEqual(config, fixture.case / "config.json")
            output.mkdir()
            report = {"branches": {}, "validation": {"C7": "NOT_EXECUTED", "real_audio": "NOT_EXECUTED"}}
            historico.dump(output / "report.json", report)
            return report

        with patch.object(historico.c1, "render", side_effect=serialize_only):
            fixture.run({})
        self.private = self.root / "home"
        self.private.mkdir()
        self.store = self.private / ".c1-core4"
        return fixture

    def run_adapter(self, fixture, name="resultado"):
        return adapter.adapt(fixture.case / "config.json", fixture.registry, name, self.private)

    def clean(self):
        self.assertFalse(list(self.store.glob(".staging-*")))

    def verify_nominal(self, variant):
        fixture = self.fixture(variant)
        originals = [adapter.inventory(root) for root in (fixture.case, fixture.trust)]
        run = subprocess.run

        def observe(cmd, **kwargs):
            copy, output, registry = map(Path, (cmd[4], cmd[5], cmd[7]))
            self.assertEqual(Path(cmd[3]), adapter.NATIVE)
            self.assertEqual((copy.parent.name, registry.parent.name), ("caso", "revision"))
            self.assertEqual(copy.parent.parent, output.parent)
            self.assertEqual(registry.parent.parent, output.parent)
            self.assertNotEqual(copy.parent, fixture.case)
            with (self.store / ".lock").open("rb") as guard:
                with self.assertRaises(BlockingIOError):
                    fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return run(cmd, **kwargs)

        with patch.object(adapter.subprocess, "run", side_effect=observe):
            self.assertEqual(self.run_adapter(fixture), 0)
        self.assertEqual(originals, [adapter.inventory(root) for root in (fixture.case, fixture.trust)])
        output = self.store / "resultado"
        report = json.loads((output / "report.json").read_text())
        integrity = json.loads((output / "integridad_adapter.json").read_text())
        self.assertFalse(integrity["aislamiento_mismo_uid"])
        self.assertEqual(report["status"], "PASS_LIMITED")
        self.assertEqual(report["validation"]["C7"], "NOT_EXECUTED")
        self.assertEqual(report["mix_original"]["sha256"], fixture.cfg["mix_original"]["sha256"])
        self.assertEqual(set(integrity["output_sha256"]), {"report.json", "SDV.wav", "SDI.wav"})
        for branch, state in report["branches"].items():
            self.assertEqual(state["status"], "PASS_LIMITED")
            self.assertEqual(state["exported_variant"], variant)
            self.assertEqual([entry["audio"]["sha256"] for entry in state["inputs"]],
                             [row["sha256"] for row in fixture.rows[branch]])
        for name, expected in integrity["output_sha256"].items():
            self.assertEqual(hashlib.sha256((output / name).read_bytes()).hexdigest(), expected)
        self.clean()

    def test_avg_wave_real_cli(self):
        self.verify_nominal("avg_wave")

    def test_projected_real_cli(self):
        self.verify_nominal("projected_real")

    def test_mix_hash_incorrecto_sin_wav(self):
        fixture = self.fixture(fault="mix")
        self.assertEqual(self.run_adapter(fixture), 2)
        output = self.store / "resultado"
        self.assertFalse(list(output.glob("*.wav")))
        report = json.loads((output / "report.json").read_text())
        self.assertEqual(report["status"], "BLOCKED")
        self.assertIn("SHA-256 no coincide", report["branches"]["sdv"]["reason"])
        self.clean()

    def test_hash_guia_incorrecto_con_resultado_parcial(self):
        fixture = self.fixture(fault="guide")
        self.assertEqual(self.run_adapter(fixture), 2)
        output = self.store / "resultado"
        report = json.loads((output / "report.json").read_text())
        self.assertEqual(report["status"], "BLOCKED")
        self.assertIn("SHA-256 no coincide", report["branches"]["sdv"]["reason"])
        self.assertEqual(report["branches"]["sdi"]["status"], "PASS_LIMITED")
        self.assertTrue((output / "SDI.wav").is_file())
        self.assertFalse((output / "SDV.wav").exists())
        self.clean()

    def alter_after_cli(self, file_name, alter):
        fixture = self.fixture()
        run = subprocess.run

        def changed(cmd, **kwargs):
            result = run(cmd, **kwargs)
            self.assertEqual(result.returncode, 0)
            alter(Path(cmd[5]).parent / file_name)
            return result

        with patch.object(adapter.subprocess, "run", side_effect=changed):
            with self.assertRaises(adapter.Rejected):
                self.run_adapter(fixture)
        self.assertFalse((self.store / "resultado").exists())
        self.clean()

    def test_cambio_de_contenido_en_copia(self):
        self.alter_after_cli("caso/config.json", lambda path: path.write_bytes(b"{}"))

    def test_sustitucion_con_bytes_identicos_en_revision(self):
        def replace(path):
            new = path.with_suffix(".new")
            new.write_bytes(path.read_bytes())
            new.replace(path)

        self.alter_after_cli("revision/registry.json", replace)

    def test_wav_alterado_no_se_publica(self):
        self.alter_after_cli("salida/SDI.wav", lambda path: path.write_bytes(b"invalid"))

    def test_informe_con_exito_incoherente_no_se_publica(self):
        def change_status(path):
            report = json.loads(path.read_text())
            report["status"] = "BLOCKED"
            historico.dump(path, report)

        self.alter_after_cli("salida/report.json", change_status)

    def test_destino_vacio_existente(self):
        fixture = self.fixture()
        self.store.mkdir(mode=0o700)
        destination = self.store / "resultado"
        destination.mkdir()
        with patch.object(adapter.subprocess, "run", wraps=subprocess.run) as native:
            with self.assertRaisesRegex(adapter.Rejected, "destino ya existe"):
                self.run_adapter(fixture)
            native.assert_not_called()
        self.assertEqual(list(destination.iterdir()), [])
        self.clean()

    def test_colision_entre_preflight_y_publicacion(self):
        fixture = self.fixture()
        publish = adapter.publish

        def occupy(*args):
            destination = self.store / "resultado"
            destination.mkdir()
            (destination / "sentinel").write_bytes(b"del competidor")
            return publish(*args)

        with patch.object(adapter, "publish", side_effect=occupy):
            with self.assertRaises(FileExistsError) as rejected:
                self.run_adapter(fixture)
        self.assertEqual(rejected.exception.errno, errno.EEXIST)
        self.assertEqual((self.store / "resultado" / "sentinel").read_bytes(), b"del competidor")
        self.clean()
