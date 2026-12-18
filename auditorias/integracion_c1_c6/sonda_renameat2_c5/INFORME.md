<!-- coderabbit-ai-generated:v1 -->

# Sonda aislada: promoción del informe de fallo C5

**Linux: PASS. Android 16 / Termux: NOT_EXECUTED.** La promoción de archivos regulares es viable en el montaje Linux ensayado. La decisión sobre integración queda reservada a Cris después de auditar el resultado del Poco X6 Pro. La [incidencia EACCES de hardlinks](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/issues/2) permanece abierta.

Rama: `coderabbit/c5-renameat2-research/a1252bd4`. Padre: `440fd829aa7d042d3de3df5d048a8b24c6631f04`. Árbol del candidato intacto: `1a07e057d1ac53b50cd585980d0fd63b1d02a7af`. Esta rama solo añade el paquete de investigación.

## Diseño y aceptación

La [ruta de fallo de C5](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/440fd829aa7d042d3de3df5d048a8b24c6631f04/experimentos/consenso_5/sintesis.py#L417-L425) prepara el informe en un subdirectorio temporal del padre del destino. La sonda reproduce esa topología dentro de un directorio privado de modo 0700, bajo HOME y propiedad del usuario. Solo usa JSON artificial. El origen se escribe, se cierra, se relee y se valida byte a byte y como JSON antes de llamar a libc con `renameat2(AT_FDCWD, origen, AT_FDCWD, destino, 1)`. [Semántica de RENAME_NOREPLACE](https://man7.org/linux/man-pages/man2/rename.2.html).

| Caso | Aceptación |
|---|---|
| Destino libre | Retorno 0; aparece el JSON íntegro con mismo dispositivo, inode, tamaño y SHA-256; desaparece el origen. |
| Archivo vacío, archivo ocupado y symlink | EEXIST; se conserva la identidad y el contenido de la entrada previa, el origen y, para symlink, el referente. El hash de la entrada symlink se calcula sobre el texto de su destino, sin seguirlo. |
| 16 carreras | Dos hilos publican desde sus propios temporales con barrera y un nombre final común. Exactamente uno devuelve 0; el otro EEXIST. Se verifica el inode ganador y se conserva el temporal perdedor hasta la limpieza. |
| Lectores | El lector comprueba ausencia previa, sondea durante la carrera y lee después de ambos publicadores. Cada lectura exitosa coincide byte a byte con un candidato completo y es JSON válido. El muestreo complementa la semántica de la syscall; no cubre todos los intercalados posibles. |
| Error previo | JSON incompleto rechazado antes de promover; sin destino ni restos del staging. Comprobación final de limpieza de todo el directorio creado por la sonda. |

Salida JSON: `PASS`/0 si se cumplen todos los casos; `FAIL`/1 ante una violación; `BLOCKED`/2 si falta la plataforma, símbolo o capacidad necesaria para iniciar la prueba (por ejemplo EACCES, ENOSYS o EINVAL al promover el primer archivo). Interpretar el errno por operación; cualquier estado distinto de PASS mantiene el bloqueo. No se intenta otra API de publicación. La sonda no acredita persistencia ante corte eléctrico ni protege contra otros procesos que puedan escribir con el mismo UID.

## Evidencia Linux

Ubuntu 26.04.1 x86_64, Python 3.14.4. Desde raíz del repositorio:

```sh
python -I -B auditorias/integracion_c1_c6/sonda_renameat2_c5/sonda.py --linux-host
```

[Registro JSON](linux.json): PASS, 21 comprobaciones reportadas, EEXIST=17 en los tres destinos ocupados y en los 16 perdedores, 31 lecturas completas y limpieza confirmada. Sin `--linux-host`, el mismo host devolvió BLOCKED/2 sin crear fixtures. No se ejecutaron pruebas del motor, audio real, MVSEP ni C7.

## Repetición en el Poco X6 Pro

Después de revisión, con el mismo intérprete de Termux nativo y HOME privado usados para el preflight. No usar root, ADB shell, proot ni almacenamiento compartido. No requiere NumPy ni paquetes externos. Descargar los tres archivos y el manifiesto desde el commit de entrega o extraerlos así:

```sh
umask 077
carpeta=$(mktemp -d "$HOME/c5-rename-check.XXXXXXXX") &&
  git clone --single-branch --branch coderabbit/c5-renameat2-research/a1252bd4 \
    https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB.git "$carpeta/repo" &&
  git -C "$carpeta/repo" rev-parse HEAD &&
  cd "$carpeta/repo/auditorias/integracion_c1_c6/sonda_renameat2_c5" &&
  sha256sum -c SHA256SUMS
```

Verificar que el SHA mostrado es el commit de entrega; si la rama avanzó, usar los archivos de ese commit por su enlace inmutable. Comparar el hash del manifiesto con el de la entrega. Solo si todo coincide, ejecutar desde esa carpeta:

```sh
(set -C; python -I -B sonda.py > "$carpeta/termux.json")
codigo=$?
printf 'Código: %s\n' "$codigo"
cat "$carpeta/termux.json"
```

Usar el mismo volumen privado previsto para la publicación. Conservar JSON y código para Cris. La sonda elimina sus fixtures automáticamente; si se interrumpe, revisar únicamente la carpeta propia `c5-rename-probe-…` antes de borrar. El clon y el registro quedan en `$carpeta`. Un PASS solo acredita la primitiva para esta topología, no autoriza cambiar C5 ni ejecutar audio.
