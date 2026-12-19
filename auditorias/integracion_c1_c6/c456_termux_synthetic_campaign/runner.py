"""Run only artificial C456 cases against source material extracted from the fixed Git commit."""
import argparse
import contextlib
import ctypes
import importlib
import io
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

BASE = "5633ffbea8ed20a992a0db51ad44d451dea225d9"
TREE = "864b16cc21221a5ce5fe5b966b4b8b4f6024c615"
PACKAGE = Path(__file__).resolve().parent
SOURCES = (
    *(f"experimentos/consenso_{i}" for i in range(1, 7)),
    "experimentos/integracion_c1_c6", "experimentos/v2_evaluaciones/elis/motor",
    "auditorias/validacion_c1/sintetico.py",
)
CASES = (
    "test_dependency_negative",
    "test_authorization_is_per_call_and_does_not_override_admission",
    "test_c4_admission_distinct_then_real_interface_on_artificial_data",
    "test_c6_default_policy_does_not_dispatch",
    "test_c6_explicit_h3_reuses_scores_and_exports_without_cross_talk",
    "test_rejected_guide_only_leaves_other_valid_branch",
    "test_c5_repeat_and_verify_exports",
    "test_c5_channel_and_branch_isolation",
    "test_c5_certified_dispatch_and_native_atomic_collision",
    "test_c5_selector_refuses_inactive_unproved_guide_before_cells",
    "test_c5_second_writer_abort",
    "test_reviewed_export_failure_preserves_other_branch",
    "test_f02_unavailable_publication_fails_closed",
)


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def dependencies(loader=importlib.import_module):
    modules, errors = {}, {}
    for key in ("numpy", "soundfile", "gmpy2"):
        try:
            modules[key] = loader(key)
        except (ImportError, OSError) as exc:
            errors[key] = str(exc)
    if errors:
        raise RuntimeError(f"dependency_missing_or_unloadable: {errors}")
    np, sf, mp = (modules[key] for key in ("numpy", "soundfile", "gmpy2"))
    require(mp.version() == "2.2.2", "gmpy2_version_requires_2.2.2")
    require(np.finfo(np.float64).nmant == 52, "binary64_required")
    require(sf.check_format("WAV", "PCM_16"), "libsndfile_pcm16_unavailable")
    bounds = []
    exact = mp.mpq(1, 3)
    for mode in (mp.RoundDown, mp.RoundUp):
        with mp.context(precision=64, round=mode):
            bounds.append(mp.mpq(mp.mpfr(exact)))
    require(bounds[0] < exact < bounds[1], "mpfr_directed_rounding_unavailable")
    return dict(numpy=np.__version__, soundfile=sf.__version__, libsndfile=sf.__libsndfile_version__,
                gmpy2=mp.version(), mpfr=mp.mpfr_version(), gmp=mp.mp_version(), mpc=mp.mpc_version())


def test_dependency_negative():
    def missing(name):
        if name == "gmpy2":
            raise ImportError("simulated missing gmpy2")
        return importlib.import_module(name)

    def incompatible(name):
        if name == "gmpy2":
            return type("Unsupported", (), {"version": staticmethod(lambda: "unsupported")})
        return importlib.import_module(name)

    for loader, code in ((missing, "dependency_missing_or_unloadable"),
                         (incompatible, "gmpy2_version_requires_2.2.2")):
        with unittest.TestCase().assertRaisesRegex(RuntimeError, code):
            dependencies(loader)


def archive_checkout(scratch):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(PACKAGE.parents[2]), *args])

    require(git("rev-parse", BASE + "^{tree}").decode().strip() == TREE, "base_tree_mismatch")
    archive = git("archive", "--format=tar", BASE, *SOURCES)
    with tarfile.open(fileobj=io.BytesIO(archive)) as bundle:
        require(all(m.isdir() or (m.isfile() and Path(m.name).suffix in {".py", ".txt", ".md", ".json"})
                    for m in bundle.getmembers()), "archive_contains_unexpected_member")
        bundle.extractall(scratch, filter="data")


