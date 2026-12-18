<!-- coderabbit-ai-generated:v1 -->

# Diagnóstico operativo C1 Core-4 · Poco X6 Pro / Termux

**Alcance:** verificar dos capacidades del almacenamiento privado antes de implementar el adaptador. La [arquitectura](../ARQUITECTURA_ADAPTADORES_C1_C6_V0_1.md), la [adenda](../ADENDA_ARQUITECTURA_ADAPTADORES_C1_C6_V0_1_1.md) y el [informe de viabilidad](../VIABILIDAD_ANDROID_16_TERMUX_ADAPTADOR_C1_CORE4.md) corresponden a `58874a5f11f5990143d835566f71aaf63f9a277b`, `d07d327dee210e6b9fdf62882fb3cad7ebc2f767` y `e3516789bf2efa604789abf85107670e0f89b53f`. No se ejecuta C1 ni se leen WAV: todos los datos de la sonda son JSON y bytes ficticios generados en una carpeta nueva.

## Instalar y ejecutar

Desde una copia autenticada de LAB en Termux, con Git y Python 3.14.6 disponibles. La sonda solo usa la biblioteca estándar. Si falta la versión requerida, registrar el bloqueo: no actualizar el entorno para ocultar una discrepancia. Confirmar visualmente que el modelo y la versión HyperOS corresponden al teléfono de destino. El script registra el modelo informado por Android, el ID del build, API, arquitectura, Python y dispositivo de montaje; no verifica la versión comercial de HyperOS.

```sh
git fetch --no-tags origin refs/heads/coderabbit/diagnostico-termux-c1/a1252bd4
diag_dir=$(mktemp -d "$HOME/c1-diagnostico.XXXXXXXX")
git show FETCH_HEAD:auditorias/integracion_c1_c6/diagnostico_termux_c1/diagnostico.py > "$diag_dir/diagnostico.py"
printf '%s  %s\n' '5557398cf9c44f3bfae84091e90b3b6f46212442da89ef01cc0aa6316eaf6aa0' "$diag_dir/diagnostico.py" | sha256sum -c
# Solo si el SHA-256 anterior coincide:
python -I -B "$diag_dir/diagnostico.py" > "$diag_dir/resultado.json"
rc=$?
cat "$diag_dir/resultado.json"
printf 'Salida: %s; evidencia: %s\n' "$rc" "$diag_dir/resultado.json"
```

El modo normal exige API 36, aarch64, Python 3.14.6 y el HOME privado de la instalación oficial `com.termux`. Las instalaciones con otra ruta quedan bloqueadas por diseño. No admite una ruta de destino provista por el operador. Cada corrida crea una raíz propia bajo HOME; no se usa almacenamiento compartido. El modo `--lab-linux` usa Linux de laboratorio y no genera evidencia para Android.

## A · Identidad del expediente

Crea un original ficticio con dos raíces hermanas —caso y registro externo— y copia ambos conservando nombres, bytes y estructura. Registra SHA-256, dispositivo e inodo. Un proceso lector instrumentado recibe solo las rutas de la configuración y el registro de **la copia**; sigue sus referencias relativas y devuelve las identidades y los hashes obtenidos de los descriptores que realmente abrió. Se compara el conjunto completo de lecturas con el inventario inicial y se verifica al terminar que ambos árboles siguen intactos. Los controles negativos modifican el contenido y luego sustituyen el archivo por otro inodo con bytes idénticos, **solo en la copia ficticia**, después de la lectura normal.

- **Accidentes:** carpeta privada exclusiva de la corrida, rutas independientes, verificación de estructura, bytes e identidad antes y después. Detecta cambios persistentes en el alcance ensayado.
- **Cooperación:** el lector comprueba que un descriptor distinto no puede adquirir el mismo bloqueo `flock`. Es un acuerdo entre procesos que respeten el bloqueo; el motor no lo adquiere ni lo aplica por sí mismo.
- **Mismo UID hostil:** el sandbox separa aplicaciones por UID, no escritores con el mismo UID de Termux. Ni permisos del propietario ni hashes antes/después impiden una modificación transitoria que se revierte, sustituciones de rutas entre comprobaciones ni accesos por otra vía. Sin una barrera adicional demostrada, esta configuración no ofrece una vista absolutamente inmutable.

