"""D-12: an I4 parameter must not enter any C1 branch route."""
import unittest

import numpy as np

from test_flujo_sintetico import c1
from test_integracion_projected_real import EPS, PARAMS


class D12ContractTests(unittest.TestCase):
    def test_prior_weights_is_not_an_alias(self):
        mix = np.arange(38, dtype=float).reshape(19, 2) / 128
        guides = [mix * 0.25, mix * 0.5]
        configs = {
            "waveform": {"fusion_domain": "waveform"},
            "complex_stft": {"fusion_domain": "complex_stft", "stft_params": PARAMS},
        }
        for mode in ("projected_real", "magnitude_ratio"):
            configs[mode] = {"fusion_domain": "mask_stft", "mask_extraction_mode": mode,
                             "stft_params": PARAMS, "epsilon": EPS}
        for route, config in configs.items():
            for scheme, weights, reason in (
                ("arithmetic", {}, "configuración incompatible"),
                ("static", {"weights": [0.25, 0.75]}, "configuración incompatible"),
                ("static", {}, "vector explícito"),
            ):
                with self.subTest(route=route, scheme=scheme, explicit=bool(weights)):
                    with self.assertRaisesRegex(c1.Blocked, reason):
                        c1.render_branch({**config, **weights, "weighting_scheme": scheme,
                                          "prior_weights": [0.75, 0.25]}, mix, guides, {})
