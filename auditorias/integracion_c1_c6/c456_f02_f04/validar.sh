#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=".:experimentos/consenso_1/tests"
py=${PYTHON:-python3}
base=experimentos.integracion_c1_c6.tests.test_cierre_c456.Cierre
echo '=== Nueva cobertura ==='
"$py" -m unittest -v \
 "$base.test_f02_destination_parent_changed_after_verification" \
 "$base.test_f02_unavailable_publication_fails_closed" \
 "$base.test_f03_initial_failures_publish_only_a_diagnostic" \
 "$base.test_f03_existing_diagnostic_is_preserved" \
 "$base.test_f04_admitted_renderer_rejects_invalid_inputs_before_stft" \
 "$base.test_f04_admitted_renderer_valid_fixture"
echo '=== Regresiones focalizadas ==='
"$py" -m unittest -v \
 "$base.test_c5_certified_dispatch_and_native_atomic_collision" \
 "$base.test_c5_selector_refuses_inactive_unproved_guide_before_cells" \
 "$base.test_authorization_is_per_call_and_does_not_override_admission" \
 "$base.test_c4_admission_distinct_then_real_interface_on_artificial_data" \
 "$base.test_c6_explicit_h3_reuses_scores_and_exports_without_cross_talk" \
 "$base.test_reviewed_collision_never_replaces_existing_or_leaks_staging" \
 "$base.test_reviewed_export_failure_preserves_other_branch" \
 "$base.test_rejected_guide_only_leaves_other_valid_branch" \
 experimentos.consenso_5.tests.test_sintesis.Campaign.test_publish_abort_and_no_replace \
 experimentos.consenso_5.tests.test_alcance_sintetico.ScopeTests.test_nominal_repetition \
 experimentos.integracion_c1_c6.tests.test_consensos.Integration.test_c4_operational_dispatch_and_independence
