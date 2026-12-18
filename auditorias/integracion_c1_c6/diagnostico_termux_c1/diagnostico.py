#!/usr/bin/env python3
"""Sondas de identidad y publicación. No importa ni ejecuta el motor C1."""

import argparse
import ctypes
import errno
import fcntl
import hashlib
import json
import os
import platform
import re
import select
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path


class Blocked(Exception):
    """Falta una capacidad necesaria."""


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inventory(root):
    """Incluye directorios y distingue reemplazos con bytes iguales."""
    entries = {}

    def visit(path):
        info = path.lstat()
        key = path.relative_to(root).as_posix()
        identity = (info.st_dev, info.st_ino, info.st_mode)
        if stat.S_ISDIR(info.st_mode):
            entries[key] = [*identity, None]
            for child in sorted(path.iterdir()):
                visit(child)
        else:
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                    f"objeto no admitido: {key}")
            with path.open("rb") as stream:
                opened = os.fstat(stream.fileno())
                require(os.path.samestat(info, opened), f"sustitución: {key}")
                data = stream.read()
            entries[key] = [*identity, sha(data)]

    visit(root)
    return entries


def content(entries):
    return {name: record[-1] for name, record in entries.items()}


def child_read(config, registry, lock_path):
    config, registry, lock_path = map(Path, (config, registry, lock_path))
    # Se abre un descriptor distinto al que bloqueó el padre.
    with lock_path.open("rb") as guard:
        try:
            fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            locked = True
        else:
            locked = False

    seen = {}
    for entry in (config, registry):
        root = entry.parent
        paths = [entry]
        while paths:
            path = paths.pop()
            relative = path.relative_to(root).as_posix()
            with path.open("rb") as stream:
                st = os.fstat(stream.fileno())
                data = stream.read()
                seen[f"{root.name}/{relative}"] = [st.st_dev, st.st_ino, st.st_mode, sha(data)]
            if path.suffix == ".json":
                for ref in json.loads(data)["refs"]:
                    target = path.parent / ref
                    require(target.resolve(strict=True) == target and target.is_relative_to(root),
                            "referencia del lector fuera de la raíz o con enlaces")
                    paths.append(target)
    print(json.dumps([locked, seen]), flush=True)


def spawn(mode, *args, pass_fds=()):
    # Sin multiprocessing.SemLock; solo intérprete, pipes y el fd de publicación.
    bootstrap = ("import runpy,sys; ns=runpy.run_path(sys.argv[1]); "
                 "ns[sys.argv[2]](*sys.argv[3:])")
    return subprocess.Popen(
        [sys.executable, "-I", "-B", "-c", bootstrap, str(Path(__file__).resolve()), mode, *map(str, args)],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, pass_fds=pass_fds, bufsize=0,
    )


def finish(process):
    if process.poll() is None:
        process.kill()
    process.wait()
    process.stdin.close()
    process.stdout.close()


def fixture(root):
    files = {
        "case/config.json": b'{"refs":["manifestos/sdv.json","manifestos/sdi.json","mix.bin"]}',
        "case/mix.bin": b"mix ficticio\n",
        "case/manifestos/sdv.json": b'{"refs":["instrumental.bin"]}',
        "case/manifestos/sdi.json": b'{"refs":["vocal.bin"]}',
        "case/manifestos/instrumental.bin": b"guia instrumental ficticia\n",
        "case/manifestos/vocal.bin": b"guia vocal ficticia\n",
        "review/registro.json": b'{"refs":["respaldo/acta.bin"]}',
        "review/respaldo/acta.bin": b"respaldo ficticio\n",
    }
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def probe_identity(root):
    origin, snapshot = root / "original", root / "copia"
    fixture(origin)
    original = inventory(origin)
    shutil.copytree(origin, snapshot)
    before = inventory(snapshot)
    require(content(original) == content(before), "bytes o estructura distintos al copiar")
    lock_path = root / "cooperativo.lock"
    with lock_path.open("xb") as owner:
        fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
        reader = spawn("child_read", snapshot / "case/config.json", snapshot / "review/registro.json", lock_path)
        try:
            raw, _ = reader.communicate(timeout=10)
            if reader.returncode:
                raise Blocked(f"lector no completó: código {reader.returncode}")
            locked, observed = json.loads(raw)
        except subprocess.TimeoutExpired as exc:
            raise Blocked("lector sin respuesta") from exc
        finally:
            finish(reader)
    require(locked, "el bloqueo cooperativo no produjo exclusión")
    expected = {name: value for name, value in before.items() if value[-1] is not None}
    after = inventory(snapshot)
    require(observed == expected, "el lector no consumió exactamente la copia verificada")
    require(after == before and inventory(origin) == original, "identidad alterada durante la lectura")

    path = snapshot / "case/mix.bin"
    path.write_bytes(b"cambio de contenido")
    require(inventory(snapshot)["case/mix.bin"][-1] != expected["case/mix.bin"][-1],
            "cambio de bytes no detectado")
    alternate = path.with_name("reemplazo.bin")
    alternate.write_bytes((origin / "case/mix.bin").read_bytes())
    os.replace(alternate, path)  # Control de sustitución, solo en la copia de esta sonda.
    replaced = inventory(snapshot)["case/mix.bin"]
    require(replaced[-1] == expected["case/mix.bin"][-1] and replaced[:2] != expected["case/mix.bin"][:2],
            "sustitución por bytes idénticos no detectada")
    require(inventory(origin) == original, "original de prueba alterado")
    return {"status": "PASS_LIMITED", "lector": "sustituto instrumentado; CLI C1 no ejecutada",
            "sha256_leidos": content(observed), "antes_despues": True,
            "contenido_modificado_detectado": True, "sustitucion_mismos_bytes_detectada": True,
            "bloqueo_cooperativo": True, "aislamiento_mismo_uid": False}


