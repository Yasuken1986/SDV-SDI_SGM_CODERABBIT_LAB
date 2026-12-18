"""Prueba aislada de promoción de un informe regular; no importa ningún motor."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import ctypes
import errno
import hashlib
import json
import os
from pathlib import Path
import platform
import stat
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Barrier, Event


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def record(path):
    st = path.lstat()
    if stat.S_ISLNK(st.st_mode):
        kind, data = "symlink", os.fsencode(os.readlink(path))
    else:
        require(stat.S_ISREG(st.st_mode), f"No es archivo regular: {path}")
        kind, data = "regular", path.read_bytes()
    return dict(kind=kind, dev=st.st_dev, inode=st.st_ino, size=st.st_size,
                sha256=digest(data))


def write_report(stage, publisher):
    path = Path(stage) / "failure.json"
    obj = {"publisher": publisher, "payload": publisher * 65536}
    expected = json.dumps(obj, sort_keys=True).encode()
    with path.open("xb") as stream:
        stream.write(expected)
    actual = path.read_bytes()
    require(actual == expected and json.loads(actual) == obj, "JSON temporal inválido")
    return path, expected, record(path)


def promote(source, dest):
    rename = ctypes.CDLL(None, use_errno=True).renameat2
    rename.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int,
                       ctypes.c_char_p, ctypes.c_uint)
    rename.restype = ctypes.c_int
    if rename(-100, os.fsencode(source), -100, os.fsencode(dest), 1) != 0:
        return ctypes.get_errno()
    return 0


def exercise(root, results):
    final = root / "promovido.failure.json"
    with TemporaryDirectory(dir=root) as stage:
        src, data, before = write_report(stage, "solo")
        require(not os.path.lexists(final), "Destino inesperado antes de promover")
        code = promote(src, final)
        row = dict(case="nuevo", errno=code, before=before)
        results.append(row)
        if not code:
            row["after"] = record(final)
            require(row["after"] == before and final.read_bytes() == data and
                    not os.path.lexists(src), "Promoción incompleta o cambió identidad")
        else:
            require(not os.path.lexists(final) and record(src) == before,
                    "Un error modificó los archivos")
            raise OSError(code, os.strerror(code))

    for kind in ("vacio", "ocupado", "symlink"):
        dest = root / f"{kind}.failure.json"
        referent = None
        if kind == "symlink":
            referent = root / "referente"
            referent.write_bytes(b"intacto")
            dest.symlink_to(referent.name)
            original = record(referent)
        else:
            dest.write_bytes(b"" if kind == "vacio" else b"original")
        prior = record(dest)
        with TemporaryDirectory(dir=root) as stage:
            src, _, before = write_report(stage, kind)
            code = promote(src, dest)
            after = record(dest)
            results.append(dict(case=kind, errno=code, before=prior, after=after,
                                source_before=before))
            require(code == errno.EEXIST and prior == after and record(src) == before,
                    f"Colisión no segura: {kind}")
            if referent is not None:
                require(record(referent) == original, "Referente alterado")

    dest = root / "aborto.failure.json"
    prior_names = set(root.iterdir())
    try:
        with TemporaryDirectory(dir=root) as stage:
            src = Path(stage) / "failure.json"
            src.write_bytes(b"{")
            json.loads(src.read_bytes())
            raise AssertionError("Se aceptó JSON incompleto")
    except json.JSONDecodeError:
        require(set(root.iterdir()) == prior_names and not os.path.lexists(dest),
                "Restos tras aborto")
    results.append(dict(case="aborto_previo", errno=None, cleaned=True))

    for index in range(16):
        race(root, index, results)


def race(root, index, results):
    dest = root / f"carrera-{index}.failure.json"
    start = Barrier(3, timeout=10)
    published = Event()
    with TemporaryDirectory(dir=root) as left, TemporaryDirectory(dir=root) as right:
        inputs = [write_report(left, "a"), write_report(right, "b")]

        def publisher(src):
            start.wait()
            return promote(src, dest)

        def reader():
            require(not os.path.lexists(dest), "El destino ya existe")
            start.wait()
            complete = missing = 0
            while True:
                done = published.is_set()
                try:
                    data = dest.read_bytes()
                except FileNotFoundError:
                    require(not done and not complete, "Desapareció la publicación")
                    missing += 1
                else:
                    require(any(data == fixture[1] for fixture in inputs),
                            "Lector observó JSON parcial o ajeno")
                    json.loads(data)
                    complete += 1
                if done:
                    return dict(complete=complete, absent=missing)

        with ThreadPoolExecutor(max_workers=3) as pool:
            reading = pool.submit(reader)
            writing = [pool.submit(publisher, item[0]) for item in inputs]
            try:
                codes = [future.result() for future in writing]
            finally:
                published.set()
            samples = reading.result()

        require(sorted(codes) == [0, errno.EEXIST], f"Resultado de carrera: {codes}")
        win = codes.index(0)
        after = record(dest)
        src, _, before = inputs[win]
        loser, _, losing = inputs[1 - win]
        require(not os.path.lexists(src) and after == before and record(loser) == losing,
                "Identidad o temporal incorrectos tras carrera")
        results.append(dict(case=f"carrera-{index}", errno=codes, before=before,
                            after=after, reader=samples))


def android_property(name):
    try:
        return subprocess.check_output(["/system/bin/getprop", name], text=True,
                                       timeout=3).strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--linux-host", action="store_true",
                        help="Ejecutar en Linux de laboratorio; no acredita Termux")
    args = parser.parse_args()
    os.umask(0o077)
    home = Path.home().resolve()
    getprop = Path("/system/bin/getprop").exists()
    api = android_property("ro.build.version.sdk") if getprop else None
    log = dict(platform=platform.system(), machine=platform.machine(),
               python=platform.python_version(), android_api=api,
               scope="linux-host" if args.linux_host else "android-termux", results=[])
    root = None
    try:
        if args.linux_host:
            if sys.platform != "linux" or getprop:
                raise RuntimeError("--linux-host exige Linux no Android")
        elif (api != "36" or platform.machine() not in ("aarch64", "arm64")
              or struct.calcsize("P") != 8
              or "arm64-v8a" not in android_property("ro.product.cpu.abilist").split(",")
              or str(home) not in ("/data/data/com.termux/files/home", "/data/user/0/com.termux/files/home")
              or Path(os.environ.get("PREFIX", "/")).resolve() != home.parent / "usr"
              or not os.getuid()):
            raise RuntimeError("Se requiere Termux ARM64 nativo, API 36 y HOME privado")
        if not args.linux_host:
            log["model"] = android_property("ro.product.model")
        with TemporaryDirectory(prefix="c5-rename-probe-", dir=home) as temp:
            root = Path(temp)
            st = root.stat()
            require(st.st_uid == os.getuid() and stat.S_IMODE(st.st_mode) == 0o700,
                    "Directorio privado inválido")
            log["directory"] = dict(dev=st.st_dev, inode=st.st_ino, mode="0700")
            exercise(root, log["results"])
        log.update(status="PASS")
    except (AttributeError, OSError, RuntimeError) as exc:
        log.update(status="BLOCKED", errno=getattr(exc, "errno", None), error=str(exc))
    except (AssertionError, ValueError) as exc:
        log.update(status="FAIL", error=str(exc))
    if root is not None:
        log["root_cleaned"] = not os.path.lexists(root)
        if not log["root_cleaned"]:
            log.update(status="FAIL", error="No se limpió el directorio propio")
    print(json.dumps(log, indent=2))
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2}[log["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
