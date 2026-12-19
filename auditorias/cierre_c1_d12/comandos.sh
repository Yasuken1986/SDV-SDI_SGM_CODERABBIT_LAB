#!/usr/bin/env bash
set -euo pipefail
# Ejecutar desde la raíz del repositorio.
export PYTHONPATH=experimentos/consenso_1/tests
py=${PYTHON:-python3}
"$py" -B -c 'import platform,numpy,soundfile; print(platform.platform(),platform.python_version(),numpy.__version__,soundfile.__version__,soundfile.__libsndfile_version__)'
printf '\nPrueba nueva: separación contractual D-12\n'
"$py" -B -m unittest -v test_d12_contract.D12ContractTests.test_prior_weights_is_not_an_alias
printf '\nRegresiones focalizadas: ponderación explícita y coexistencia de esquemas\n'
"$py" -B -m unittest -v \
  test_static_weights.StaticWeightsTests.test_projected_real \
  test_static_weights.StaticWeightsTests.test_unified_different_branch_weights_shared_by_both_channels \
  test_static_weights.StaticWeightsTests.test_invalid_vectors \
  test_static_weights.StaticWeightsTests.test_tolerance_does_not_normalize_and_zero_is_allowed \
  test_static_weights.StaticWeightsTests.test_arithmetic_rejects_explicit_weights \
  test_magnitude_ratio.MagnitudeRatioTests.test_arithmetic_static_phase_clipping_and_epsilon \
  test_magnitude_ratio.MagnitudeRatioTests.test_independent_branch_configs_and_wav
