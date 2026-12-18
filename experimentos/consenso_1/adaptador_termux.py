"""Adaptador Core-4: copia privada, CLI C1 y publicación sin reemplazo."""

import argparse
from contextlib import contextmanager
import ctypes
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile

import numpy as np
import soundfile as sf

NATIVE = Path(__file__).resolve().with_name("consenso.py")
BRANCHES = {"sdv": "SDV.wav", "sdi": "SDI.wav"}


class Rejected(ValueError):
    """El expediente o el resultado no se puede publicar."""


def require(condition, message):
    if not condition:
        raise Rejected(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def disjoint(a, b):
    return not a.is_relative_to(b) and not b.is_relative_to(a)


def inventory(root):
    """Recoge estructura, identidad y contenido, sin seguir enlaces."""
    records = {}

    def visit(path, relative):
        before = path.lstat()
        key = (before.st_dev, before.st_ino, before.st_mode, before.st_size,
               before.st_mtime_ns, before.st_ctime_ns)
        if stat.S_ISDIR(before.st_mode):
            records[relative] = (key, None)
            for child in sorted(path.iterdir()):
                visit(child, relative / child.name)
        else:
            require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
                    f"archivo no regular o enlazado: {relative}")
            records[relative] = (key, digest(path))
        after = path.lstat()
        require(key == (after.st_dev, after.st_ino, after.st_mode, after.st_size,
                        after.st_mtime_ns, after.st_ctime_ns),
                f"cambio durante el inventario: {relative}")

    visit(root, Path("."))
    require(records[Path(".")][1] is None, "se requiere una raíz de directorio")
    return records


def content(records):
    return {path: value[1] for path, value in records.items()}


def snapshot(source, destination):
    before = inventory(source)
    shutil.copytree(source, destination, symlinks=True)
    copied = inventory(destination)
    require(before == inventory(source), f"origen modificado durante la copia: {source}")
    require(content(before) == content(copied), "estructura o SHA-256 de la copia incorrectos")
    return copied


@contextmanager
def private_area(home):
    root = home / ".c1-core4"
    root.mkdir(mode=0o700, exist_ok=True)
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(root, flags)
    try:
        info = os.fstat(fd)
        require(info.st_uid == os.getuid() and not info.st_mode & 0o077,
                "el área de trabajo debe ser privada y pertenecer al usuario")
        lock = os.open(".lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK,
                       mode=0o600, dir_fd=fd)
        try:
            entry = os.fstat(lock)
            require(stat.S_ISREG(entry.st_mode) and entry.st_uid == os.getuid()
                    and entry.st_nlink == 1 and not entry.st_mode & 0o077,
                    "archivo de bloqueo inválido")
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield root, fd
        finally:
            os.close(lock)
    finally:
        os.close(fd)


def publish(source_fd, source, target_fd, target):
    try:
        # The process namespace exposes libc in Termux and glibc on Linux.
        rename = ctypes.CDLL(None, use_errno=True).renameat2
    except AttributeError as exc:
        raise Rejected("libc no expone renameat2; publicación cancelada") from exc
    rename.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p,
                       ctypes.c_uint)
    rename.restype = ctypes.c_int
    if rename(source_fd, os.fsencode(source), target_fd, os.fsencode(target), 1) != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), target)


def referenced_hash(files, raw):
    require(isinstance(raw, str) and not Path(raw).is_absolute() and ".." not in Path(raw).parts,
            "ruta de entrada inválida en el informe")
    value = files.get(Path(raw))
    require(isinstance(value, str), f"el informe referencia un archivo fuera del inventario: {raw}")
    return value


def verify_wav(path, mix):
    with sf.SoundFile(path) as wav:
        require(wav.format == "WAV" and wav.subtype == mix["subtype"]
                and wav.frames == mix["frames"] and wav.channels == mix["channels"] == 2
                and wav.samplerate == mix["sample_rate"],
                f"cabecera WAV inesperada: {path.name}")
        count = 0
        for block in wav.blocks(blocksize=65536, dtype="float64", always_2d=True):
            require(np.isfinite(block).all(), f"muestras no finitas: {path.name}")
            count += len(block)
        require(count == mix["frames"], f"WAV truncado: {path.name}")


