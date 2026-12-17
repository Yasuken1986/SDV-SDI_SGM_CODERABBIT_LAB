"""Campaña aislada N01–N16. Ejecutar con Python -I -B."""
import hashlib
import inspect
import json
import math
import platform
import struct
import subprocess
import sys
from collections import Counter
from fractions import Fraction
from itertools import permutations
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

BASE = "f03c64c64c918b5e7ecb18229ea463249a0589e5"
SHA256 = "737b62087d26191d4625a5f7b729bae200648caac937a71b723dc27672b6ae10"
PATH = "experimentos/consenso_5/nucleo_log_ratios.py"
D = float.fromhex("0x0.0000000000001p-1022")
FMAX = sys.float_info.max
CASES = [f"N{i:02}" for i in range(1, 11)] + [
    "N11a", "N11b", "N11c", "N11d", "N12", "N13", "N14", "N15", "N16a", "N16b"
]


def encode(value):
    if type(value) is float:
        return {"hex": value.hex(), "bits_be": struct.pack(">d", value).hex()}
    if type(value) in (tuple, list):
        return {"type": type(value).__name__, "items": [encode(x) for x in value]}
    if type(value) is dict:
        return {key: encode(item) for key, item in value.items()}
    return value


def success(value, active=2, declared=2):
    return dict(status="SUCCESS", log_aggregate=value, active_count=active,
                declared_count=declared)


def error(code, index=None):
    result = dict(status="ERROR", code=code)
    if index is not None:
        result["index"] = index
    return result


