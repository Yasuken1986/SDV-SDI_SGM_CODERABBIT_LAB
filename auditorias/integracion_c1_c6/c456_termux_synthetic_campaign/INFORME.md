<!-- coderabbit-ai-generated:v1 -->

# Campaña sintética C456 para Termux

**Linux: `PASS_LIMITED` (13 casos PASS, 0 FAIL, 0 BLOCKED, 0 NOT_EXECUTED en la selección final). Android/Termux: `NOT_EXECUTED`.** Paquete preparado para auditoría. No se solicita su ejecución en el Poco hasta la autorización posterior.

## Base y alcance

- Repositorio: `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`.
- Rama: `coderabbit/c456-termux-synthetic-campaign/a1252bd4`.
- HEAD inicial y padre directo exigido: `5633ffbea8ed20a992a0db51ad44d451dea225d9`; árbol: `864b16cc21221a5ce5fe5b966b4b8b4f6024c615`. El árbol de trabajo nuevo estaba limpio.
- El diff debe añadir únicamente este directorio. No cambia código, rutas de publicación, contratos ni pruebas existentes. El runner lee mediante `git archive` solo los módulos y fixtures necesarios del commit fijado; no importa los motores del checkout mutable. Reutiliza los generadores sintéticos versionados, sin empaquetar WAV o copiar fixtures. El manifiesto verifica los archivos nuevos; el árbol Git fija los fixtures y código reutilizados.

## Qué se comprueba

| Caso | Entrada y resultado esperado |
| --- | --- |
| Dependencia negativa | Simular gmpy2 ausente y con versión no admitida; la comprobación debe rechazar ambas condiciones antes de cargar los motores. |
| Autorización y admisión | Un expediente artificial presentado a la interfaz revisada no autoriza DSP por sí solo, y el permiso por invocación no sustituye las comprobaciones documentales. |
| C4 | Admisión separada con procesamiento no iniciado; ejecución después con dos WAV legibles, hashes y geometría coherentes. Perturbar solo SDV/L cambia ese canal y conserva SDV/R y SDI. |
| Política C6 | Omitir variante o pasar `none_single_family` no ejecuta H3 ni crea destino en la interfaz revisada. Es una política, sin motor adicional. |
| C6/H3 | Variante explícita, puntuaciones variables derivadas del fixture, soporte mínimo y ambas exportaciones. Repetición idéntica y perturbación SDV/L sin contaminación de SDV/R ni SDI. |
| Admisión local | Hash inválido de una guía SDV de C4/C6: solo SDI conserva su WAV, con resultado global bloqueado. |
| C5 nominal y referencia de identidad | Dos ejecuciones con la misma receta: mismos informes y archivos byte a byte, con celdas normales certificadas. Verifica ambos SHA-256 contra el informe, contenedor PCM_16 estéreo, frecuencia, frames y finitud. Con retirada nula, las muestras deben coincidir exactamente con el Mix, conservando orden L/R y posición temporal. |
| C5 aislamiento | Reutiliza la prueba de perturbación de una guía SDV/L y una SDI/R. Cambia el canal previsto y se conservan el canal y la rama no perturbados. |
| C5 colisión | El publicador nativo promueve ambos WAV. Repetir con el destino ocupado deja su árbol y hashes intactos y solo publica un diagnóstico nuevo. |
| C5 admisión inválida | Guía inactiva sin receta acreditada: rechazo antes de STFT, cero celdas visitadas y ningún WAV. |
| C5 segundo escritor | Tras crear el primer WAV temporal, se escribe un fragmento artificial del segundo y se inyecta un fallo. No hay destino ni salidas anunciadas; se conserva el destino anterior y solo se publica el diagnóstico del aborto. |
| Fallo local C6 | Fallo inducido tras escribir SDI: el resultado global es `FAIL`, el conjunto publicado conserva solo SDV válido y su diagnóstico. |
| Limpieza no disponible | Se simula ausencia de limpieza relativa a descriptor. C5 bloquea la promoción sin publicar WAV. El runner también comprueba la desaparición de su directorio temporal. |

