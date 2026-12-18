#!/usr/bin/env python3
"""CodeRabbit: diagnóstico C4/C5/C6; no acepta entradas de audio del usuario."""

import argparse
import ctypes
import errno
import hashlib
import importlib
import json
import os
from pathlib import Path
import platform
import stat
import struct
import subprocess
import sys
import tarfile
import tempfile

COMMIT = "440fd829aa7d042d3de3df5d048a8b24c6631f04"
TREE = "1a07e057d1ac53b50cd585980d0fd63b1d02a7af"
SOURCE_PATHS = ("experimentos", "auditorias/validacion_c1/sintetico.py")
PROFILE = {"numpy": "2.5.5", "soundfile": "0.14.0", "gmpy2": "2.2.2"}


class Blocked(Exception):
    """Precondición no disponible."""


def expect(condition, detail):
    if not condition:
        raise ValueError(detail)


def ready(condition, detail):
    if not condition:
        raise Blocked(detail)


def owned_directory(path, mask):
    st = path.lstat()
    ready(stat.S_ISDIR(st.st_mode) and st.st_uid == os.getuid() and not st.st_mode & mask,
          "directorio no privado o de otro propietario")
    return format(stat.S_IMODE(st.st_mode), "04o")


def command(args, cwd=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.check_output(args, cwd=cwd, env=env, stderr=subprocess.PIPE, timeout=25)


def system_property(name):
    try:
        return command(["/system/bin/getprop", name]).decode().strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def device(host_check):
    home = Path.home().resolve(strict=True)
    if host_check:
        ready(sys.platform == "linux" and not Path("/system/bin/getprop").exists(),
              "--host-check solo se admite en Linux fuera de Android")
        owned_directory(home, 0o022)
        return home, {"machine": platform.machine(), "python": platform.python_version()}
    prefix = Path(os.environ.get("PREFIX", "/")).resolve()
    private = {Path("/data/data/com.termux/files").resolve(),
               Path("/data/user/0/com.termux/files").resolve()}
    ready(home.parent in private and home.name == "home" and prefix == home.parent / "usr",
          "se requiere HOME y PREFIX privados de Termux com.termux")
    ready(os.getuid() != 0, "ejecutar como usuario de la aplicación, nunca como root")
    ready(platform.machine() in {"aarch64", "arm64"} and struct.calcsize("P") == 8
          and "arm64-v8a" in system_property("ro.product.cpu.abilist").split(","),
          "se requiere kernel ARM64, Python de 64 bits y ABI arm64-v8a")
    ready(system_property("ro.build.version.sdk") == "36", "perfil objetivo: Android API 36")
    owned_directory(home, 0o022)
    return home, {"machine": platform.machine(), "abi": "arm64-v8a", "sdk": "36",
                  "model": system_property("ro.product.model"), "python": platform.python_version()}


def library(name, root):
    try:
        module = importlib.import_module(name)
    except (ImportError, OSError) as exc:
        raise Blocked(f"{name}: no se pudo cargar: {exc}") from exc
    versions = {"version": module.__version__, "referencia": PROFILE[name]}
    if name == "numpy":
        np = module
        fft = np.fft.rfft(np.array([1.0, 0.0, 0.0, 0.0]))
        expect(np.array_equal(fft, [1, 1, 1]), "FFT conocida incorrecta")
        expect(np.allclose(np.linalg.solve([[2, 0], [0, 4]], [2, 8]), [1, 2]),
               "álgebra lineal incorrecta")
    elif name == "soundfile":
        versions["libsndfile"] = module.__libsndfile_version__
        for subtype in ("PCM_16", "FLOAT", "DOUBLE"):
            wav = root / f"sonda-{subtype}.wav"
            # Solo cuatro muestras fabricadas; no se invoca ningún motor.
            module.write(str(wav), [[0.25, -0.5], [0.0, 0.125]], 8000, subtype=subtype)
            samples, rate = module.read(str(wav), dtype="float64", always_2d=True)
            expect(samples.tolist() == [[0.25, -0.5], [0.0, 0.125]] and rate == 8000
                   and module.info(str(wav)).subtype == subtype, "roundtrip WAV incorrecto")
    else:
        mp = module
        versions["mpfr"] = mp.mpfr_version()
        versions["gmp"] = mp.mp_version()
        with mp.context(precision=53, round=mp.RoundDown):
            lo = mp.sqrt(mp.mpfr(2))
        with mp.context(precision=53, round=mp.RoundUp):
            hi = mp.sqrt(mp.mpfr(2))
        with mp.context(precision=120):
            expect(lo < mp.sqrt(mp.mpfr(2)) < hi, "MPFR no distingue redondeo dirigido")
    return versions


def export_candidate(repo, root):
    from shutil import which

    ready(which("git") is not None, "Git no está disponible")
    ready(command(["git", "rev-parse", f"{COMMIT}^{{tree}}"], repo).decode().strip() == TREE,
          "el checkout no contiene el árbol fijado")
    archive = root / "candidate.tar"
    archive.write_bytes(command(["git", "archive", "--format=tar", COMMIT, *SOURCE_PATHS], repo))
    candidate = root / "candidate"
    candidate.mkdir(mode=0o700)
    with tarfile.open(archive) as tar:
        expect(all(m.isfile() or m.isdir() for m in tar.getmembers()), "objeto Git no admitido")
        tar.extractall(candidate, filter="data")
    listing = command(["git", "ls-tree", "-r", "-z", COMMIT, "--", *SOURCE_PATHS], repo)
    expected = {}
    for entry in listing.split(b"\0"):
        if entry:
            meta, name = entry.split(b"\t", 1)
            _, kind, digest = meta.split()
            expect(kind == b"blob", "objeto distinto de un blob")
            expected[os.fsdecode(name)] = digest.decode()
    actual = {}
    for file in candidate.rglob("*"):
        if file.is_file():
            data = file.read_bytes()
            blob = f"blob {len(data)}\0".encode() + data
            actual[file.relative_to(candidate).as_posix()] = hashlib.sha1(blob, usedforsecurity=False).hexdigest()
    expect(actual == expected, "los archivos exportados no coinciden con el árbol fijado")
    return candidate


def publisher(root, promote):
    with tempfile.TemporaryDirectory(prefix=".staging-", dir=root) as path:
        stage = Path(path)
        (stage / "marca").write_bytes(b"nuevo")
        dest = root / "publicado"
        expect(not dest.exists(), "staging visible antes de publicar")
        promote(stage, dest)
        expect(not stage.exists() and (dest / "marca").read_bytes() == b"nuevo", "promoción incompleta")
    for key in ("vacio", "ocupado"):
        dest = root / key
        dest.mkdir()
        if key == "ocupado":
            (dest / "marca").write_bytes(b"original")
        identity = dest.stat().st_ino
        with tempfile.TemporaryDirectory(prefix=".staging-", dir=root) as path:
            stage = Path(path)
            (stage / "marca").write_bytes(b"colision")
            try:
                promote(stage, dest)
            except OSError as exc:
                expect(exc.errno == errno.EEXIST, f"colisión sin EEXIST: {exc.errno}")
            else:
                raise ValueError("el destino existente fue reemplazado")
            expect((stage / "marca").read_bytes() == b"colision", "staging alterado en colisión")
            expect(dest.stat().st_ino == identity, "destino reemplazado")
            if key == "ocupado":
                expect((dest / "marca").read_bytes() == b"original", "destino alterado")
            else:
                expect(not list(dest.iterdir()), "destino vacío alterado")
    class InducedFailure(Exception):
        pass

    aborted = root / "abortado"
    try:
        with tempfile.TemporaryDirectory(prefix=".staging-", dir=root) as path:
            (Path(path) / "parcial").write_bytes(b"incompleto")
            raise InducedFailure
    except InducedFailure:
        pass
    expect(not aborted.exists() and not list(root.glob(".staging-*")), "fuga de staging o de salida")
    return "promoción, colisiones vacía/ocupada y limpieza verificadas"


def publications(root, candidate, check):
    sys.path.insert(0, str(candidate))
    from experimentos.consenso_1.adaptador_termux import publish
    from experimentos.consenso_5.sintesis import _publish, link_report as publish_report
    from experimentos.integracion_c1_c6.consensos import _private_output_parent
    from experimentos.integracion_c1_c6.revisados import run_reviewed

    def native(which):
        ready(hasattr(ctypes.CDLL(None), "renameat2"), "libc no expone renameat2")
        here = root / which
        here.mkdir(mode=0o700)
        fd = os.open(here, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            def promote(src, dst):
                try:
                    if which == "c5":
                        _publish(src, dst)
                    else:
                        publish(fd, src.name, fd, dst.name)
                except OSError as exc:
                    if exc.errno in {errno.ENOSYS, errno.EOPNOTSUPP, errno.EINVAL,
                                     errno.EPERM, errno.EACCES, errno.EXDEV}:
                        raise Blocked(f"renameat2 no disponible en este entorno: {exc}") from exc
                    raise
            return publisher(here, promote)
        finally:
            os.close(fd)

    def permissions():
        here = root / "permisos"
        here.mkdir(mode=0o700)
        target, fd = _private_output_parent(here / "nuevo")
        os.close(fd)
        expect(target == here / "nuevo" and not target.exists(), "preflight creó destino")
        permissive = root / "permisivo"
        permissive.mkdir()
        permissive.chmod(0o755)
        alias = root / "alias"
        alias.symlink_to(here)
        for dest, inputs in ((permissive / "nuevo", ()), (alias / "nuevo", ()),
                             (here / "nuevo", (here,))):
            try:
                _, fd = _private_output_parent(dest, *inputs)
            except ValueError:
                continue
            os.close(fd)
            raise ValueError("preflight aceptó permisos, enlace o solapamiento inválidos")
        try:
            run_reviewed("c6", manifest=here / "inexistente", configuration=here / "inexistente",
                         trusted_review=here / "inexistente", destination=here / "h3")
        except ValueError as exc:
            expect(str(exc) == "reviewed_requires_c4_or_explicit_experimental_h3",
                   "C6 no rechazó por ausencia de H3 explícito")
        else:
            raise ValueError("C6 aceptó sin variante H3")
        expect(not (here / "h3").exists(), "C6 dejó destino al rechazar")
        return "0700, rechazo de 0755, enlaces, solapamiento y C6 sin H3"

    def link_report():
        original = root / "informe-original"
        original.write_bytes(b"diagnostico")
        target = root / "informe-publicado"
        another = root / "informe-distinto"
        another.write_bytes(b"distinto")
        identity = original.stat()
        try:
            backend = publish_report(original, target)
        except OSError as exc:
            expect(not os.path.lexists(target), "destino inesperado tras fallo de enlace")
            raise Blocked(f"enlace duro para informe C5 no disponible: {exc}") from exc
        try:
            publish_report(another, target)
        except FileExistsError:
            for path in (original, target):
                info = path.lstat()
                expect(stat.S_ISREG(info.st_mode) and os.path.samestat(identity, info)
                       and path.read_bytes() == b"diagnostico", "informe existente alterado")
            expect(another.read_bytes() == b"distinto", "segundo origen alterado")
        else:
            raise ValueError("informe existente reemplazado")
        return {"backend": backend, "collision": "EEXIST", "same_inode": True}

    check("permisos", permissions)
    check("renameat2_c4_c6", lambda: native("c4-c6"))
    check("renameat2_c5", lambda: native("c5"))
    check("enlace_informe_c5", link_report)


def synthetic(root, candidate):
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
    env.update(TMPDIR=str(root), PYTHONPATH=os.pathsep.join(
        str(candidate / name) for name in (".", "experimentos/consenso_1",
        "experimentos/consenso_1/tests", "experimentos/integracion_c1_c6/tests")))
    result = subprocess.run([sys.executable, "-B", "-s", "-m", "unittest", "-v",
        "experimentos.integracion_c1_c6.tests.test_cierre_c456"], cwd=candidate, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=180, check=False)
    if result.returncode:
        raise ValueError(result.stdout)
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path, help="clon que contiene el candidato")
    parser.add_argument("--synthetic", action="store_true", help="ocho pruebas con fixtures artificiales")
    parser.add_argument("--host-check", action="store_true", help="solo sandbox Linux; nunca PASS Android")
    args = parser.parse_args()
    checks = {}
    sys.dont_write_bytecode = True
    os.umask(0o077)

    def check(name, func):
        try:
            details = func()
        except (Blocked, subprocess.SubprocessError, ImportError) as exc:
            checks[name] = {"status": "BLOCKED", "details": str(exc)}
        except Exception as exc:
            checks[name] = {"status": "FAIL", "details": str(exc)}
        else:
            checks[name] = {"status": "PASS", "details": details}
            return details

    def platform_check():
        ready(sys.version_info >= (3, 12), "se requiere Python >= 3.12 para extracción filtrada")
        ready(sys.flags.isolated, "invocar el diagnóstico con python -I -B")
        return device(args.host_check)

    platform_data = check("plataforma", platform_check)
    if platform_data:
        home, platform_details = platform_data
        checks["plataforma"]["details"] = platform_details
        if args.host_check:
            checks["plataforma"]["status"] = "BLOCKED"
            checks["plataforma"]["details"]["reason"] = "ejecución en Linux; Android no comprobado"

        def workspace():
            repo = args.repo.resolve(strict=True)
            ready(args.host_check or repo.is_relative_to(home), "el clon debe estar bajo HOME privado")
            with tempfile.TemporaryDirectory(prefix="c456-sonda-", dir=home) as path:
                root = Path(path)
                owned_directory(root, 0o077)
                for name in PROFILE:
                    check(name, lambda name=name: library(name, root))
                candidate = check("candidato", lambda: export_candidate(repo, root))
                if candidate:
                    checks["candidato"]["details"] = {"commit": COMMIT, "tree": TREE}
                if candidate and all(checks[k]["status"] == "PASS" for k in PROFILE):
                    check("carga_publicadores", lambda: publications(root, candidate, check))
                if args.synthetic and all(checks.get(k, {}).get("status") == "PASS" for k in (
                        "carga_publicadores", "permisos", "renameat2_c4_c6", "renameat2_c5", "enlace_informe_c5")):
                    check("integracion_sintetica", lambda: synthetic(root, candidate))
            expect(not root.exists(), "el directorio efímero sigue presente")
            return "staging privado eliminado"

        check("staging_privado", workspace)
    for name in (*PROFILE, "candidato", "staging_privado", "carga_publicadores", "permisos",
                 "renameat2_c4_c6", "renameat2_c5", "enlace_informe_c5", "integracion_sintetica"):
        checks.setdefault(name, {"status": "BLOCKED", "details": "precondición o fase pendiente"})
    statuses = {item["status"] for item in checks.values()}
    status = "FAIL" if "FAIL" in statuses else "BLOCKED" if "BLOCKED" in statuses else "PASS"
    print(json.dumps({"status": status, "alcance": "diagnostico_tecnico", "checks": checks},
                     ensure_ascii=False, indent=2))
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2}[status]


if __name__ == "__main__":
    sys.exit(main())
