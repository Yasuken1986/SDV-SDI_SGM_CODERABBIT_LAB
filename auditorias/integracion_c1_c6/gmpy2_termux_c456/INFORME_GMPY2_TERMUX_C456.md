<!-- coderabbit-ai-generated:v1 -->

# gmpy2 2.2.2 en Termux ARM64: diagnóstico y propuesta para Cris

**Dictamen: vía de compilación nativa viable en principio; validación en el Poco aún BLOCKED.** No se encontró un paquete binario para gmpy2 2.2.2 en los índices inspeccionados. Se propone compilar la distribución fuente oficial con el Clang de Termux, enlazando GMP, MPFR y MPC nativos y usando el mismo Python 3.14.6 del diagnóstico. La compilación, la carga y las sondas en Android no se han ejecutado. Si el gestor exige cambiar el intérprete u otros paquetes instalados, no ejecutar esa transacción; el perfil solicitado sigue bloqueado hasta que Cris revise una alternativa.

## Por qué se bloqueó

El Poco comunicó plataforma, NumPy 2.5.4, SoundFile 0.14.0/libsndfile 1.2.2, candidato y staging como PASS. `No module named 'gmpy2'` indica que el intérprete de la ejecución no encontró el módulo; no demuestra una incompatibilidad de ABI. El [pin del candidato `4f6b69d`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/4f6b69d726342af25b43a6e0e6af88b60b71cab7/experimentos/consenso_5/requirements-certificacion.txt) exige **2.2.2**. El [certificador C5](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/4f6b69d726342af25b43a6e0e6af88b60b71cab7/experimentos/consenso_5/certificador.py) usa GMP para racionales y MPFR para intervalos con redondeo hacia arriba y abajo (`sqrt`, `log`, `exp`) y redondeo al más cercano en la conversión final. MPC es dependencia del enlace de gmpy2 aunque C5 no necesite sus operaciones complejas. Sustituir esta ruta por float, omitir gmpy2 o tocar el pin cambiaría la verificación.

El [diagnóstico publicado `24a6327`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/24a63277cdcfad250e187f2f282a84d3f71602b3/auditorias/integracion_c1_c6/validacion_android_termux_c456/diagnostico_android_termux_c456.py) importa gmpy2, registra versiones, comprueba que las dos raíces de 2 con redondeo dirigido encierran el resultado de mayor precisión y condiciona a las dependencias la carga de los publicadores. Por eso la falta del módulo bloqueó también fases posteriores. Una importación por sí sola no basta para aprobar la recuperación.

## Evidencia consultada el 18 de diciembre de 2026

