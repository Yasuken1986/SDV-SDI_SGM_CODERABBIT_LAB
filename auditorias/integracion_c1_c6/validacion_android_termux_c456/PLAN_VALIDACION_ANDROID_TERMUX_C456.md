<!-- coderabbit-ai-generated:v1 -->

# Plan de validación técnica Android/Termux — C4/C5/C6

**Estado: pendiente de revisión por Cris y de ejecución en el dispositivo.** Objetivo: Poco X6 Pro, Android 16/API 36, HyperOS 3, ARM64, Termux nativo. No se solicita ejecutar este paquete hasta la revisión. Un resultado técnico no habilita audio real.

Candidato: [`440fd829aa7d042d3de3df5d048a8b24c6631f04`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/440fd829aa7d042d3de3df5d048a8b24c6631f04). Árbol fijado: `1a07e057d1ac53b50cd585980d0fd63b1d02a7af`. El script usa una copia efímera de los archivos pertinentes extraída con Git del commit fijado; comprueba todos los blobs exportados. No ejecuta código Python del checkout local mutable.

## Dependencias

| Componente | Requisito / referencia conocida en Linux |
| --- | --- |
| Python | ≥3.12 para extracción filtrada del diagnóstico; referencia de las pruebas: 3.14.4. En el Poco, proceso nativo de 64 bits. |
| NumPy | Referencia fijada en los requisitos del candidato: 2.5.5; comprobar importación, FFT y álgebra lineal. |
| SoundFile | Referencia fijada: 0.14.0; requiere una libsndfile nativa que el módulo pueda cargar. |
| libsndfile | Referencia observada: 1.2.2; comprobar lectura y escritura de PCM_16, FLOAT y DOUBLE con cuatro muestras artificiales. |
| gmpy2 | Referencia fijada en `experimentos/consenso_5/requirements-certificacion.txt`: 2.2.2. |
| MPFR y GMP | Referencias observadas: MPFR 4.2.1 y GMP 6.3.0; verificar importación a través de gmpy2 y redondeo dirigido. No se identificó un mínimo independiente fijado para estas bibliotecas. |
| Sistema | Termux nativo con Git y sha256sum ya disponibles, almacenamiento privado, `renameat2` visible en el espacio de símbolos del proceso y enlaces duros. |

El diagnóstico registra las versiones efectivas; una diferencia respecto a la referencia debe constar en la revisión y no equivale a haber reproducido la configuración de Linux. Un paquete para Linux con glibc no acredita carga en Android con Bionic. Si una dependencia o símbolo no está disponible, registrar el bloqueo y devolver el resultado a Cris. El paquete no instala ni actualiza nada.

## Secuencia propuesta después de la revisión

Desde Termux nativo, con el usuario normal de la aplicación. Confirmar manualmente Poco X6 Pro e HyperOS 3 en Ajustes; el script registra el modelo y comprueba API 36 y `arm64-v8a`, pero no certifica la versión de HyperOS. No usar proot, root, emuladores ni almacenamiento compartido.

1. Crear un directorio privado nuevo, descargar el repositorio y tomar el paquete de la rama correctiva:
   ```sh
   umask 077
   carpeta=$(mktemp -d "$HOME/c456-validacion.XXXXXXXX") &&
     cd "$carpeta" &&
     git clone --no-checkout https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB.git repo &&
     mkdir paquete &&
     git -C repo archive origin/coderabbit/c5-linkat-termux/a1252bd4 \
       auditorias/integracion_c1_c6/validacion_android_termux_c456 |
       tar -xf - -C paquete
   ```
   Si algún paso falla, detenerse. Para repetir la descarga, usar el SHA del commit de publicación de este paquete en lugar de la ref de rama. Comparar el SHA de `SHA256SUMS` con el anunciado en el reporte de entrega o con el blob de ese commit antes de confiar en el manifiesto.
2. Verificar el paquete y ejecutar el preflight. El proceso escribe JSON en pantalla, sin tocar informes previos.
   ```sh
   cd "$carpeta/paquete/auditorias/integracion_c1_c6/validacion_android_termux_c456" &&
     sha256sum -c SHA256SUMS &&
     python -I -B diagnostico_android_termux_c456.py --repo "$carpeta/repo"
   ```
   Un preflight sano termina con código 2 porque la integración sintética aún no se ejecutó. Continuar solo si **el único** chequeo con `BLOCKED` es `integracion_sintetica` y todos los demás indican `PASS`.