def rename_function(lab):
    try:
        call = ctypes.CDLL("libc.so.6" if lab else "libc.so", use_errno=True).renameat2
    except (AttributeError, OSError) as exc:
        raise Blocked("símbolo renameat2 no disponible") from exc
    call.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    call.restype = ctypes.c_int

    def rename(fd, source, target):
        ctypes.set_errno(0)
        rc = call(fd, os.fsencode(source), fd, os.fsencode(target), 1)  # RENAME_NOREPLACE
        return 0 if rc == 0 else ctypes.get_errno() or errno.EIO

    return rename


def check_errno(actual, expected, phase):
    if actual == expected:
        return
    if actual in (0, errno.EEXIST):
        raise ValueError(f"{phase}: resultado inseguro o inesperado: errno={actual}")
    if actual == errno.ENOSYS:
        kind = "syscall no disponible"
    elif actual == errno.EOPNOTSUPP:
        kind = "operación no soportada en este montaje"
    elif actual == errno.EINVAL:
        kind = "flag/operación no aceptados; causa kernel o montaje no determinada"
    elif actual == errno.EXDEV:
        kind = "cruce de montaje no permitido"
    else:
        kind = "error de syscall o entorno"
    raise Blocked(f"{phase}: {kind}; errno={errno.errorcode.get(actual, actual)}")


def contender(fd, gate, source, lab):
    rename = rename_function(lab == "True")
    print("ready", flush=True)
    with os.fdopen(int(gate), "rb") as start:
        require(start.read(1) == b"", "señal de inicio inválida")
    print(rename(int(fd), source, "concurrente"), flush=True)


def race(fd, lab):
    processes = []
    read_gate, write_gate = os.pipe()
    with os.fdopen(read_gate, "rb") as gate_reader, os.fdopen(write_gate, "wb") as gate_writer:
        return race_workers(fd, lab, processes, gate_reader, gate_writer)


def race_workers(fd, lab, processes, gate_reader, gate_writer):
    try:
        for name in ("uno", "dos"):
            processes.append(spawn("contender", fd, gate_reader.fileno(), name, lab, pass_fds=(fd, gate_reader.fileno())))
        for process in processes:
            if not select.select([process.stdout], [], [], 10)[0] or process.stdout.readline() != b"ready\n":
                raise Blocked("contendiente no armado")
        gate_writer.close()  # EOF libera a ambos contendientes listos.
        results = []
        for process in processes:
            raw, _ = process.communicate(timeout=10)
            if process.returncode:
                raise Blocked(f"contendiente no completó: código {process.returncode}")
            results.append(int(raw))
        return results
    except subprocess.TimeoutExpired as exc:
        raise Blocked("contienda sin respuesta") from exc
    finally:
        for process in processes:
            finish(process)