def verify_output(output, returncode, config, config_sha, case_files, review_sha):
    require(returncode in (0, 2), f"fallo del CLI C1: código {returncode}")
    files = content(inventory(output))
    require(isinstance(files.get(Path("report.json")), str), "falta report.json")
    raw = (output / "report.json").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == files[Path("report.json")],
            "report.json cambió durante la lectura")
    report = json.loads(raw)
    require(report["configuration_sha256"] == config_sha, "configuración del informe incorrecta")
    require(report["validation"]["C7"] == "NOT_EXECUTED", "estado C7 inesperado")
    mix = report["mix_original"]
    if mix is not None:
        require(mix["file_path"] == config["mix_original"]["file_path"]
                and referenced_hash(case_files, mix["file_path"]) == mix["sha256"],
                "el Mix del informe no corresponde a la copia")
    branches = report["branches"]
    require(set(branches) == set(BRANCHES), "el informe no contiene exactamente ambas ramas")
    for branch, state in branches.items():
        if "manifest_sha256" in state:
            descriptor = config[f"branch_{branch}"]["manifest"]
            require(referenced_hash(case_files, descriptor["file_path"]) == state["manifest_sha256"],
                    f"manifiesto incorrecto: {branch}")
        for item in state.get("inputs", []):
            require(referenced_hash(case_files, item["file_path"]) == item["audio"]["sha256"]
                    and mix is not None and item["provenance"]["mix_sha256"] == mix["sha256"]
                    and item["provenance"]["operational_review"]["registry_sha256"] == review_sha,
                    f"identidad de guía o revisión incorrecta: {branch}")
    expected = {Path("."), Path("report.json")}
    completed = 0
    for branch, name in BRANCHES.items():
        state = branches[branch]
        require(state["status"] in ("PASS_LIMITED", "BLOCKED"), f"estado inesperado: {branch}")
        if state["status"] == "BLOCKED":
            require(not any(key in state for key in ("output", "output_sha256", "exported_variant")),
                    f"rama bloqueada declara salida: {branch}")
            continue
        require(mix is not None and report["profile"] == "core4"
                and report["requested_variant"] == config["variant"]
                and state["variant"] == state["exported_variant"] == config["variant"]
                and len(state["inputs"]) == 4 and "manifest_sha256" in state,
                f"identidad Core-4 o variante no verificable: {branch}")
        require(state["output"] == name and files.get(Path(name)) == state["output_sha256"],
                f"SHA-256 de salida incorrecto: {branch}")
        verify_wav(output / name, mix)
        expected.add(Path(name))
        completed += 1
    require(set(files) == expected, "artefactos inesperados o incompletos")
    require((returncode, report["status"]) == ((0, "PASS_LIMITED") if completed == 2 else (2, "BLOCKED")),
            "código, estado global y ramas incoherentes")
    require(content(inventory(output)) == files, "resultados modificados durante la verificación")
    return files


def adapt(config_path, registry_path, name, home):
    """Ejecuta el CLI real. home es privado y lo selecciona el lanzador."""
    require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", name),
            "el destino debe ser un nombre simple dentro del área privada")
    case, review = config_path.parent.resolve(strict=True), registry_path.parent.resolve(strict=True)
    root_path = home / ".c1-core4"
    require(disjoint(case, review) and disjoint(root_path, case) and disjoint(root_path, review),
            "caso, revisión y área privada deben estar separados")
    with private_area(home) as (root, fd):
        destination = root / name
        require(not os.path.lexists(destination), "el destino ya existe")
        with tempfile.TemporaryDirectory(prefix=".staging-", dir=root) as temp:
            stage = Path(temp)
            case_copy, review_copy = stage / "caso", stage / "revision"
            copied = snapshot(case, case_copy)
            trusted = snapshot(review, review_copy)
            cf, rf = content(copied), content(trusted)
            config = case_copy / config_path.name
            registry = review_copy / registry_path.name
            config_sha = referenced_hash(cf, config.name)
            review_sha = referenced_hash(rf, registry.name)
            raw = config.read_bytes()
            require(hashlib.sha256(raw).hexdigest() == config_sha, "la configuración copiada cambió")
            spec = json.loads(raw)
            require(spec.get("profile") == "core4" and spec.get("variant") in ("avg_wave", "projected_real"),
                    "se exige Core-4 con variante nativa explícita")
            require(inventory(case_copy) == copied and inventory(review_copy) == trusted,
                    "la copia cambió antes del CLI")
            output = stage / "salida"
            result = subprocess.run([sys.executable, "-I", "-B", str(NATIVE), str(config), str(output),
                                     "--trusted-review-path", str(registry)], cwd=stage, check=False)
            artifacts = verify_output(output, result.returncode, spec, config_sha, cf, review_sha)
            require(inventory(case_copy) == copied and inventory(review_copy) == trusted,
                    "la copia cambió durante la ejecución del CLI")
            with (output / "integridad_adapter.json").open("x", encoding="utf-8") as stream:
                json.dump({
                    "aislamiento_mismo_uid": False,
                    "c1_exit_code": result.returncode,
                    "case_sha256": {str(p): h for p, h in cf.items() if h is not None},
                    "review_sha256": {str(p): h for p, h in rf.items() if h is not None},
                    "output_sha256": {str(p): h for p, h in artifacts.items() if h is not None},
                }, stream, indent=2, sort_keys=True)
                stream.write("\n")
            require(os.path.samestat(root.lstat(), os.fstat(fd)), "el área privada cambió")
            stage_fd = os.open(stage, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                publish(stage_fd, output.name, fd, name)
            finally:
                os.close(stage_fd)
            return result.returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("registro_externo", type=Path)
    parser.add_argument("nombre_resultado")
    args = parser.parse_args()
    try:
        home = Path.home().resolve(strict=True)
        require(re.fullmatch(r"/data/(?:data|user/[0-9]+)/com\.termux/files/home", str(home)) is not None,
                "use el HOME privado de la instalación oficial de Termux")
        return adapt(args.config, args.registro_externo, args.nombre_resultado, home)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, sf.LibsndfileError) as exc:
        print(f"Adaptador C1: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