class Campaign:
    def __init__(self, module):
        self.module = module
        self.operator = module.aggregate_log_ratios
        self.observations = {case: [] for case in CASES}

    def call(self, case, label, values, weights, expected, *, tolerance=None, inject=None):
        before = encode((values, weights))
        checks = {}
        calls = []
        exception = None
        actual = None

        def fsum(sequence):
            terms = tuple(sequence)
            calls.append(encode(terms))
            stage, injected = inject
            return injected if len(calls) == stage else sum_original(terms)

        try:
            if inject is None:
                actual = self.operator(values, weights)
            else:
                sum_original = math.fsum
                with patch.object(self.module.math, "fsum", side_effect=fsum):
                    actual = self.operator(values, weights)
        except Exception as exc:
            exception = {"type": type(exc).__name__, "message": str(exc)}

        checks["input_unchanged"] = before == encode((values, weights))
        checks["normal_return"] = exception is None
        checks["exact_result"] = encode(actual) == encode(expected)
        delta = None
        if tolerance is not None:
            checks.pop("exact_result")
            checks["reference_shape"] = (
                type(actual) is dict and actual.keys() == expected.keys()
                and all(actual[k] == expected[k] for k in expected if k != "log_aggregate")
                and type(actual["log_aggregate"]) is float
                and math.isfinite(actual["log_aggregate"])
            )
            checks["absolute_bound"] = False
            if checks["reference_shape"]:
                selected = [v for v, w in zip(values, weights) if w > 0]
                selected_weights = [Fraction(w) for w in weights if w > 0]
                ref = float(sum(w * Fraction(v) for w, v in zip(selected_weights, selected))
                            / sum(selected_weights))
                got = actual["log_aggregate"]
                delta = abs(Fraction(got) - Fraction(ref))
                checks["reference_value"] = ref == expected["log_aggregate"]
                checks["absolute_bound"] = delta <= Fraction(tolerance)
                checks["convexity"] = min(selected) <= got <= max(selected)

        if expected["status"] == "ERROR":
            checks["no_partial_aggregate"] = (
                type(actual) is dict and actual.keys() <= {"status", "code", "index"}
            )
        if inject is not None:
            checks["injection_call_sequence"] = len(calls) == inject[0] and (
                calls[0] == encode((1.0, 1.0))
            ) and (inject[0] == 1 or calls[1] == encode((1.0, 3.0)))
            checks["production_signature"] = tuple(inspect.signature(self.operator).parameters) == (
                "log_ratios", "weights"
            )

        self.observations[case].append(dict(
            label=label, inputs=before, expected=encode(expected), actual=encode(actual),
            checks=checks, exception=exception, tolerance=encode(tolerance),
            absolute_error_rational=str(delta) if delta is not None else None,
            injected_fsum_return=encode(inject), fsum_arguments=calls,
        ))
        return actual

    def compare(self, case, label, previous, current):
        self.observations[case].append(dict(
            label=label, expected=encode(previous), actual=encode(current),
            checks={"same_bits_and_diagnosis": encode(previous) == encode(current)},
        ))

    def execute(self):
        call = self.call
        inf, nan = float("inf"), float("nan")
        equal = (1.0, 1.0)
        for label, values in [("subnormales", (D, D, D)), ("primero negativo", (-0.0, 0.0)),
                              ("primero positivo", (0.0, -0.0))]:
            call("N01", label, values, (1.0,) * len(values),
                 success(values[0], len(values), len(values)))
        for weights in [(2.0, 2.0), (FMAX, FMAX)]:
            call("N02", "masa bruta normal o extrema", (2.0, 6.0), weights, success(4.0))
        call("N03", "pesos desiguales", (0.0, 4.0), (1.0, 3.0), success(3.0))
        call("N04", "un activo y cero negativo", (1.0, -0.0), (0.0, D),
             success(-0.0, active=1))
        for signed_zero in (0.0, -0.0):
            for value in (5.0, nan, inf, -inf):
                call("N05", "inactivo finito o no finito", (2.0, 6.0, value),
                     (1.0, 1.0, signed_zero), success(4.0, declared=3))
        for value in (nan, inf, -inf, 7):
            call("N06", "activo inválido", (2.0, 6.0, value), (1.0,) * 3,
                 error("INVALID_ACTIVE_LOG_RATIO", 2))
        call("N06", "tipo inactivo inválido", (2.0, 6.0, 7), (1.0, 1.0, 0.0),
             error("INVALID_LOG_RATIO_TYPE", 2))
        call("N06", "inactivo inválido anterior al activo inválido", (7, nan), (0.0, 1.0),
             error("INVALID_LOG_RATIO_TYPE", 0))
        call("N07", "masa nula precede log-ratios", (nan, inf), (0.0, -0.0),
             error("ZERO_WEIGHT_MASS"))
        for weight in (-1.0, nan, inf, -inf, 1, True, "1"):
            call("N08", "peso inválido precede log-ratio activo inválido", (nan, 6.0),
                 (1.0, weight), error("INVALID_WEIGHT", 1))
        for values, weights in [((), ()), ((nan,), (1,)), ((1.0, 2.0), (False,)),
                                ("no secuencia admitida", (False, 1.0)), ((1.0, 2.0), None)]:
            call("N09", "forma o cardinalidad precede pesos", values, weights,
                 error("INVALID_INPUT_LENGTH"))
        call("N10", "u activo redondea a cero", (0.0, 1.0), (2.0, D),
             error("WEIGHT_PRECISION_LIMIT", 1))
        call("N10", "alpha activo redondea a cero", (0.0, 1.0, 2.0), (1.0, 1.0, D),
             error("WEIGHT_PRECISION_LIMIT", 2))
        call("N11a", "extremos opuestos", (-FMAX, FMAX), equal, success(0.0), tolerance=0.0)
        call("N11b", "desbordamiento", (FMAX, FMAX - 2.0**971), (1.0, 2.0**-53),
             error("NONFINITE_AGGREGATE"))
        call("N11c", "productos subnormales", (D, D, 0.0), (1.0,) * 3, success(D, 3, 3),
             tolerance=D)
        cancellation = (1.0, -1.0, 3.0 * 2.0**-52)
        call("N11d", "cancelación", cancellation, (1.0,) * 3, success(2.0**-52, 3, 3),
             tolerance=2.0**-104)
        for label, values, weights, expected in [
            ("éxito con cero negativo", [-0.0, 1.0], [1.0, 0.0], success(-0.0, active=1)),
            ("error", [nan, 1.0], [1.0, 1.0], error("INVALID_ACTIVE_LOG_RATIO", 0)),
        ]:
            a = call("N12", label + " primera invocación", values, weights, expected)
            b = call("N12", label + " segunda invocación planificada", values, weights, expected)
            self.compare("N12", label, a, b)
        call("N13", "permutar pares N03", (4.0, 0.0), (3.0, 1.0), success(3.0))
        for order in permutations(range(3)):
            call("N13", f"permutar pares N11d: {order}", tuple(cancellation[i] for i in order),
                 (1.0,) * 3, success(2.0**-52, 3, 3), tolerance=2.0**-104)

        groups = {"SDV-L": (0.0, 2.0), "SDV-R": (2.0, 4.0),
                  "SDI-L": (4.0, 6.0), "SDI-R": (6.0, 8.0)}
        for case in ("N14", "N15"):
            controls = {name: call(case, f"{name} original", values, equal, success(2.0*i+1.0))
                        for i, (name, values) in enumerate(groups.items())}
            changed = {"SDV-L": ((10.0, 12.0), success(11.0))}
            if case == "N15":
                changed["SDV-R"] = ((nan, 4.0), error("INVALID_ACTIVE_LOG_RATIO", 0))
                values, expected = changed["SDV-R"]
                call(case, "SDV-R error antes de las demás llamadas", values, equal, expected)
            for i, name in reversed(list(enumerate(groups))):
                if case == "N15" and name == "SDV-R":
                    continue
                values, expected = changed.get(name, (groups[name], success(2.0*i+1.0)))
                actual = call(case, f"{name} después de la perturbación", values, equal, expected)
                if name not in changed:
                    self.compare(case, f"{name} conserva su resultado", controls[name], actual)

        for injected in (math.nextafter(2.0, -inf), math.nextafter(6.0, inf)):
            call("N16a", "agregado finito fuera del intervalo", (2.0, 6.0), equal,
                 error("NUMERIC_INVARIANT_FAIL"), inject=(2, injected))
        for injected in (inf, 0.0):
            call("N16b", "masa inválida; no se llama a la reducción", (2.0, 6.0), equal,
                 error("WEIGHT_NORMALIZATION_FAILURE"), inject=(1, injected))


