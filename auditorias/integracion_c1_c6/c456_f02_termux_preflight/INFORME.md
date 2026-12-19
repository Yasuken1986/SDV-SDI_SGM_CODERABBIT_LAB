<!-- coderabbit-ai-generated:v1 -->

# F‑02 · Paquete de preflight Android/Termux

**Estado de entrega:** listo para revisión de Cris. Preflight Android/Termux, pruebas sintéticas nuevas, audio real, MVSEP y C7: `NOT_EXECUTED`.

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

Termux oficial (`com.termux`), Python 3 con biblioteca estándar y operaciones relativas a descriptores, libc con símbolo `renameat2` y un kernel/montaje que acepte `RENAME_NOREPLACE` para archivos regulares en el HOME privado. No requiere NumPy, SoundFile, gmpy2, almacenamiento compartido ni permisos extra. Git y GNU coreutils (`sha256sum`, `cmp`, `sed`) se usan para obtener y auditar el paquete. El comportamiento del dispositivo está por comprobar.

## Auditoría y ejecución

Clonar una copia nueva bajo el HOME privado de Termux. Estos comandos solo descargan y verifican; **no ejecutan el preflight**:

```sh
cd "$HOME"
git clone --single-branch --branch coderabbit/c456-f02-termux-preflight/a1252bd4 \
  https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB.git c456-f02-auditoria
cd c456-f02-auditoria
base=5633ffbea8ed20a992a0db51ad44d451dea225d9
tree=864b16cc21221a5ce5fe5b966b4b8b4f6024c615
test "$(git rev-parse HEAD^)" = "$base" && test "$(git rev-parse "${base}^{tree}")" = "$tree"
git diff --name-status "$base" HEAD
cd auditorias/integracion_c1_c6/c456_f02_termux_preflight
sha256sum -c SHA256SUMS
git show "$base:experimentos/integracion_c1_c6/publicacion.py" |
  cmp - vendor/experimentos/integracion_c1_c6/publicacion.py
git show "$base:experimentos/consenso_1/adaptador_termux.py" |
  sed -n '5p;9p;23,26p;105,118p' |
  cmp - vendor/experimentos/consenso_1/adaptador_termux.py
```

Detenerse si alguna comprobación falla o si HEAD no coincide con el commit del paquete comunicado para auditoría. **Solo tras la revisión de Cris y la autorización posterior**, ejecutar desde esa carpeta:

```sh
python -I -B preflight.py
rc=$?
printf 'exit=%s\n' "$rc"
```

Compartir el JSON y el código de salida. `0/PASS` exige todas las etapas, incluido `EEXIST` y la limpieza. `1/FAIL` indica una garantía incumplida. `2/BLOCKED` indica que el entorno o una operación no pudo verificarse; las etapas no alcanzadas permanecen `NOT_EXECUTED`. No ejecutar la suite sintética a continuación.

## Verificación previa a la entrega

Se verificaron la identidad del padre y árbol, la comparación de fuentes, los hashes, la sintaxis Python sin importar ni ejecutar módulos, y el alcance del diff. El manifiesto cubre todos los archivos del paquete salvo a sí mismo; Git fija también el contenido del manifiesto.
