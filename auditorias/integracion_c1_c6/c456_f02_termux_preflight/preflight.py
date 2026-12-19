"""Preflight F-02: invoca failure_report de la base fijada con JSON artificial."""

import errno
import hashlib
import json
import os
import platform
import re
import shutil
import stat
import sys
import tempfile
from pathlib import Path

BASE = "5633ffbea8ed20a992a0db51ad44d451dea225d9"
TREE = "864b16cc21221a5ce5fe5b966b4b8b4f6024c615"
VENDOR = Path(__file__).resolve().parent / "vendor"
FIRST = b'{"source":"f02-preflight","revision":1}\n'
SECOND = b'{"source":"f02-preflight","revision":2}\n'


class CheckFailed(Exception):
    """Se observó un incumplimiento de la garantía esperada."""


def check(condition, reason):
    if not condition:
        raise CheckFailed(reason)


def report_snapshot(parent_fd, name):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent_fd)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        check(stat.S_ISREG(info.st_mode), "diagnostic_not_regular")
        data = stream.read(max(len(FIRST), len(SECOND)) + 1)
        check(data == FIRST, "diagnostic_bytes_changed")
    return {
        "device": info.st_dev,
        "inode": info.st_ino,
        "size": info.st_size,
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def main():
    if sys.argv[1:] or not (sys.flags.isolated and sys.dont_write_bytecode):
        print("Uso autorizado: python -I -B preflight.py (sin argumentos)", file=sys.stderr)
        return 2

    result = {
        "reference_commit": BASE,
        "reference_tree": TREE,
        "python": platform.python_version(),
        "architecture": platform.machine(),
        "kernel": platform.release(),
        "android_api": None,
        "checks": dict.fromkeys(
            ("environment", "dependencies", "descriptor", "publish", "collision",
             "publisher_cleanup", "scratch_cleanup"), "NOT_EXECUTED"
        ),
    }

    def passed(name):
        result["checks"][name] = "PASS"

    stage = "environment"
    scratch_path = None
    try:
        get_api = getattr(sys, "getandroidapilevel", None)
        result["android_api"] = get_api() if get_api is not None else None
        home = Path.home().resolve(strict=True)
        if not re.fullmatch(r"/data/(?:data|user/\d+)/com\.termux/files/home", str(home)):
            raise RuntimeError("run_in_com.termux_private_home")
        if home.stat().st_uid != os.getuid():
            raise RuntimeError("home_owner_mismatch")
        if not (all(hasattr(os, attr) for attr in ("O_DIRECTORY", "O_NOFOLLOW", "O_NONBLOCK"))
                and {os.open, os.stat, os.unlink} <= os.supports_dir_fd
                and os.stat in os.supports_follow_symlinks
                and os.listdir in os.supports_fd
                and shutil.rmtree.avoids_symlink_attacks):
            raise RuntimeError("descriptor_operations_unavailable")
        passed(stage)

        stage = "dependencies"
        sys.path.insert(0, str(VENDOR))
        from experimentos.integracion_c1_c6 import publicacion

        expected = VENDOR / "experimentos" / "integracion_c1_c6" / "publicacion.py"
        check(Path(publicacion.__file__).resolve() == expected, "unexpected_publisher_module")
        expected_adapter = VENDOR / "experimentos" / "consenso_1" / "adaptador_termux.py"
        adapter = sys.modules[publicacion.publish.__module__]
        check(Path(adapter.__file__).resolve() == expected_adapter, "unexpected_publisher_primitive")
        passed(stage)

        try:
            stage = "descriptor"
            with tempfile.TemporaryDirectory(prefix="c456-f02-preflight-", dir=home) as scratch:
                scratch_path = Path(scratch)
                parent_fd = os.open(scratch_path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
                try:
                    target = scratch_path / "probe"
                    name = target.name + ".failure.json"
                    publicacion.verify_parent(scratch_path, parent_fd)
                    passed(stage)

                    stage = "publish"
                    publicacion.failure_report(target, parent_fd, FIRST)
                    before = report_snapshot(parent_fd, name)
                    result["published"] = before
                    check(os.listdir(parent_fd) == [name], "temporary_left_after_publish")
                    passed(stage)

                    stage = "collision"
                    try:
                        publicacion.failure_report(target, parent_fd, SECOND)
                    except OSError as exc:
                        result["collision_errno"] = exc.errno
                        check(exc.errno == errno.EEXIST, "collision_did_not_return_EEXIST")
                    else:
                        raise CheckFailed("collision_accepted")
                    check(report_snapshot(parent_fd, name) == before, "existing_report_replaced")
                    passed(stage)

                    stage = "publisher_cleanup"
                    check(os.listdir(parent_fd) == [name], "temporary_left_after_collision")
                    passed(stage)
                finally:
                    os.close(parent_fd)
        finally:
            if scratch_path is not None:
                # No cleanup external to the private TemporaryDirectory.
                if os.path.lexists(scratch_path):
                    stage = "scratch_cleanup"
                    raise CheckFailed("private_scratch_not_removed")
                passed("scratch_cleanup")
    except (CheckFailed, ImportError, OSError, RuntimeError, ValueError, TypeError,
            AttributeError) as exc:
        status = "FAIL" if isinstance(exc, CheckFailed) else "BLOCKED"
        result["checks"][stage] = status
        result["error"] = {
            "stage": stage,
            "type": type(exc).__name__,
            "errno": getattr(exc, "errno", None),
            "message": str(exc),
        }
    else:
        status = "PASS"

    result["status"] = status
    print(json.dumps(result, indent=2, sort_keys=True))
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2}[status]


if __name__ == "__main__":
    raise SystemExit(main())