La campaña abre un directorio por descriptor y hace una promoción real de prueba antes de ejecutar los casos. C5 se valida a través de `run_synthetic` y su transacción dual. Para C4 y C6 se usa la interfaz revisada sobre expedientes íntegramente artificiales, con autorización explícita solo para el caso de prueba. Su política nativa puede publicar una rama válida ante un fallo de la otra; el paquete no la confunde con una publicación dual completa. No se exige complementariedad entre SDV y SDI.

## Ejecución de CodeRabbit

Ubuntu 26.04.1 x86_64, Python 3.14.4; las versiones de las bibliotecas y los SHA-256 de los WAV de C5 constan en [resultados-linux.json](resultados-linux.json). Desde la raíz del checkout:

```bash
python3 -m venv /tmp/c456-campaign-venv
/tmp/c456-campaign-venv/bin/pip install -r experimentos/consenso_4/requirements.txt -r experimentos/consenso_5/requirements-certificacion.txt
/tmp/c456-campaign-venv/bin/python -I -B auditorias/integracion_c1_c6/c456_termux_synthetic_campaign/runner.py --development
```

Dos arranques preliminares devolvieron `BLOCKED` antes de ejecutar casos: el archivo Git se solicitó desde la ruta del paquete en lugar de la raíz, y el filtro del archivo no incluía una configuración JSON de ejemplo versionada. Se corrigieron únicamente esos controles del runner. La ejecución final devolvió **0** y limpió su espacio temporal. No se compararon métricas de coma flotante ni hashes de WAV contra fixtures históricos de otros entornos: la repetición exacta se exige dentro del mismo entorno.

## Termux: instrucciones para uso posterior autorizado

Requiere el checkout Git de esta rama con el objeto base disponible, Termux privado oficial en aarch64 y Python 3.14.6 en el entorno previsto. Se usan Python estándar y Git; `sha256sum` verifica el paquete. Dependencias externas: NumPy, SoundFile y libsndfile con WAV PCM_16, gmpy2 **2.2.2** con GMP/MPFR/MPC y redondeo dirigido. NumPy 2.5.4 y SoundFile 0.14.0 son referencias comunicadas para el Poco; el runner registra las versiones efectivas y comprueba las capacidades. No instala ni actualiza nada. Requiere `/proc/self/fd`, operaciones relativas a descriptor, limpieza segura y `renameat2(RENAME_NOREPLACE)` operativa en el montaje privado.

Después de la auditoría y autorización posterior, con el checkout privado abierto en su raíz y la rama publicada comprobada:

```bash
(
  set -eu
  cd auditorias/integracion_c1_c6/c456_termux_synthetic_campaign
  sha256sum -c SHA256SUMS
  rc=0
  python -I -B runner.py || rc=$?
  printf 'exit=%s\n' "$rc"
  exit "$rc"
)
```

El JSON se emite por stdout; `0` = PASS_LIMITED de la selección, `1` = fallo de caso o de limpieza, `2` = precondición bloqueada o interrupción controlada. Una dependencia ausente deja los casos no alcanzados en `NOT_EXECUTED`. No se aceptan rutas de audio ni destinos del usuario. Todo se crea en un temporal propio bajo el HOME privado (Linux de desarrollo: `/tmp`).

**Recuperación:** dejar terminar la salida controlada y comprobar `scratch_cleanup`. Si queda un temporal por error, el resultado indica su ruta; tras confirmar que el proceso terminó, revisar únicamente ese directorio antes de retirarlo. Ante SIGKILL o reinicio puede no existir JSON; identificar el directorio `c456-campaign-*` de esa ejecución por propietario y hora, sin limpiar por patrón ni tocar otros resultados. La campaña no prueba pérdida de energía, aislamiento frente al mismo UID ni almacenamiento compartido.

**Pendiente:** Android/Termux, campañas históricas completas, integración productiva y validación acústica. Audio real, evaluación auditiva, MVSEP y C7: `NOT_EXECUTED`. El PASS del preflight JSON previo no sustituye esta campaña.
