"""Ejercita el coordinador con resultados reales del adaptador y fixtures sintéticos."""
from copy import deepcopy
import json
import unittest

import numpy as np

from adaptador_mascaras import adaptar_mascaras
from coordinador_mix import coordinar_mix
from test_adaptador_mascaras import fixture


def resultado(branch, *, blocked=False, **attributes):
    mode = "projected_real" if branch == "branch_sdv" else "magnitude_ratio"
    values = (.1, .5, .9) if branch == "branch_sdv" else (.2, .6, .8, .9)
    context, guides = fixture(branch, mode, values)
    # Diferencias de configuración del adaptador válidas dentro de cada rama.
    if branch == "branch_sdi":
        context.update(grid_id="fixture-grid-sdi", branch_config_sha256="c"*64)
        for guide in guides:
            guide.update(grid_id=context["grid_id"],
                         branch_config_sha256=context["branch_config_sha256"])
    mask, report = adaptar_mascaras(context, guides[:2] if blocked else guides)
    report["context"].update(attributes)
    return mask, report


class CoordinadorTest(unittest.TestCase):
    def setUp(self):
        self.sdv = resultado("branch_sdv", sample_rate=48000, sample_count=12345)
        self.sdi = resultado("branch_sdi", sample_rate=48000, sample_count=12345)

    def test_mismo_mix(self):
        report = coordinar_mix(self.sdv, self.sdi)
        self.assertEqual(report["status"], "PASS_LIMITED")
        self.assertEqual(report["mix_identity"]["status"], "VALIDATED")
        self.assertEqual(report["mix_identity"]["compared_fields"],
                         ["mix_sha256", "channels", "sample_rate", "sample_count"])

    def assert_mismatch(self, field, value):
        self.sdi[1]["context"][field] = value
        report = coordinar_mix(self.sdv, self.sdi)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertEqual(report["mix_identity"]["status"], "REJECTED")
        self.assertEqual(report["mix_identity"]["issues"], [
            {"field": field, "reason": "mix_identity_mismatch",
             "branch_sdv": self.sdv[1]["context"][field], "branch_sdi": value}])
        self.assertEqual(report["branches"]["branch_sdi"]["status"], "PASS_LIMITED")

    def test_hash_distinto(self):
        self.assert_mismatch("mix_sha256", "b"*64)

    def test_frecuencia_distinta(self):
        self.assert_mismatch("sample_rate", 44100)

    def test_numero_de_muestras_distinto(self):
        self.assert_mismatch("sample_count", 12346)

    def test_ramas_intercambiadas(self):
        report = coordinar_mix(self.sdi, self.sdv)
        self.assertEqual(report["mix_identity"]["status"], "REJECTED")
        self.assertEqual(report["mix_identity"]["issues"],
                         [{"branch": b, "reason": "branch_mismatch"}
                          for b in ("branch_sdv", "branch_sdi")])

    def test_rama_ausente(self):
        for a, b, branch in ((None, self.sdi, "branch_sdv"), (self.sdv, None, "branch_sdi")):
            with self.subTest(branch=branch):
                report = coordinar_mix(a, b)
                self.assertEqual(report["mix_identity"]["status"], "NOT_VALIDATED")
                self.assertEqual(report["status"], "BLOCKED")
                self.assertEqual(report["mix_identity"]["issues"],
                                 [{"branch": branch, "reason": "missing_branch"}])

    def assert_blocked_branch(self, branch):
        sdv, sdi = self.sdv, self.sdi
        if branch == "branch_sdv":
            sdv = resultado(branch, blocked=True)
        else:
            sdi = resultado(branch, blocked=True)
        report = coordinar_mix(sdv, sdi)
        self.assertEqual(report["mix_identity"]["status"], "VALIDATED")
        self.assertEqual(report["status"], "BLOCKED")
        for name, state in report["branches"].items():
            self.assertEqual(state["status"], "BLOCKED" if name == branch else "PASS_LIMITED")
            self.assertEqual(state["mask_available"], name != branch)
        self.assertEqual(report["branches"][branch]["reason"], "insufficient_k")

    def test_sdv_bloqueada(self):
        self.assert_blocked_branch("branch_sdv")

    def test_sdi_bloqueada(self):
        self.assert_blocked_branch("branch_sdi")

    def test_configuraciones_distintas(self):
        a, b = self.sdv[1], self.sdi[1]
        self.assertNotEqual(a["k_admitted"], b["k_admitted"])
        for field in ("grid_id", "branch_config_sha256", "mask_extraction_mode", "target_scope"):
            self.assertNotEqual(a["context"][field], b["context"][field])
        self.assertEqual(coordinar_mix(self.sdv, self.sdi)["status"], "PASS_LIMITED")

    def test_independencia_y_entradas_inalteradas(self):
        before = [(m.copy(), deepcopy(r)) for m, r in (self.sdv, self.sdi)]
        report = coordinar_mix(self.sdv, self.sdi)
        self.assertNotIn("mask", report["branches"]["branch_sdv"])
        self.assertFalse(np.array_equal(self.sdv[0], self.sdi[0]))
        report["branches"]["branch_sdv"]["mix"]["channels"].reverse()
        for (mask, info), (old_mask, old_info) in zip((self.sdv, self.sdi), before):
            np.testing.assert_array_equal(mask, old_mask)
            self.assertEqual(info, old_info)

    def test_reproducibilidad_y_campos_no_declarados(self):
        del self.sdi[1]["context"]["sample_rate"]
        del self.sdv[1]["context"]["sample_count"]
        first = coordinar_mix(self.sdv, self.sdi)
        self.assertEqual(first["mix_identity"]["compared_fields"], ["mix_sha256", "channels"])
        self.assertEqual(first["mix_identity"]["status"], "VALIDATED")
        self.assertEqual(json.dumps(first), json.dumps(coordinar_mix(self.sdv, self.sdi)))

    def test_canales_o_metadatos_invalidos(self):
        for field, bad in (("channels", ["R", "L"]), ("sample_rate", True),
                           ("sample_count", 0), ("mix_sha256", "invalido")):
            with self.subTest(field=field):
                sdv = resultado("branch_sdv", **{field: bad})
                report = coordinar_mix(sdv, self.sdi)
                self.assertEqual(report["mix_identity"]["status"], "REJECTED")
                self.assertIn({"branch": "branch_sdv", "reason": f"invalid_{field}"},
                              report["mix_identity"]["issues"])

    def test_mascara_ausente_en_resultado_valido(self):
        report = coordinar_mix((None, self.sdv[1]), self.sdi)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertEqual(report["branches"]["branch_sdv"]["status"], "PASS_LIMITED")
        self.assertEqual(report["mix_identity"]["issues"],
                         [{"branch": "branch_sdv", "reason": "mask_status_mismatch"}])
