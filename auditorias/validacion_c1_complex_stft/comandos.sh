#!/usr/bin/env bash
set -euo pipefail
export PYTHONPATH=experimentos/consenso_1/tests
py=${PYTHON:-python3}
"$py" -B -c 'import platform,numpy,soundfile; print(platform.platform(),platform.python_version(),numpy.__version__,soundfile.__version__,soundfile.__libsndfile_version__)'
"$py" -B -m unittest -v test_complex_stft
"$py" -B -m unittest -v \
  test_integracion_unificada.C1UnifiedTests.test_selects_avg_wave \
  test_integracion_unificada.C1UnifiedTests.test_selects_projected_real \
  test_integracion_unificada.C1UnifiedTests.test_mixed_selection_rejected_even_with_local_manifest_fault \
  test_time_frequency.TimeFrequencyTests.test_render_both_modes_against_dft_and_stereo_independence \
  test_static_weights.StaticWeightsTests.test_waveform
