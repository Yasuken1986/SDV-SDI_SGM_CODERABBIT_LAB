#!/usr/bin/env bash
set -euo pipefail
export PYTHONPATH=experimentos/consenso_1/tests
py=${PYTHON:-python3}
"$py" -B -c 'import platform, numpy, soundfile; print(platform.platform(), platform.python_version(), numpy.__version__, soundfile.__version__, soundfile.__libsndfile_version__)'
printf '\nPruebas nuevas\n'
"$py" -B -m unittest -v test_time_frequency
printf '\nRegresiones focalizadas\n'
"$py" -B -m unittest -v \
  test_time_smooth.TimeSmoothTests.test_boundary_and_no_repair \
  test_time_smooth.TimeSmoothTests.test_both_modes_against_dft_and_stereo \
  test_frequency_bands.FrequencyBandsTests.test_static_equivalence_for_both_extractions \
  test_magnitude_ratio.MagnitudeRatioTests.test_arithmetic_static_phase_clipping_and_epsilon \
  test_integracion_unificada.C1UnifiedTests.test_selects_projected_real
