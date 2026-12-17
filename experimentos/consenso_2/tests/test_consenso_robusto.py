"""Fixtures deterministas para C2 v0.1, sin audio ni archivos de entrada."""
from copy import deepcopy
import unittest
from unittest.mock import patch

import numpy as np

from adaptador_mascaras import mask_sha256
from consenso_robusto import consensuar_rama, coordinar_ramas
from test_adaptador_mascaras import fixture

H = dict(delta=.5, sigma_min=1., max_iters=8, tol=1e-10, den_eps=1e-12)
T = dict(c_T=1., sigma_min=1., max_iters=8, tol=1e-10, den_eps=1e-12)
TRIM = dict(p_low=1, p_high=1)


class ConsensoRobustoTest(unittest.TestCase):
    def invoke(self, context, guides, method="median", params=None, **kwargs):
        options = dict(fusion_domain="mask_stft", robust_method=method, params=params or {})
        options.update(kwargs)
        original = [g["mask"].copy() for g in guides]
        one, report = consensuar_rama(context, guides, **options)
        two, again = consensuar_rama(context, guides, **options)
        np.testing.assert_array_equal(one, two)
        self.assertEqual(report, again)
        for guide, expected in zip(guides, original, strict=True):
            np.testing.assert_array_equal(guide["mask"], expected)
        return one, report

    def run_values(self, values, method="median", params=None):
        return self.invoke(*fixture(values=values), method, params)

    def test_identidad_para_los_cinco_estimadores(self):
        for method, params in (("median", {}), ("trimmed_mean", TRIM),
                               ("winsorized_mean", TRIM), ("huber_irls", H),
                               ("tukey_biweight_irls", T)):
            actual, _ = self.run_values([.5]*5, method, params)
            np.testing.assert_array_equal(actual[:, 0, 0], [.5, .5])

    def test_cardinalidad_y_convencion_par_impar(self):
        for values, med in (((0., .25, 1.), .25), ((0., .25, .5, 1.), .375),
                            ((0., .25, .5, .75, 1.), .5)):
            actual, _ = self.run_values(values)
            self.assertEqual(actual[0, 0, 0], med)
        for method, params in (("median", {}), ("huber_irls", H), ("trimmed_mean", TRIM),
                               ("winsorized_mean", TRIM), ("tukey_biweight_irls", T)):
            actual, report = self.run_values([0., 1.], method, params)
            self.assertIsNone(actual)
            self.assertEqual(report["reason"], "insufficient_k")
        _, report = self.run_values([0., .25, 1.], "tukey_biweight_irls", T)
        self.assertEqual(report["reason"], "insufficient_k_for_tukey")
        for method in ("trimmed_mean", "winsorized_mean"):
            self.assertEqual(self.run_values([0., .25, 1.], method, TRIM)[1]["reason"],
                             "invalid_trim_counts")
            result, _ = self.run_values([0., .25, 1.], method, dict(p_low=0, p_high=1))
            self.assertIsNotNone(result)

    def test_recorte_y_winsorizacion_frente_a_c1(self):
        values = [0., .125, .375, .625, 1.]
        self.assertEqual(np.mean(values), .425)  # Aritmética C1, sin importar C1.
        cases = [("trimmed_mean", TRIM, .375),
                 ("trimmed_mean", dict(p_low=0, p_high=1), .28125),
                 ("winsorized_mean", TRIM, .375),
                 ("winsorized_mean", dict(p_low=0, p_high=1), .35)]
        for method, params, expected in cases:
            result, _ = self.run_values(values, method, params)
            self.assertEqual(result[0, 0, 0], expected)

    def test_miembro_discrepante_y_mayoria_degradada(self):
        a, _ = self.run_values([.25]*4 + [1.])
        b, _ = self.run_values([.25]*2 + [1.]*3)
        self.assertEqual(a[0, 0, 0], .25)
        self.assertGreater(np.mean([.25]*4 + [1.]), a[0, 0, 0])
        self.assertEqual(b[0, 0, 0], 1.)

    def test_huber_mad_cero_residuos_y_convergencia(self):
        values = [0., 0., 1.]
        a, report = self.run_values(values, "huber_irls", dict(H, max_iters=30))
        self.assertAlmostEqual(a[0, 0, 0], .25, delta=1e-9)
        self.assertEqual(report["irls_counts"], {"converged": 12})
        b, _ = self.run_values(values, "huber_irls", dict(H, delta=1.))
        self.assertAlmostEqual(b[0, 0, 0], 1/3, delta=1e-15)

    def test_huber_sin_convergencia_no_es_exito_iterativo(self):
        a, report = self.run_values([0., 0., 0., 1., 1.], "huber_irls", dict(H, max_iters=1))
        self.assertAlmostEqual(a[0, 0, 0], .25, delta=1e-15)
        self.assertTrue(report["irls_counts"]["non_converged_candidate"])
        self.assertTrue(all(not e["converged"] for e in report["irls_events"]))
        with patch("consenso_robusto._objective", return_value=1.):
            b, report = self.run_values([0., 0., 0., 1., 1.], "huber_irls", dict(H, max_iters=1))
        self.assertEqual(b[0, 0, 0], 0.)
        self.assertTrue(report["irls_counts"]["non_converged_initial"])

    def test_tukey_converge_y_peso_cero_individual(self):
        a, report = self.run_values([.25]*4 + [1.], "tukey_biweight_irls", dict(T, c_T=.5, max_iters=40))
        self.assertEqual(a[0, 0, 0], .25)
        self.assertEqual(report["irls_counts"], {"converged": 12})

    def test_tukey_objetivo_mejora_al_agotar_iteraciones(self):
        a, report = self.run_values([0., 0., 0., .25, .5], "tukey_biweight_irls", dict(T, max_iters=1))
        self.assertGreater(a[0, 0, 0], 0.)
        self.assertGreater(report["irls_non_converged"], 0)
        self.assertIn("non_converged_candidate", report["irls_counts"])

    def test_tukey_fallback_todos_los_pesos_cero(self):
        a, report = self.run_values([0., .125, .875, 1.], "tukey_biweight_irls", dict(T, c_T=.01))
        self.assertEqual(a[0, 0, 0], .5)
        self.assertEqual(report["irls_counts"], {"all_weights_zero": 12})
        self.assertEqual(report["irls_fallback_zero_weight"], 12)
        self.assertTrue(all(not e["converged"] for e in report["irls_events"]))

    def test_denominador_finito_en_el_limite(self):
        a, report = self.run_values([0., 0., 1.], "huber_irls", dict(H, den_eps=1., delta=1.))
        self.assertEqual(a[0, 0, 0], 0.)
        self.assertEqual(report["irls_counts"], {"denominator_insufficient": 12})
        self.assertTrue(report["irls_events"][0]["mad_zero"])

    def test_tukey_empate_bloqueado(self):
        with patch("consenso_robusto._objective", return_value=1.):
            a, report = self.run_values([0., 0., 0., .25, .5], "tukey_biweight_irls", dict(T, max_iters=1))
        self.assertIsNone(a)
        self.assertEqual((report["status"], report["reason"]), ("BLOCKED", "tukey_objective_tie"))

    def test_intermedio_invalido_real_y_ultimo_iterado_inyectado(self):
        a, report = self.run_values([0., 0., 1.], "huber_irls", dict(H, sigma_min=np.nextafter(0., 1.).item()))
        self.assertIsNone(a)
        self.assertEqual(report["reason"], "invalid_intermediate")
        for nonfinite in (np.nan, np.inf):
            with patch("consenso_robusto._update", return_value=nonfinite):
                b, report = self.run_values([0., 0., 1.], "huber_irls", dict(H, max_iters=1))
                self.assertEqual(b[0, 0, 0], 0.)
                self.assertEqual(report["irls_counts"], {"last_iterate_nonfinite": 12})
                c, invalid = self.run_values([0., 0., 1.], "huber_irls", H)
                self.assertIsNone(c)
                self.assertEqual(invalid["reason"], "invalid_intermediate")

    def test_entrada_y_parametros_invalidos(self):
        for invalid in (np.nan, np.inf, -.001, 1.001):
            context, guides = fixture()
            guide = guides[0]
            guide["mask"][0, 0, 0] = invalid
            guide["mask_sha256"] = mask_sha256(guide["mask"])
            result, report = self.invoke(context, guides)
            self.assertIsNone(result)
            expected = "mask_nonfinite" if not np.isfinite(invalid) else "mask_range"
            self.assertIn(expected, report["decisions"][0]["reasons"])
        context, guides = fixture()
        guides[1]["mask"] = np.zeros((2, 1, 3))
        self.assertIn("mask_shape", self.invoke(context, guides)[1]["decisions"][1]["reasons"])
        for params in ({}, dict(H, delta=0.), dict(H, sigma_min=np.inf), dict(H, tol=True),
                       dict(H, max_iters=1.5), dict(H, den_eps=-1.)):
            self.assertIsNone(self.run_values([0., 0., 1.], "huber_irls", params)[0])
        with self.assertRaisesRegex(ValueError, "projected_real"):
            self.invoke(*fixture(mode="magnitude_ratio"))

    def test_salida_invalida_no_se_publica(self):
        for value in (np.nan, np.inf, 1.125, -.125):
            with patch("consenso_robusto.mediana_mascaras", return_value=np.full((2, 2, 3), value)):
                actual, report = self.run_values([0., .25, 1.])
            self.assertIsNone(actual)
            self.assertEqual(report["reason"], "invalid_output")

    def test_permutacion_ambos_sentidos_lr_y_coordinador(self):
        values = [0., .125, .375, .625, 1.]
        for method, params in (("median", {}), ("trimmed_mean", TRIM),
                               ("winsorized_mean", TRIM), ("huber_irls", H),
                               ("tukey_biweight_irls", T)):
            context, guides = fixture(values=values)
            baseline, _ = self.invoke(context, guides, method, params)
            permuted, _ = self.invoke(context, list(reversed(guides)), method, params)
            np.testing.assert_array_equal(baseline, permuted)
            for ch in (0, 1):
                changed = deepcopy(guides)
                for guide in changed:
                    guide["mask"][ch] += (1 - guide["mask"][ch]) * .5
                    guide["mask_sha256"] = mask_sha256(guide["mask"])
                result, _ = self.invoke(context, changed, method, params)
                np.testing.assert_array_equal(result[1-ch], baseline[1-ch])
                self.assertFalse(np.array_equal(result[ch], baseline[ch]))
        sdv = self.invoke(*fixture(values=values))
        context, guides = fixture("branch_sdi", values=values)
        sdi = self.invoke(context, guides, "winsorized_mean", TRIM)
        self.assertEqual(coordinar_ramas(sdv, sdi)["status"], "PASS_LIMITED")
        context["mix_sha256"] = "d"*64
        for guide in guides:
            guide["mix_sha256"] = "d"*64
        sdi = self.invoke(context, guides)
        self.assertEqual(coordinar_ramas(sdv, sdi)["mix_identity"]["status"], "REJECTED")