**Resultado esperado: `PASS_LIMITED`.** A valida el recorrido con el lector instrumentado, **no verifica qué lee la CLI real de C1**. Esa condición queda `BLOCKED` para el criterio fuerte de la adenda. Para un futuro ensayo autorizado, conservar las raíces separadas, cerrar otros escritores, coordinar con bloqueo y cotejar los bytes realmente consumidos por la CLI. Si se exige resistencia a un proceso hostil con el mismo UID, mantener el bloqueo hasta acreditar un mecanismo que imponga esa separación. Una discrepancia de la identidad observada produce `FAIL`.

## B · Publicación sin sobrescritura

Comprueba el símbolo de Bionic y llama a `renameat2(RENAME_NOREPLACE)` con nombres propios relativos a un descriptor de directorio. Un destino libre debe recibir el árbol completo; los destinos existentes, tanto ocupado como vacío, deben devolver `EEXIST` y conservar identidad y contenido. Dos procesos listos reciben una señal común por cierre de un pipe y compiten por otro nombre libre. Debe haber exactamente un éxito y un `EEXIST`, con el árbol ganador íntegro, el origen perdedor intacto y un inventario sin resultados parciales. La comprobación se limita al montaje y permisos de esa corrida; no acredita durabilidad tras una caída ni funcionamiento en otros volúmenes.

| Resultado | Interpretación |
|---|---|
| `PASS` | B completa las operaciones y verifica los árboles y sus SHA-256; A no alcanza esta categoría. |
| `PASS_LIMITED` | A comprueba identidad operativa y bloqueo cooperativo dentro de su modelo declarado. |
| `BLOCKED` | Falta el símbolo/llamada (p. ej. `ENOSYS`), el montaje no soporta la operación (`EOPNOTSUPP`) o existe otra precondición. `EINVAL` no identifica por sí solo si la causa es el kernel o el montaje; `EXDEV` señala cruce de montajes. Registrar el errno, sin usar un reemplazo alternativo. |
| `FAIL` | Sobrescritura, discrepancia de identidad, resultados parciales u otra violación de los criterios comprobados. |

El JSON manda sobre el código de proceso: `0` puede significar `PASS_LIMITED`, `2` significa bloqueo y `1` fallo. Ante cualquier discrepancia o bloqueo, no aprobar ese requisito.

## Limpieza y evidencia

La sonda elimina únicamente la raíz creada por su propio `TemporaryDirectory`; informa si terminó la limpieza. Si una interrupción abrupta impide la limpieza, no barrer HOME por prefijo: verificar el nombre exacto, el propietario y el contenido de la carpeta residual, confirmar que la ejecución terminó y retirar solo esa carpeta propia. No borrar archivos ajenos ni tocar resultados anteriores. La carpeta de instalación creada por `mktemp` se conserva para compartir `resultado.json` con Cris; una vez archivado, retirar solo el script y el JSON de esa carpeta si ya no se necesitan.

**Observado en LAB (Ubuntu 26.04.1, x86_64, Python 3.14.4):** `python3 -B auditorias/integracion_c1_c6/diagnostico_termux_c1/diagnostico.py --lab-linux` devolvió `0`: A `PASS_LIMITED`, B `PASS`, un ganador y un `EEXIST`; la raíz propia se retiró. El mismo comando sin `--lab-linux` devolvió `2` en Ubuntu. **Poco X6 Pro: pendiente.** El soporte de procesos hijos y de la llamada en el Python empaquetado por Termux debe observarse en esa ejecución: la [documentación de subprocess de Python](https://docs.python.org/3.14/library/subprocess.html) no ofrece soporte oficial en Android. No se ejecutó el motor, sus pruebas, audio, modelos ni MVSEP. **C7: `NOT_EXECUTED`.**

Fuentes: [sandbox de Android](https://source.android.com/docs/security/app-sandbox), [declaración de Bionic para Android 16](https://android.googlesource.com/platform/bionic/+/refs/heads/android16-release/libc/include/stdio.h), [semántica y errores de renameat2](https://man7.org/linux/man-pages/man2/rename.2.html). El resultado del teléfono debe pasar por la auditoría independiente de Cris antes de autorizar implementación.