def main():
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    reference = subprocess.check_output(["git", "show", f"{BASE}:{PATH}"])
    source = Path(PATH).read_bytes()
    digest = hashlib.sha256(source).hexdigest()
    if head != BASE or source != reference or digest != SHA256:
        raise SystemExit("BLOCKED: HEAD o bytes del módulo distintos de la base autorizada")

    u = 2.0**-53
    conditions = dict(
        binary64=(sys.float_info.radix, sys.float_info.mant_dig, sys.float_info.min_exp,
                  sys.float_info.max_exp, struct.calcsize("d")) == (2, 53, -1021, 1024, 8),
        nearest_even=sys.float_info.rounds == 1 and 1.0 + u == 1.0
        and (1.0 + 2*u) + u == 1.0 + 4*u,
        gradual_subnormals=D > 0.0 and D / 2.0 == 0.0 and (3.0*D) / 2.0 == 2.0*D
        and sys.float_info.min / 2.0 > 0.0,
    )
    evidence = dict(commit=head, module_sha256=digest, python=sys.version,
                    os=platform.platform(), binary64_checks=conditions)
    if all(conditions.values()):
        module = ModuleType("nucleo_log_ratios")
        exec(compile(source, PATH, "exec"), module.__dict__)
        campaign = Campaign(module)
        campaign.execute()
        evidence["cases"] = {
            case: dict(status=("PASS" if items and all(all(x["checks"].values()) for x in items)
                               else "FAIL" if items else "NOT_EXECUTED"), observations=items)
            for case, items in campaign.observations.items()
        }
    else:
        evidence["cases"] = {case: dict(status="BLOCKED", observations=[]) for case in CASES}
    statuses = Counter(item["status"] for item in evidence["cases"].values())
    evidence["counts"] = {key: statuses[key] for key in
                          ("PASS", "FAIL", "BLOCKED", "NOT_EXECUTED", "PASS_LIMITED")}
    Path(sys.argv[1]).write_text(json.dumps(evidence, allow_nan=False, indent=2) + "\n",
                                 encoding="utf-8")
    print(evidence["python"], evidence["os"])
    print(f"Commit: {head}; SHA-256: {digest}")
    print("Entorno binary64:", conditions)
    for case, item in evidence["cases"].items():
        print(f"{case}: {item['status']} ({len(item['observations'])} observaciones)")
        for obs in item["observations"]:
            if not all(obs["checks"].values()):
                print(json.dumps(obs, allow_nan=False))
    print(evidence["counts"])
    return 0 if statuses["PASS"] == len(CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
