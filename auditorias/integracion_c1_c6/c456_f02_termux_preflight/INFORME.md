<!-- coderabbit-ai-generated:v1 -->

# F‑02 · Paquete de preflight Android/Termux

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:1e55003f9ef2d4c921bd94be1be146cab80260fe8284c62b56a1245f5587e43b -->

**Resultado posterior:** Will comunicó un `PASS` en el Poco X6 Pro. El [registro de cierre y pendientes C456](CIERRE_F02_TERMUX_Y_PENDIENTES_C456.md) identifica la evidencia aportada y qué rutas siguen sin validarse en el dispositivo.

**Estado de la entrega original:** listo para revisión de Cris. En esa entrega, el preflight Android/Termux, las pruebas sintéticas nuevas, el audio real, MVSEP y C7 estaban `NOT_EXECUTED`.

<!-- /coderabbit-ai-generated:v1 -->

## Referencia y alcance

- Repositorio: `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`.
- Commit exacto y padre directo del paquete: `5633ffbea8ed20a992a0db51ad44d451dea225d9`.
- Árbol de ese commit: `864b16cc21221a5ce5fe5b966b4b8b4f6024c615`.
- Rama de origen: `coderabbit/c456-f02-f04/a1252bd4`. Rama del paquete: `coderabbit/c456-f02-termux-preflight/a1252bd4`.
- `vendor/.../publicacion.py` es una copia byte a byte del blob del candidato. El archivo del adaptador en `vendor/` contiene un extracto literal de las importaciones necesarias y las definiciones `Rejected` y `publish`. Se excluye el resto del adaptador para que el paquete no arrastre su CLI ni dependencias de audio. No se ha cambiado ningún archivo de producción.

## Qué comprueba

1. Comprueba el directorio privado de la app oficial `com.termux`, su propietario y las operaciones de Python relativas a descriptores. Crea un único directorio temporal privado directamente bajo ese HOME y abre su descriptor con `O_DIRECTORY | O_NOFOLLOW`.
2. Valida el directorio con `verify_parent()` y llama a `failure_report()` con un JSON artificial. El publicador real escribe, relee y promueve su propio temporal relativo al descriptor, con `renameat2(RENAME_NOREPLACE)`. El preflight verifica bytes, tamaño, dispositivo, inode y SHA‑256.
3. Intenta publicar un JSON distinto sobre el mismo nombre. Exige `EEXIST` y vuelve a verificar los bytes, tamaño, dispositivo, inode y hash del informe previo. Comprueba que no quedaron temporales del publicador tras el éxito ni la colisión. Al salir, comprueba que se eliminó su propio directorio temporal.
4. Emite un JSON breve en stdout con el estado por etapa y, si procede, la excepción y el errno. No instala paquetes ni escribe un informe fuera de su directorio temporal.

No acepta rutas ni argumentos, no usa almacenamiento compartido, no toca entradas o destinos de producción, no abre WAV, no llama a síntesis ni ejecuta las ocho pruebas. Tampoco ofrece un mecanismo alternativo de publicación. No mide durabilidad frente a pérdida de energía, carreras concurrentes, publicación WAV ni integración completa de C456.

## Requisitos en el Poco X6 Pro

Termux oficial (`com.termux`), Python 3 con biblioteca estándar y operaciones relativas a descriptores, libc con símbolo `renameat2` y un kernel/montaje que acepte `RENAME_NOREPLACE` para archivos regulares en el HOME privado. No requiere NumPy, SoundFile, gmpy2, almacenamiento compartido ni permisos extra. Git y GNU coreutils (`sha256sum`, `cmp`, `sed`) se usan para obtener y auditar el paquete.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4e2c2c7ca2ed4e6644c338c3deebe169dc98d383dd10b9e5804db53b6eeae4cf -->

## Auditoría y ejecución

El informe actualizado está publicado en un commit posterior. Los bloques siguientes descargan y ejecutan **exclusivamente el paquete original** `f594663f96ffa6c82edf95aee95ebc77691dde72`. Su `SHA256SUMS` verifica los cuatro archivos de ese commit, incluido su informe original; no verifica el texto de este informe actualizado. El manifiesto original permanece intacto.

### Bloque A — Descargar y verificar