class ReporteCorrectivoTest(unittest.TestCase):
    def run_case(self, values, method="median", params=None):
        return consensuar_rama(*fixture(values=values), fusion_domain="mask_stft",
                               robust_method=method, params=params or {})

    def assert_statuses(self, report, legacy, admission, execution, convergence):
        self.assertEqual(
            [report[k] for k in ("status", "admission_status", "consensus_execution_status",
                                "irls_convergence_status")],
            [legacy, admission, execution, convergence],
        )

    def test_no_irls(self):
        mask, report = self.run_case([0., .25, 1.])
        self.assertIsNotNone(mask)
        self.assert_statuses(report, "PASS_LIMITED", "PASS_LIMITED", "COMPLETED", "NOT_APPLICABLE")

    def test_convergencia_completa(self):
        mask, report = self.run_case([.25]*5, "huber_irls", H)
        self.assert_statuses(report, "PASS_LIMITED", "PASS_LIMITED", "COMPLETED", "FULL_CONVERGENCE")
        self.assertEqual(report["irls_counts"], {"converged": mask.size})
        self.assertEqual(report["irls_events"], [])

    def test_fallback_valido(self):
        mask, report = self.run_case([0., .125, .875, 1.], "tukey_biweight_irls", dict(T, c_T=.01))
        self.assertEqual(mask[0, 0, 0], .5)
        self.assert_statuses(report, "PASS_LIMITED", "PASS_LIMITED", "COMPLETED", "PARTIAL_FALLBACK")
        self.assertEqual(report["irls_fallback_zero_weight"], mask.size)
        mask, report = self.run_case([0., 0., 0., 1., 1.], "huber_irls", dict(H, max_iters=1))
        self.assertIsNotNone(mask)
        self.assert_statuses(report, "PASS_LIMITED", "PASS_LIMITED", "COMPLETED", "PARTIAL_FALLBACK")
        self.assertGreater(report["irls_non_converged"], 0)

    def test_tukey_empate_bloqueado(self):
        with patch("consenso_robusto._objective", return_value=1.):
            mask, report = self.run_case([0., 0., 0., .25, .5], "tukey_biweight_irls",
                                         dict(T, max_iters=1))
        self.assertIsNone(mask)
        self.assert_statuses(report, "BLOCKED", "PASS_LIMITED", "BLOCKED", None)
        self.assertEqual(report["reason"], "tukey_objective_tie")
        self.assertEqual(report["irls_non_converged"], 1)

    def test_intermedio_invalido_bloqueado(self):
        mask, report = self.run_case([0., 0., 1.], "huber_irls",
                                     dict(H, sigma_min=np.nextafter(0., 1.).item()))
        self.assertIsNone(mask)
        self.assert_statuses(report, "BLOCKED", "PASS_LIMITED", "BLOCKED", None)
        self.assertEqual(report["reason"], "invalid_intermediate")
        self.assertEqual(report["irls_fallback_zero_weight"], 0)

    def test_ultimo_iterado_no_finito(self):
        with patch("consenso_robusto._update", return_value=np.inf):
            mask, report = self.run_case([0., 0., 1.], "huber_irls", dict(H, max_iters=1))
        self.assertEqual(mask[0, 0, 0], 0.)
        self.assert_statuses(report, "PASS_LIMITED", "PASS_LIMITED", "COMPLETED", "PARTIAL_FALLBACK")
        self.assertEqual(report["irls_counts"], {"last_iterate_nonfinite": mask.size})
        self.assertEqual(report["irls_non_converged"], mask.size)
        self.assertTrue(all(not event["converged"] for event in report["irls_events"]))

    def test_compatibilidad_admision_configuracion_y_coordinador(self):
        mask, admitted = self.run_case([0., .25, 1.])
        blocked_mask, blocked = self.run_case([0., 1.], "huber_irls", H)
        self.assertIsNone(blocked_mask)
        self.assert_statuses(blocked, "BLOCKED", "BLOCKED", "BLOCKED", None)
        self.assertEqual(blocked["reason"], "insufficient_k")
        absent_mask, bad_config = self.run_case([0., .25, 1.], "huber_irls", {})
        self.assertIsNone(absent_mask)
        self.assert_statuses(bad_config, "BLOCKED", "PASS_LIMITED", "BLOCKED", None)
        self.assertEqual(bad_config["reason"], "parameter_keys")
        invalid_method = np.array(["huber_irls", "median"])
        absent_mask, invalid = self.run_case([0., .25, 1.], invalid_method)
        self.assertIsNone(absent_mask)
        self.assert_statuses(invalid, "BLOCKED", "PASS_LIMITED", "BLOCKED", None)
        self.assertEqual(admitted["accepted_guide_ids"], ["g0", "g1", "g2"])
        self.assertEqual(admitted["k_admitted"], 3)
        self.assertIsNone(admitted["reason"])
        sdi = consensuar_rama(*fixture(branch="branch_sdi"), fusion_domain="mask_stft",
                              robust_method="median", params={})
        self.assertEqual(coordinar_ramas((mask, admitted), sdi)["status"], "PASS_LIMITED")

    def test_metodo_o_configuracion_rechazados_no_clasifican(self):
        for method, params, reason in (
            ("unknown", {}, "robust_method"),
            ("median", {"tol": 1e-5}, "parameter_keys"),
            ("trimmed_mean", {"p_low": 1, "p_high": 1}, "invalid_trim_counts"),
            ("huber_irls", {}, "parameter_keys"),
        ):
            with self.subTest(method=method):
                mask, report = self.run_case([0., .25, 1.], method, params)
                self.assertIsNone(mask)
                self.assert_statuses(report, "BLOCKED", "PASS_LIMITED", "BLOCKED", None)
                self.assertEqual(report["reason"], reason)