def probe_publish(root, lab):
    rename = rename_function(lab)
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for name in ("preparado", "ocupado", "uno", "dos"):
            directory = root / name
            (directory / "sub").mkdir(parents=True)
            (directory / "marca").write_text(name, encoding="ascii")
            (directory / "sub/detalle").write_bytes(b"contenido completo\n")
        prior = {p.name: inventory(p) for p in root.iterdir()}
        check_errno(rename(fd, "preparado", "libre"), 0, "destino libre")
        require(inventory(root / "libre") == prior["preparado"]
                and not (root / "preparado").exists(), "traslado libre incompleto")
        collision = rename(fd, "libre", "ocupado")
        require(inventory(root / "ocupado") == prior["ocupado"], "destino ocupado alterado")
        require(inventory(root / "libre") == prior["preparado"], "origen alterado por colisión")
        check_errno(collision, errno.EEXIST, "destino ocupado")
        (root / "vacio").mkdir()
        empty = inventory(root / "vacio")
        empty_collision = rename(fd, "libre", "vacio")
        require(inventory(root / "vacio") == empty and inventory(root / "libre") == prior["preparado"],
                "destino vacío u origen alterados")
        check_errno(empty_collision, errno.EEXIST, "destino vacío existente")
        results = race(fd, lab)
        if results.count(0) != 1:
            for result in results:
                if result not in (0, errno.EEXIST):
                    check_errno(result, 0, "contienda")
            raise ValueError(f"contienda: se requiere exactamente un ganador; {results}")
        winner, loser = ("uno", "dos") if results[0] == 0 else ("dos", "uno")
        check_errno(results[("uno", "dos").index(loser)], errno.EEXIST, "contendiente perdedor")
        require(inventory(root / "concurrente") == prior[winner] and inventory(root / loser) == prior[loser],
                "ganador parcial o perdedor alterado")
        require({p.name for p in root.iterdir()} == {"libre", "ocupado", "vacio", "concurrente", loser}
                and inventory(root / "ocupado") == prior["ocupado"], "inventario final inesperado")
        return {"status": "PASS", "destino_libre_errno": 0, "destino_ocupado_errno": "EEXIST", "destino_vacio_errno": "EEXIST",
                "ocupado_sha256": content(prior["ocupado"]), "ganador": winner,
                "concurrentes": dict(zip(("uno", "dos"), [errno.errorcode.get(n, n) for n in results]))}
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lab-linux", action="store_true", help="control local Linux, no evidencia Android")
    args = parser.parse_args()
    api = None
    report = {"python": platform.python_version(), "maquina": platform.machine(),
              "kernel": platform.release(), "android_api": api, "modo": "laboratorio" if args.lab_linux else "Termux"}
    try:
        if args.lab_linux:
            if Path("/system/bin/getprop").exists() or sys.platform != "linux":
                raise Blocked("--lab-linux solo admite Linux sin Android")
            parent = Path("/tmp").resolve(strict=True)
        else:
            parent = Path.home().resolve(strict=True)
            private_home = re.fullmatch(r"/data/(?:data|user/\d+)/com\.termux/files/home", str(parent))
            if not private_home or not Path("/system/bin/getprop").is_file():
                raise Blocked("HOME no corresponde al almacenamiento privado oficial de Termux")
            def getprop(key):
                return subprocess.check_output(["/system/bin/getprop", key], text=True, timeout=5).strip()

            try:
                report["android_api"] = getprop("ro.build.version.sdk")
                report["modelo"] = getprop("ro.product.model")
                report["build_android"] = getprop("ro.build.id")
            except (OSError, subprocess.SubprocessError) as exc:
                raise Blocked(f"no se pudo identificar Android: {exc}") from exc
            if (report["android_api"] != "36" or platform.machine() != "aarch64"
                    or sys.version_info[:3] != (3, 14, 6)):
                raise Blocked("requiere HOME privado oficial de Termux, Android API 36, aarch64 y Python 3.14.6")
        report["montaje_st_dev"] = parent.stat().st_dev
        with tempfile.TemporaryDirectory(prefix=".c1-core4-diag-", dir=parent) as workspace:
            for label, probe in (("A", probe_identity), ("B", lambda root: probe_publish(root, args.lab_linux))):
                try:
                    subdir = Path(workspace) / label
                    subdir.mkdir()
                    report[label] = probe(subdir)
                except (ValueError, FileNotFoundError) as exc:
                    report[label] = {"status": "FAIL", "motivo": str(exc)}
                except (Blocked, OSError) as exc:
                    report[label] = {"status": "BLOCKED", "motivo": str(exc)}
        require(not os.path.lexists(workspace), "raíz temporal no retirada")
        report["limpieza"] = "raíz propia retirada"
    except Blocked as exc:
        report["entorno"] = {"status": "BLOCKED", "motivo": str(exc)}
    except (OSError, ValueError) as exc:
        report["operacion"] = {"status": "FAIL", "motivo": str(exc)}
    for label in ("A", "B"):
        report.setdefault(label, {"status": "BLOCKED", "motivo": "precondición u operación no disponible"})
    statuses = {entry.get("status") for entry in report.values() if isinstance(entry, dict)}
    report["status"] = next(status for status in ("FAIL", "BLOCKED", "PASS_LIMITED", "PASS") if status in statuses)
    print(json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True))
    return {"PASS": 0, "PASS_LIMITED": 0, "BLOCKED": 2, "FAIL": 1}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