def run_cases(scratch):
    from experimentos.integracion_c1_c6 import publicacion

    require(shutil.rmtree.avoids_symlink_attacks, "descriptor_relative_cleanup_unavailable")
    ctypes.CDLL(None, use_errno=True).renameat2
    fd = os.open(scratch, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        target = scratch / "primitive-probe"
        with publicacion.staging(fd) as (token, path):
            (path / "probe.txt").write_bytes(b"synthetic precondition probe")
            publicacion.promote(fd, token, path, target)
        require((target / "probe.txt").read_bytes() == b"synthetic precondition probe",
                "primitive_probe_content")
        require(not list(scratch.glob(".c456-*")), "primitive_probe_staging")
    finally:
        os.close(fd)

    from casos import Campaign
    from experimentos.consenso_5.tests.test_sintesis import Campaign as NativeC5

    results = []
    for name in CASES:
        if name == "test_dependency_negative":
            case = unittest.FunctionTestCase(test_dependency_negative)
        elif name == "test_c5_channel_and_branch_isolation":
            case = NativeC5("test_isolation")
        else:
            case = Campaign(name)
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            result = unittest.TestResult()
            case.run(result)
        failed = result.errors + result.failures
        row = {"case": name, "status": "FAIL" if failed else "NOT_EXECUTED" if result.skipped else "PASS"}
        if failed:
            row["detail"] = failed[0][1].splitlines()[-1][:600]
        if result.skipped:
            row["detail"] = result.skipped[0][1]
        if hasattr(case, "measurements"):
            row["wav"] = case.measurements
        results.append(row)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--development", action="store_true", help="Linux development only, never Android")
    args = parser.parse_args()
    report = dict(reference_commit=BASE, reference_tree=TREE, C7="NOT_EXECUTED",
                  environment=dict(python=platform.python_version(), system=platform.system(),
                                   machine=platform.machine(), kernel=platform.release()),
                  status="BLOCKED", cases=[{"case": n, "status": "NOT_EXECUTED"} for n in CASES])
    cwd, tmp_setting = Path.cwd(), tempfile.tempdir
    scratch = None
    old_paths = sys.path[:]
    try:
        if args.development:
            require(platform.system() == "Linux" and not hasattr(sys, "getandroidapilevel"),
                    "development_requires_linux_not_android")
            parent = Path("/tmp")
        else:
            parent = Path.home().resolve(strict=True)
            require(bool(re.fullmatch(r"/data/(?:data|user/\d+)/com\.termux/files/home", str(parent)))
                    and parent.stat().st_uid == os.getuid() and platform.machine() == "aarch64",
                    "private_aarch64_termux_home_required")
        with tempfile.TemporaryDirectory(prefix="c456-campaign-", dir=parent) as work:
            scratch = Path(work)
            tempfile.tempdir = work
            os.chdir(scratch)
            try:
                report["dependencies"] = dependencies()
                archive_checkout(scratch)
                sys.path[:0] = [work, str(scratch / "experimentos/consenso_1/tests"), str(PACKAGE)]
                report["cases"] = run_cases(scratch)
                report["status"] = ("PASS_LIMITED" if all(r["status"] == "PASS" for r in report["cases"])
                                    else "FAIL")
            finally:
                os.chdir(cwd)
                tempfile.tempdir = tmp_setting
                sys.path[:] = old_paths
    except KeyboardInterrupt:
        report.update(status="BLOCKED", reason="interrupted")
    except (AttributeError, ImportError, OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as exc:
        report.update(reason=f"{type(exc).__name__}: {exc}")
    finally:
        report["scratch_cleanup"] = "NOT_EXECUTED" if scratch is None else (
            "FAIL" if os.path.lexists(scratch) else "PASS")
        if report["scratch_cleanup"] == "FAIL":
            report.update(status="FAIL", retained_scratch=str(scratch))
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    return {"PASS_LIMITED": 0, "FAIL": 1, "BLOCKED": 2}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
