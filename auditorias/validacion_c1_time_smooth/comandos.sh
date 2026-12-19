#!/usr/bin/env bash
set -euo pipefail
export PYTHONPATH=experimentos/consenso_1/tests
"${PYTHON:-python}" -B -m unittest -v test_time_smooth
"${PYTHON:-python}" -B -m unittest -v \
  test_static_weights.StaticWeightsTests.test_projected_real \
  test_magnitude_ratio \
  test_frequency_bands.FrequencyBandsTests.test_both_modes_against_independent_dft_and_stereo \
  test_frequency_bands.FrequencyBandsTests.test_independent_branches_and_actual_report \
  test_integracion_projected_real.C1ProjectedReal.test_B04_analytic_bin \
  test_integracion_projected_real.C1ProjectedReal.test_B07_nonfinite_before_clip \
  test_integracion_unificada.C1UnifiedTests.test_selects_avg_wave \
  test_integracion_unificada.C1UnifiedTests.test_selects_projected_real \
  test_integracion_unificada.C1UnifiedTests.test_local_failure_before_and_after_dispatch
