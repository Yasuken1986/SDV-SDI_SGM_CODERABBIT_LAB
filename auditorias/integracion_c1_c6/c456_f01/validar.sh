#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=".:experimentos/consenso_1/tests"
python_bin=${PYTHON:-python3}
"$python_bin" -c 'import platform, numpy, soundfile, gmpy2; print(platform.platform(), platform.python_version(), numpy.__version__, soundfile.__version__, soundfile.__libsndfile_version__, gmpy2.__version__)'
suite=experimentos.integracion_c1_c6.tests.test_cierre_c456.Cierre
integration=experimentos.integracion_c1_c6.tests.test_consensos.Integration
echo '=== Pruebas nuevas F-01 ==='
"$python_bin" -m unittest -v \
  "$suite.test_valid_documentary_admission_is_not_execution_authorization" \
  "$suite.test_invalid_authorization_is_never_coerced_or_reported" \
  "$suite.test_documentary_fields_cannot_provide_authorization" \
  "$suite.test_authorization_is_per_call_and_does_not_override_admission"
echo '=== Regresiones focalizadas C1–C6 ==='
"$python_bin" -m unittest -v \
  "$suite.test_c4_admission_distinct_then_real_interface_on_artificial_data" \
  "$suite.test_c6_explicit_h3_reuses_scores_and_exports_without_cross_talk" \
  "$suite.test_rejected_guide_only_leaves_other_valid_branch" \
  "$suite.test_reviewed_collision_never_replaces_existing_or_leaks_staging" \
  "$suite.test_reviewed_export_failure_preserves_other_branch" \
  "$suite.test_publication_refuses_linked_and_overlapping_destination" \
  "$suite.test_c5_certified_dispatch_and_native_atomic_collision" \
  "$integration.test_c4_operational_dispatch_and_independence" \
  "$integration.test_c6_mask_bridge_grid_and_partial_output" \
  "$integration.test_c1_both_variants_match_native_and_repeat" \
  "$integration.test_c2_mask_bridge_and_declared_mix" \
  "$integration.test_c3_operational_dispatch_and_independence"