Pega el bloque completo en Bash de Termux. Crea una copia nueva bajo el HOME privado; si la carpeta ya existe o cualquier comprobación falla, se detiene y muestra un error. Esta fase no ejecuta el preflight.

```bash
(
  set -Eeuo pipefail
  trap 'printf "\nERROR: descarga o verificación fallida. No ejecutes el bloque B.\n" >&2' ERR
  cd "$HOME"
  git clone --no-checkout --single-branch \
    --branch coderabbit/c456-f02-termux-preflight/a1252bd4 \
    https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB.git c456-f02-auditoria
  cd c456-f02-auditoria
  paquete=f594663f96ffa6c82edf95aee95ebc77691dde72
  base=5633ffbea8ed20a992a0db51ad44d451dea225d9
  tree=864b16cc21221a5ce5fe5b966b4b8b4f6024c615
  git checkout --detach "$paquete"
  if [ "$(git rev-parse --verify HEAD)" != "$paquete" ]; then
    printf 'ERROR: HEAD no coincide con el paquete autorizado.\n' >&2
    exit 1
  fi
  if [ "$(git rev-parse --verify HEAD^)" != "$base" ]; then
    printf 'ERROR: el padre directo no coincide con la base C456.\n' >&2
    exit 1
  fi
  if [ "$(git rev-parse --verify "${base}^{tree}")" != "$tree" ]; then
    printf 'ERROR: el árbol de la base C456 no coincide.\n' >&2
    exit 1
  fi
  cd auditorias/integracion_c1_c6/c456_f02_termux_preflight
  printf '%s  %s\n' d02a271e478135105d785c72b35b6c362eaa4d17634fff3fc75f6c5e990377cc SHA256SUMS | sha256sum -c -
  sha256sum -c SHA256SUMS
  git show "$base:experimentos/integracion_c1_c6/publicacion.py" |
    cmp - vendor/experimentos/integracion_c1_c6/publicacion.py
  git show "$base:experimentos/consenso_1/adaptador_termux.py" |
    sed -n '5p;9p;23,26p;105,118p' |
    cmp - vendor/experimentos/consenso_1/adaptador_termux.py
  printf '\nVerificación completada. El preflight NO se ha ejecutado.\n'
)
```

### Bloque B — Ejecutar solo tras autorización

**Esperar la revisión de Cris y la autorización final de Cris y Will.** Si el bloque A terminó con error, no ejecutar este bloque. Desde cualquier directorio de Termux, pega:

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4f6789f195a262b82991ea350e77a850101f41a42d1ea6b9f25103357b2439b1 -->

```bash
(
  cd "$HOME/c456-f02-auditoria/auditorias/integracion_c1_c6/c456_f02_termux_preflight" || exit 2
  if [ "$(git rev-parse --verify HEAD)" != f594663f96ffa6c82edf95aee95ebc77691dde72 ]; then
    printf 'ERROR: HEAD no coincide con el paquete autorizado.\n' >&2
    exit 2
  fi
  printf '%s  %s\n' d02a271e478135105d785c72b35b6c362eaa4d17634fff3fc75f6c5e990377cc SHA256SUMS | sha256sum -c - || exit 2
  sha256sum -c SHA256SUMS || exit 2
  python -I -B -c 'import runpy,sys; sys.path.insert(0,"vendor"); runpy.run_path("preflight.py",run_name="__main__")'
  rc=$?
  printf 'exit=%s\n' "$rc"
  exit "$rc"
)
```

<!-- /coderabbit-ai-generated:v1 -->

Compartir el JSON y el código de salida. `0/PASS` exige todas las etapas, incluido `EEXIST` y la limpieza. `1/FAIL` indica una garantía incumplida. `2/BLOCKED` indica que el entorno o una operación no pudo verificarse; las etapas no alcanzadas permanecen `NOT_EXECUTED`. No ejecutar la suite sintética a continuación.



<!-- /coderabbit-ai-generated:v1 -->

## Verificación previa a la entrega

En la entrega original `f594663` se verificaron la identidad del padre y árbol, la comparación de fuentes, los hashes, la sintaxis Python sin importar ni ejecutar módulos, y el alcance del diff. El manifiesto de esa entrega cubre todos sus archivos salvo a sí mismo; los comandos anteriores verifican también el SHA-256 del propio manifiesto.