3. Tras confirmar el preflight, ejecutar los ocho casos fijados del candidato, que generan sus propios fixtures:
   ```sh
   (set -C
     python -I -B diagnostico_android_termux_c456.py --repo "$carpeta/repo" --synthetic \
       > "$carpeta/resultado-c456.json")
   codigo=$?
   printf 'Código: %s\n' "$codigo"
   ```
   `set -C` rechaza redirigir sobre un informe existente. Entregar a Cris el JSON, el código y la versión de HyperOS observada; no enviar material musical.

## Interpretación

| Comprobación | Criterio |
| --- | --- |
| Plataforma | API 36, kernel ARM64, ABI arm64-v8a y puntero de 64 bits. HOME/PREFIX privados de `com.termux`, sin root. Un entorno distinto queda `BLOCKED`. |
| Dependencias | Importaciones y sondas numéricas y WAV correctas. Ausencia o fallo de carga: `BLOCKED`; resultado incorrecto: `FAIL`. |
| Publicación y staging | Promoción correcta sin destino previo con cada publicador real del candidato: C4/C6 por descriptor y C5 por ruta. Colisión sobre directorio vacío y ocupado: `EEXIST` y destino intacto. Se comprueba limpieza tras colisión y aborto previo a publicar. |
| Permisos y fallo C5 | El preflight admite padre 0700 y rechaza padre 0755, enlace simbólico y solapamiento. C6 rechaza sin H3 explícito. El enlace duro usa el publicador del candidato. Exigir `same_inode=true`, `collision=EEXIST`, contenido intacto y `backend=linkat` si no hay `os.link`. Si no se puede crear el enlace, se bloquea la validación; reemplazo o colisión incorrecta: FAIL. |
| Integración sintética | Ocho casos, incluidos colisión entre preflight y publicación, fallo durante exportación, resultado parcial permitido y rechazo C5 de entrada artificial no certificada. La única entrada es generada por los fixtures; no se aceptan rutas de canciones. |

`PASS`/0 exige plataforma objetivo y todas las sondas, incluida la fase sintética. `FAIL`/1 indica una comprobación ejecutada con resultado incorrecto y prevalece si también hay bloqueos. `BLOCKED`/2 indica una precondición o fase pendiente. Si `renameat2` no está exportado o el montaje/kernel devuelve ENOSYS, EOPNOTSUPP, EINVAL, EPERM, EACCES o EXDEV en la promoción, se bloquea la ruta; no se sustituye por `rename` ni se prueba otra ubicación. Colisión distinta de EEXIST en el fixture se considera fallo. Tampoco se presume que otro directorio o dispositivo tenga las mismas propiedades.

Referencias: [ABI de Android NDK](https://developer.android.com/ndk/guides/abis#arm64-v8a) y [semántica de renameat2](https://man7.org/linux/man-pages/man2/rename.2.html). El alcance de seguridad es almacenamiento privado con permisos POSIX del usuario de Termux. No demuestra aislamiento contra otros procesos del mismo UID ni durabilidad ante apagado, y no valida el almacenamiento compartido.

## Limpieza

El script crea un directorio exclusivo `$HOME/c456-sonda-…` en modo 0700 y elimina esa carpeta al salir normalmente o al manejar un error. Los fixtures y su `TMPDIR` viven dentro de ella. Un cierre forzado puede dejarla: tras confirmar que no queda ningún diagnóstico activo, conservarla para inspección o eliminar únicamente esa carpeta exacta después de identificarla y comprobar que no es un enlace. No usar comodines. El clon, el paquete y el JSON se conservan en la carpeta privada creada por el operador; si ya no se necesitan, se puede borrar esa carpeta exacta tras guardar el JSON. No se modifican el candidato ni C1–C3.

## Estado antes de la revisión

En el preflight Linux se retiró `os.link` del proceso de la sonda; los ocho casos se ejecutaron en un subproceso Python normal. Sandbox Ubuntu 26.04.1, x86_64: preflight y ocho casos sintéticos aprobados en Linux con `--host-check --synthetic`; el estado global quedó `BLOCKED` por plataforma. **Android/Termux: no ejecutado.** No se ejecutaron audio real, MVSEP ni C7.