| Punto | Resultado |
| --- | --- |
| CPython 3.14 | [PyPI 2.2.2](https://pypi.org/project/gmpy2/2.2.2/#files) publica ruedas `cp314` para otros sistemas y un sdist; el `pyproject.toml` del sdist declara CPython 3.14 y `setuptools>=61`. Confirma soporte de la serie; no certifica el binario sobre CPython 3.14.6 en Bionic. |
| ABI | En el [inventario JSON de PyPI](https://pypi.org/pypi/gmpy2/2.2.2/json) no hay ruedas Android para 2.2.2. Las ruedas Linux AArch64 son `manylinux` o `musllinux`. Bionic es una libc distinta; CPU y etiqueta `cp314` no bastan. Véase [PEP 738](https://peps.python.org/pep-0738/#packaging). No renombrar ruedas, forzar etiquetas ni reutilizar una compilación de proot/glibc. |
| Paquete nativo | Sin nombres gmpy2 en [Termux Main AArch64](https://packages.termux.dev/apt/termux-main/dists/stable/main/binary-aarch64/Packages.gz) ni en los seis componentes AArch64 publicados en [TUR](https://tur.kcubeterm.com/dists/tur-packages/InRelease). El [índice Python de TUR para ese nombre](https://termux-user-repository.github.io/pypi/gmpy2/) devolvió 404. También se buscaron recetas en [Termux `7bff2ed`](https://github.com/termux/termux-packages/tree/7bff2ed716d71d3add7b56c0cc91be517afaeb32) y [TUR `73bf9f7`](https://github.com/termux-user-repository/tur/tree/73bf9f70f35542938b8c4ddc6d94559394b2cbe9). Es una observación de estas fuentes, no de todos los repositorios de terceros. |
| Bibliotecas nativas | Termux Main ofrecía `libgmp 6.3.0-2`, `libmpfr 4.2.2` y `libmpc 1.4.1`, más `clang 21.1.8-3`. Se descargaron, cotejaron y examinaron los tres .deb de biblioteca sin instalarlos: cada uno contiene su cabecera y su .so ELF64 AArch64 con nota Android. El sdist enlaza `mpc`, `mpfr`, `gmp` y `m`; sus cabeceras exigen MPFR ≥ 4.1.0 y MPC ≥ 1.2.1. Las versiones de Termux satisfacen esos mínimos, pero aún no se ha probado esta combinación compilando y cargando gmpy2 en Bionic. |
| Riesgo de actualización | El [Main consultado](https://packages.termux.dev/apt/termux-main/dists/stable/InRelease) ofrecía Python **3.14.10-3**, no el **3.14.6** del dispositivo. No hacer una actualización parcial ni mezclar paquetes de snapshots/repositorios. Mantener las cabeceras del propio 3.14.6 y usar `apt-get -s` antes de proponer cualquier transacción. |

Se comprobaron las firmas de los dos `InRelease` con `gpgv` y las claves de [Termux](https://github.com/termux/termux-packages/tree/7bff2ed716d71d3add7b56c0cc91be517afaeb32/packages/termux-keyring) y [TUR](https://github.com/termux/termux-packages/blob/7bff2ed716d71d3add7b56c0cc91be517afaeb32/packages/tur-repo/tur.gpg). Se cotejó el SHA-256 de cada índice con el manifiesto firmado. Identificador de índice Main AArch64: `9b3a914aec63ab54bb953fc4acd05375416d3d08c2185400e27f095031c6435b`. Sdist verificado: `d9b8c81e0f5e1a3cabf1ea8d154b29b5ef6e33b8f4e4c37b3da957b2dd6a3fa8`. Fuente de referencia adicional: [instalación de gmpy2](https://gmpy2.readthedocs.io/en/stable/install.html).

## Comandos propuestos, sujetos a revisión de Cris

Usar un único Bash de Termux nativo. Los bloques siguientes son una propuesta; **no se ejecutaron en el Poco ni autorizan instalar nada**.

### 1. Inventario y resolución, sin cambios

```bash


/system/bin/getprop ro.build.version.sdk
/system/bin/getprop ro.product.cpu.abilist

uname -m
printf 'PREFIX=%s\n' "$PREFIX"
command -v python
python -I -B -c 'import sys, sysconfig; print(sys.version, sys.executable, sysconfig.get_platform(), sysconfig.get_path("include"), sep="\n")'
python -I -m pip --version
dpkg-query -W python python-pip clang libgmp libmpfr libmpc
apt-cache policy python python-pip clang libgmp libmpfr libmpc python-gmpy2 gmpy2
apt-get -s --no-install-recommends install clang libgmp libmpfr libmpc
```

`dpkg-query` puede salir con error si un paquete no está instalado; eso forma parte del inventario. Si ya están presentes los prerrequisitos nativos y sus cabeceras, omitir la gestión APT. Si faltan, Cris debe revisar la simulación y autorizar **solo** los paquetes nuevos necesarios de la misma fuente confiable. Cualquier actualización, degradación, eliminación, dependencia irresuelta o ausencia de las cabeceras del Python 3.14.6 detiene esta receta. Si falta pip, someter su obtención al mismo criterio. Los paquetes Termux `libgmp`, `libmpfr` y `libmpc` ya incluyen cabeceras; no añadir nombres `-dev` de Debian. No se propone `pkg upgrade` ni instalar paquetes al azar para resolver errores de enlace.

### 2. Construcción local en espacio privado, solo tras autorización

Este bloque presupone que las herramientas y bibliotecas nativas anteriores están presentes. Fija el backend, limita los cambios al entorno privado y descarga únicamente los dos archivos con hash publicado. El entorno hereda NumPy y SoundFile ya probados.

```bash
set -euo pipefail
umask 077
test "$(uname -m)" = aarch64


test "$(/system/bin/getprop ro.build.version.sdk)" = 36

test "$(id -u)" -ne 0
test "$PREFIX" = /data/data/com.termux/files/usr
test "$(realpath "$HOME")" = "$(realpath "$PREFIX/../home")"
"$PREFIX/bin/python" -I -B -c 'import sys; assert sys.version_info[:3] == (3, 14, 6)'
include=$("$PREFIX/bin/python" -I -B -c 'import sysconfig; print(sysconfig.get_path("include"))')
test -r "$include/Python.h"
for lib in gmp mpfr mpc; do
  test -r "$PREFIX/include/$lib.h"
  test -r "$PREFIX/lib/lib$lib.so"
done
test -x "$PREFIX/bin/clang"
carpeta=$(mktemp -d "$HOME/c456-gmpy2.XXXXXXXX")
cd "$carpeta"
mkdir tmp wheels
export TMPDIR="$carpeta/tmp"

curl -fLSs https://files.pythonhosted.org/packages/fa/58/aff69026cd43a284b979d6be8104a82bd2378ca8f1aaa036508dbee7f1d9/gmpy2-2.2.2.tar.gz -o gmpy2-2.2.2.tar.gz
curl -fLSs https://files.pythonhosted.org/packages/a3/dc/17031897dae0efacfea57dfd3a82fdd2a2aeb58e0ff71b77b87e44edc772/setuptools-80.9.0-py3-none-any.whl -o setuptools-80.9.0-py3-none-any.whl
sha256sum -c <<'HASHES'
d9b8c81e0f5e1a3cabf1ea8d154b29b5ef6e33b8f4e4c37b3da957b2dd6a3fa8  gmpy2-2.2.2.tar.gz
062d34222ad13e0cc312a4c02d73f059e86a4acbfbdea8f8f76b28c99f306922  setuptools-80.9.0-py3-none-any.whl
HASHES

"$PREFIX/bin/python" -I -m venv --without-pip --system-site-packages venv


py="$carpeta/venv/bin/python"
"$py" -I -B -c 'import sys; from pathlib import Path; assert Path(sys.prefix).resolve() == Path("venv").resolve() and sys.prefix != sys.base_prefix'
"$py" -I -m pip --version

"$py" -I -m pip --isolated install --no-index --no-deps --no-cache-dir --ignore-installed ./setuptools-80.9.0-py3-none-any.whl
env -u CIBUILDWHEEL CC="$PREFIX/bin/clang" CPPFLAGS="-I$PREFIX/include" \
  CFLAGS="-I$PREFIX/include" LDFLAGS="-L$PREFIX/lib -Wl,-rpath,$PREFIX/lib" \
  "$py" -I -m pip --isolated wheel --no-index --no-deps --no-cache-dir --no-build-isolation \
    --wheel-dir "$carpeta/wheels" ./gmpy2-2.2.2.tar.gz 2>&1 | tee "$carpeta/compilacion.log"
set -- "$carpeta"/wheels/gmpy2-2.2.2-*.whl


test "$#" -eq 1
test -f "$1"

sha256sum "$1" > "$carpeta/rueda.sha256"
"$py" -I -m pip --isolated install --no-index --no-deps --no-cache-dir --ignore-installed "$1"
```

El único wheel descargado es setuptools puro Python (`py3-none-any`, [PyPI 80.9.0](https://pypi.org/project/setuptools/80.9.0/#files)); gmpy2 se construye localmente. Mantener el wheel resultante y su hash para el mismo entorno; no se promete identidad binaria entre compilaciones ni portabilidad del wheel a otro equipo o actualización de Termux. Registrar versiones del intérprete, compilador, pip, setuptools y los .deb, además del log. Si falla Clang o el enlazador, o el wheel se genera pero falla el cargador de Bionic (`dlopen`, `cannot locate symbol`), conservar el error y devolverlo a Cris. No cambiar el sdist ni forzar la instalación. Si se dispone de `readelf` o `llvm-readelf`, inspeccionar ELF64/AArch64 y NEEDED de la extensión y sus dependencias antes de promoverla; una referencia a `libc.so.6` o a símbolos GLIBC es motivo de rechazo.

### 3. Aceptación, con el mismo intérprete

```bash
"$py" -I -B - <<'PY'
import sys
from pathlib import Path
import gmpy2 as mp
import numpy as np
import soundfile as sf

assert mp.__version__ == "2.2.2"
assert Path(mp.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
with mp.context(precision=53, round=mp.RoundDown):
    lo = mp.sqrt(mp.mpfr(2))
with mp.context(precision=53, round=mp.RoundUp):
    hi = mp.sqrt(mp.mpfr(2))
with mp.context(precision=120):
    assert lo < mp.sqrt(mp.mpfr(2)) < hi
print(sys.version, sys.executable, mp.__file__)
print(mp.__version__, mp.mp_version(), mp.mpfr_version(), mp.mpc_version())
print(np.__version__, sf.__version__, sf.__libsndfile_version__)
PY
```

A continuación, solo tras conformidad de Cris, repetir el **preflight sin `--synthetic`** del [plan publicado](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/24a63277cdcfad250e187f2f282a84d3f71602b3/auditorias/integracion_c1_c6/validacion_android_termux_c456/PLAN_VALIDACION_ANDROID_TERMUX_C456.md), usando **`"$py" -I -B`** en lugar de `python -I -B`. Para resolver este bloqueo, gmpy2 debe marcar PASS y mostrar 2.2.2 y versiones nativas; conservar también los resultados de carga de publicadores y permisos. Si el único BLOCKED es `integracion_sintetica`, el preflight quedó disponible; no equivale a PASS de la integración ni autoriza audio real. Un desacuerdo numérico o cambios inesperados de NumPy/SoundFile requieren revisión antes de seguir.

La limpieza se limita a la carpeta exacta guardada en `$carpeta`, después de conservar log y hashes y comprobar que no queda un proceso activo. No tocar archivos del candidato, otras carpetas privadas ni bibliotecas del sistema con fines de limpieza.

## Alcance de la verificación

Se comprobó la procedencia del sdist, de setuptools y de los índices y paquetes nativos descritos. La sonda de importación y redondeo pasó en el entorno Linux existente (Python 3.14.4, gmpy2 2.2.2, MPFR 4.2.1, GMP 6.3.0, MPC 1.3.1); ese resultado no corresponde al Poco ni a una compilación con MPC 1.4.1 en Bionic. No se modificaron el candidato ni el diagnóstico. No se instaló ni actualizó nada en el dispositivo.
