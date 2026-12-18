<!-- coderabbit-ai-generated:v1 -->

# Viabilidad operativa de C1 Core-4 en Android 16 / Termux

**Dictamen: VIABLE_CON_LIMITACIONES.** El almacenamiento privado de Termux es el candidato para ejecutar y publicar el primer adaptador C1 sintético. La publicación directa en almacenamiento compartido queda fuera de este diseño. En el dispositivo real aún faltan dos garantías: que la CLI lea la misma vista inmovilizada que verificó el adaptador y que el montaje privado soporte publicación de directorio sin reemplazo. Si alguna no puede demostrarse, la operación correspondiente debe quedar bloqueada. Este dictamen no autoriza implementación, uso musical ni cambios en C1–C6.

**Base:** [Arquitectura V0.1](ARQUITECTURA_ADAPTADORES_C1_C6_V0_1.md), `58874a5f11f5990143d835566f71aaf63f9a277b`; [Adenda V0.1.1](ADENDA_ARQUITECTURA_ADAPTADORES_C1_C6_V0_1_1.md), `d07d327dee210e6b9fdf62882fb3cad7ebc2f767`, base y padre de este informe; [Contrato Común](CONTRATO_COMUN_INTEGRACION_C1_C6_V0_1_1.md). Objetivo declarado por Will: Android 16 / HyperOS 3, Termux aarch64, Python 3.14.6. Este trabajo se hizo en Ubuntu x86_64; no se inspeccionó ni midió el teléfono. HyperOS, ABI efectiva, versión instalada, permisos y montajes del objetivo son **NO VERIFICADOS**. En particular, una prueba en Linux de escritorio o en un emulador no acredita el montaje de HyperOS.

## 1. Matriz de capacidades

**Documentado** significa que una fuente describe la propiedad; **conocido** significa que el código o la interfaz examinada tienen ese comportamiento bajo sus precondiciones; **pendiente** exige evidencia del dispositivo real. Las referencias numeradas están en §8.

| Capacidad | Privado de Termux (p. ej., bajo `$HOME` si es realmente interno) | Compartido (p. ej., `/storage/emulated/0` o SD) | Evaluación |
|---|---|---|---|
| Separación de otras aplicaciones | Android protege el almacenamiento interno por identidad de aplicación. El sandbox de Termux protege frente a otros UID dentro del modelo Android; no separa procesos que actúan como el mismo UID de Termux. | Acceso sujeto a permisos, versión de la app y volumen. Algunos caminos pasan por almacenamiento emulado/FUSE; la visibilidad y los escritores no equivalen al almacenamiento interno. | **Documentado [1–4].** Confirmar raíz efectiva; un enlace bajo `$HOME` a compartido sigue siendo compartido. No considerar `chmod`, `umask 077` o un lock voluntario como inmutabilidad impuesta. |
| Vista de entradas inmutable | Adecuado para crear una copia privada con nombres POSIX. Debe probarse una barrera de escritura y estabilidad de rutas para el conjunto de procesos relevante, incluida la propia CLI. | Úsese solo como origen de importación, con captura coherente. No ejecutar desde allí ni construir allí la vista que se declara inmovilizada. | **Pendiente.** Un bind de solo lectura de un directorio que sigue escribible por otro alias no congela los bytes. No suponer root, capacidades, montajes privados o un segundo UID en Termux. |
| Creación exclusiva | Un directorio exclusivo sirve para reservar un área de trabajo; un archivo abierto con exclusión sirve para reservar ese archivo. | Puede variar por backend y permisos; incluso si funciona, no publica de una vez un directorio con informe y varios WAV. | **Conocido [5–6].** Crear el directorio final y llenarlo permite visibilidad parcial. `link` no sustituye un rename de directorio; no usar marcador o lock como prueba suficiente. |
| Publicación final sin reemplazo | Candidato: `renameat2(RENAME_NOREPLACE)` de directorio en el montaje real, con padre confiable y descriptores de directorio. | Backend efectivo, FUSE, volumen y semántica del proveedor por comprobar. Fuera del destino final autorizado en esta propuesta aun si una sonda simple pasa. | **Documentado [5,7], soporte pendiente.** Bionic declara el símbolo desde API 30. Eso no demuestra disponibilidad en el proceso, ni soporte del kernel/filesystem/llamada en el montaje. |
| Cruce de montajes y durabilidad | Preparar y publicar en el mismo padre de salida privado. Mantener transacción de nombre separada de recuperación tras caída. | El traslado privado→compartido es otra operación. Un `mv` puede terminar copiando o fallar; no equivale al commit de C1. | **Conocido [5,8].** `EXDEV` obliga a parar; no reemplazar por copia a destino visible. No prometer persistencia tras pérdida de energía. Incluso sincronizar un archivo no implica sincronizar su entrada de directorio. |
| Runtime y recursos | C1 importa NumPy y SoundFile; este último carga CFFI y libsndfile. Registrar ABI, versiones, importación y biblioteca efectiva. Presupuestar dos árboles de entrada, temporales y salida. | No cargar runtime ni ejecutar CLI desde aquí. El permiso de lectura de cada expediente o proveedor de documentos es independiente. | **Documentado [9–11], instalación pendiente.** Las recetas Termux consultadas anuncian paquetes Python, NumPy y libsndfile, pero no prueban la combinación instalada. La receta de Python consultada declaraba 3.14.10, no 3.14.6; fijar y comprobar la versión requerida en el teléfono, sin actualizarla para abrir esta puerta. No asumir que un wheel Linux/aarch64 con glibc funciona con Bionic. |
| Interrupción del proceso | Android puede terminar un proceso; un manejador de salida no siempre se ejecuta. | No tratar un traslado pausado como publicación válida. | **Documentado [12].** Se necesita recuperación por inventario y verificación, incluso cuando los temporales están en privado. |

## 2. Procedimiento de snapshot recomendado

El [motor C1](../../experimentos/consenso_1/consenso.py) resuelve rutas relativas desde el expediente, lee bytes y coteja hashes. Abre por separado el registro de revisión elegido por el operador; sus respaldos se resuelven desde la raíz externa. El [selector actual](../../experimentos/integracion_c1_c6/consensos.py) hashea documentos antes de pasar rutas a la CLI; ese gesto por sí solo no congela la vista. Dos hashes iguales tomados antes y después tampoco descartan un cambio entre lecturas.

1. **Seleccionar las dos autoridades de entrada.** El operador fija la raíz del expediente y el registro externo de revisión con su raíz independiente. Como en C1, ninguna de esas raíces debe quedar dentro de la otra. No aceptar un registro señalado por el propio expediente como autoridad. Si el origen es compartido, obtener una vista coherente de **ambas** raíces mediante una fuente estable cuya identidad se pueda acreditar, o una extracción vinculada a un inventario completo y confiable de rutas y bytes de la versión entregada, fijado fuera de los archivos que podrían cambiar. Un árbol mutable, una copia mientras otro escritor puede modificarlo y un inventario calculado después de esa copia no acreditan por sí solos una versión coherente.
2. **Capturar sin edición.** En privado, preparar dos árboles hermanos, por ejemplo `input/case/` e `input/review/`. Copiar por bytes la configuración en su posición relativa, manifiestos, WAV, solicitud/respuesta y demás evidencia del expediente, y el registro y sus respaldos en el árbol externo. No reserializar JSON, cambiar rutas en documentos, convertir WAV, seguir enlaces no admitidos ni crear enlaces duros al origen. Resolver desde raíces fijadas, con acceso por descriptor y sin seguir symlinks en cada componente, para evitar que una ruta comprobada cambie antes de abrirla. Rechazar si una referencia escapa, hay conflicto de nombres o la estructura no puede reproducirse. No escribir al original.
3. **Inmovilizar antes de la verificación que autoriza el despacho.** Cerrar escritores y eliminar o excluir accesos alternativos capaces de modificar bytes, directorios o ancestros. La CLI recibe exactamente los árboles inmovilizados y un directorio de salida separado y escribible. Como opciones de plataforma a evaluar: vista de snapshot realmente de solo lectura sin alias modificables, o separación de autoridad que permita lectura al ejecutor sin facultad de escritura o sustitución de raíces. Si se plantea un sandbox del proceso hijo, comprobar también que otros escritores no pueden alterar lo que lee: restringir solo al hijo no protege frente a un peer con el mismo UID. No se acredita que Termux sin un mecanismo adicional cumpla este requisito. Si solo se dispone de archivos ordinarios controlados por el mismo UID y no se demuestra la protección exigida, **bloquear antes de invocar C1**; no rebajar la adenda a una promesa operativa.
4. **Verificar la vista que usará la CLI.** Registrar identidad de snapshot, raíz lógica, ruta relativa, tamaño y SHA-256 de cada objeto; cotejar los SHA de origen comprometidos y los descriptores de Mix, manifiestos, guías y evidencia, con la configuración original intacta. Confirmar dos canales, SR, frames y formato como exige C1, preservando sus validaciones nativas por rama. Iniciar la CLI solo con el config en `case`, el argumento `--trusted-review-path` en `review` y destino nativo nuevo, por fuera de ambas raíces. No darle una ruta de entrada original alternativa.
5. **Conciliar.** Antes de aceptar cualquier WAV, cotejar informe nativo e inventario con las huellas observables de config, Mix, manifiestos, guías y registro/respaldos observados. Un rechazo local acreditado puede resultar en campos que nunca se leyeron; no inventar sus hashes ni estado. La protección de la vista cubre esos accesos sin sustituir el diagnóstico nativo. Si no se puede demostrar que la CLI solo vio la captura verificada, no despachar; si se detecta una discrepancia de identidad después del despacho, rechazar el resultado completo de ese expediente. Un resultado parcial no excusa una identidad comprometida.

## 3. Procedimiento de publicación y semántica C1

1. Fijar un padre privado y confiable de salida, separado de `case` y `review`. Crear área privada única de la corrida **en ese mismo montaje**, con subdestino nativo aún inexistente. Validar componentes relativos sin symlinks ni escapes; mantener descriptores del padre y área operativa donde sea técnicamente posible. Si un tercero puede sustituir el padre o moverlo fuera de la raíz autorizada, no prometer publicación bajo el nombre solicitado hasta disponer de una garantía adicional.
2. Invocar una sola vez la CLI Core-4 nativa con variante explícita `avg_wave` o `projected_real`, preservando config nativa, SDV/SDI y L/R. C1 escribe solo dentro del subdestino privado. No cambiar el motor. Guardar informe nativo, hash, código de salida y diagnóstico sin convertir el código en una prueba de las etapas internas.
3. Cotejar identidad y coherencia del reporte. Para cada WAV anunciado, verificar nombre de rama, tipo regular sin enlaces/escapes, SHA de contenedor anunciado, WAV/subtipo admitido, SR, frames, dos canales y finitud. Conservar el objeto verificado o una copia de los mismos bytes verificada en área protegida. Ningún otro WAV se incorpora al inventario.
4. Preparar candidato completo (informe común y nativo, evidencia y solo WAV verificados). Usar una única operación de directorio sin reemplazo con rutas relativas a descriptores verificados. Rechazar destinos existentes, incluso directorios vacíos y enlaces colgantes. La comprobación previa no decide una carrera: la primitiva debe garantizar **no reemplazo al comprometer el nombre**. `os.rename`, `os.replace`, `mv` genérico o «si no existe, copiar» no son alternativas. Si la llamada, los flags, el filesystem o permisos no entregan esa garantía, bloquear y no publicar en ese destino. No convertir un problema del volumen privado en fallback a compartido.
5. Confirmar el nombre final y la identidad del conjunto mediante referencias estables. El destino autorizado es un resultado privado verificado. Una eventual entrega externa a compartido requiere una operación y política **distintas**, con autorización, verificación y su propio tratamiento de interrupciones; no se presenta como commit del adaptador.

| Evidencia del motor | Acción del adaptador |
|---|---|
| Código 0 e informe de ambas ramas | El 0 no valida archivos. Si ambos WAV y el expediente pasan verificación y se publican, `PASS_LIMITED` para el alcance sintético; no implica calidad acústica. |
| Código 2, informe íntegro, un WAV válido y otra rama nativa `BLOCKED` | Mantener ambos estados nativos; conservar y publicar únicamente el WAV verificado si la garantía de publicación está disponible y marcarlo parcial. Global `BLOCKED` para `dual_wav`, no `FAIL` por el 2. Dos bloqueos sin WAV dejan solo diagnóstico. |
| Fallo de ejecución/verificación obligatorio | Global `FAIL` con motivo. Si el informe y la identidad son coherentes y el problema es local de un WAV, conservar el de la otra rama verificada conforme a la adenda. Sin informe confiable, o con pérdida de identidad común, no aceptar WAV. |
| Evidencia de etapa interna insuficiente | Conservar estado/motivo nativos y usar `status: null` con razón para la atribución común desconocida. Reservar `NOT_EXECUTED` para etapa demostrablemente no iniciada; no inferir `PASS`. `FAIL` prevalece sobre `BLOCKED` cuando se acredita el fallo. |

## 4. Fallo seguro, recuperación y limpieza

| Incidente | Respuesta y límites |
|---|---|
| Captura incoherente, snapshot sin protección o dependencias incompatibles | Bloquear despacho y registrar la precondición. No relajar la vista, instalar paquetes por iniciativa de la corrida ni sustituir una versión de Python. |
| Discrepancia SHA-256 | Antes de verificar admisión, rechazar el expediente como entrada incompatible, sin DSP. Si rompe una obligación de identidad durante/después de la ejecución o la verificación obligatoria de salida, `FAIL`; ante pérdida de identidad común, no publicar ninguna rama. No recalcular manifiestos para hacerlos coincidir. |
| Destino existente, `EEXIST` o colisión | Bloquear ese destino y preservar sus bytes. No reutilizar su nombre silenciosamente; una nueva corrida o nombre exige nueva decisión del operador. |
| Primitiva ausente, `EXDEV`, flags no soportados o permisos insuficientes | Bloquear publicación por precondición. Conservar diagnóstico y, si se autorizó retención privada y sigue siendo trazable, candidato verificado. Si una garantía luego falla durante la operación, registrar el incidente de publicación sin proclamar éxito. |
| Interrupción antes de publicar o error tras un WAV privado | Un archivo que apareció no es una salida verificada. No publicar si la CLI no terminó de forma comprobable con informe coherente; si hay informe válido, identidad íntegra y una rama válida, aplicar la política parcial. No eliminar ninguna salida final anterior. |
| Interrupción alrededor de la publicación o resultado incierto | Tras reiniciar, inspeccionar destino sin seguir enlaces, correlacionar ID de corrida e inventario/hash y verificar objetos; si faltan evidencias, conservar diagnóstico e indicar publicación no confirmada. No reintentar sobre el mismo nombre ni asumir que SIGKILL ejecuta limpieza. Preservar resultados ajenos; no atribuir ni borrar objetos ambiguos. |

Mantener un registro de corrida en privado con ID, base de expediente, inventario y fase observada (captura, escritura nativa, verificación, intento de publicación, confirmación). Es material de recuperación, no promesa de durabilidad. Limpiar solo temporales identificados como propios, bajo su raíz fijada y sin seguir enlaces, luego de verificar que la corrida no está activa; en caso de duda, conservar para revisión. La exclusividad de nombre no protege de una eliminación posterior por administrador o del fallo del medio. Quedan riesgos de procesos con el mismo UID, root o sistema comprometido, cierre por memoria, espacio insuficiente, actualizaciones del montaje, ausencia de una vista coherente en origen y consumo de memoria/tiempo en el hardware real. Ni hashes ni aislamiento demuestran autenticidad del proveedor o calidad acústica.

## 5. Diseño final propuesto y condiciones de autorización

**Flujo:** importar bajo dos raíces → fijar vista y verificar bytes → CLI nativa C1 en privado → cotejar informe y WAV → publicar conjunto privado sin reemplazo, completo o parcial según política. Sin una vista de entrada demostrada y sin verificación del mecanismo de publicación en el padre real, no habilitar este flujo. No implementar una fórmula de síntesis nueva, TOCTOU basado en dos hashes, ni atajos por almacenamiento compartido. C5 conserva su transacción nativa separada. C7: `NOT_EXECUTED`.

| Evidencia necesaria antes de implementar | Criterio de paso |
|---|---|
| Dispositivo y paquetes | Registrar build/modelo sin identificadores personales, API, ABI, versión Termux/origen, Python exactamente 3.14.6 y NumPy/SoundFile/libsndfile efectivos. Imports exitosos y entorno fijado; presupuesto razonado de espacio/RAM para el expediente sintético y copias. |
| Identidad y autoridad | Cris acepta el mecanismo concreto de captura estable, raíces separadas, confinamiento de rutas y ausencia de escritores/alias modificables. En un entorno descartable se debe poder mostrar que el hijo y cualquier otro actor incluido en el modelo no alteran la vista desplegada ni pueden sustituir las rutas. Comprobar que un cambio de bytes o de vínculo excluye el resultado. Una sonda de permisos por sí sola no acredita inmutabilidad. |
| Publicación en el montaje de destino | Evidencia reproducible de renombrado de directorio a nombre ausente y rechazo sin cambios ante nombre ocupado (incluido vacío), enlace y colisión concurrente en área descartable. Validar confinamiento; verificar que la primitiva no degrada a copia ni admite cruce de montaje. Repetir al cambiar volumen, build, perfil de app o mecanismo. |
| Recuperación y aprobación | Revisar plan de interrupción y no borrado con Cris. Si alguna garantía es inconclusa, mantener bloqueado el uso operativo. Will decide la autorización del tramo posterior y sus pruebas; la evidencia de SO no aprueba C1 para audio real. |

## 6. Comandos reproducibles propuestos · no ejecutados en esta entrega

Comandos para que un operador autorizado ejecute en **Termux nativo** del teléfono, sin invocar C1, abrir audio, instalar paquetes ni activar modelos. Usar rutas reales autorizadas. Registrar salida/errores, revisión exacta del build y montaje; no guardar seriales, configuraciones personales ni pistas.

```sh
getprop ro.build.version.release
getprop ro.build.version.sdk
getprop ro.build.id
getprop ro.product.cpu.abilist
uname -m
termux-info
python -VV
python -B -I -c 'import platform,sys,numpy,soundfile as s; print(platform.machine(), sys.executable, numpy.__version__, s.__version__, s.__libsndfile_version__)'
dpkg-query -W python python-numpy libsndfile
# Sustituir las rutas por los padres autorizados y existentes.
stat -f -c '%n filesystem=%T' "$HOME" /storage/emulated/0
df -P "$HOME" /storage/emulated/0
grep -E ' /data | /storage/emulated | /mnt/(user|runtime)/' /proc/self/mountinfo
```

Los permisos pueden ocultar detalles del montaje; un resultado vacío o un tipo de FS no prueban semántica. `termux-info` puede exponer metadatos locales; conservar solo las versiones y datos necesarios. La ausencia de un paquete listado por `dpkg-query` no demuestra falta de un módulo instalado por otro medio: identificar realmente la distribución que se importó.

### Sonda aislada de nombre final

Ejemplo de comprobación de **sistema de archivos**, no prueba sintética del adaptador. Este código es un comando de diagnóstico para uso posterior, no una implementación. Ejecutarlo en un padre específico, autorizado, confiable y libre de escritores ajenos, que no sea un expediente ni contenga resultados. Temporales únicos y archivos de texto; ejecutar en el padre privado real previsto. En compartido es opcional y solo diagnóstico con autorización, en otra carpeta descartable; un positivo no habilita ese destino. El caso de enlaces puede fallar por falta de soporte del volumen; registrar sin generalizar.

```sh
export PROBE_PARENT=/ruta/absoluta/autorizada/para/sondas
python -B -I - <<'PY'
import ctypes, errno, os, tempfile
from pathlib import Path

parent = Path(os.environ["PROBE_PARENT"])
assert parent.is_absolute() and parent.resolve(strict=True) == parent and parent.is_dir()
fn = ctypes.CDLL("libc.so", use_errno=True).renameat2
fn.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
fn.restype = ctypes.c_int
with tempfile.TemporaryDirectory(prefix=".c1-fs-probe-", dir=parent) as tmp:
    root = Path(tmp)
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        (root / "stage").mkdir()
        (root / "stage" / "marker").write_bytes(b"candidate")
        (root / "empty").mkdir()
        (root / "occupied").mkdir()
        (root / "occupied" / "sentinel").write_bytes(b"original")
        occupied = ["empty", "occupied"]
        try:
            (root / "dangling").symlink_to("absent-target")
            occupied.append("dangling")
        except OSError as exc:
            print("symlink no verificado:", exc.errno)
        for target in occupied:
            before = (root / target).lstat()
            rc = fn(fd, b"stage", fd, os.fsencode(target), 1)  # RENAME_NOREPLACE
            err = ctypes.get_errno() if rc != 0 else 0
            print(target, "rc", rc, "errno", err)
            assert rc == -1 and err == errno.EEXIST, (target, rc, err)
            assert os.path.samestat(before, (root / target).lstat())
            assert (root / "stage" / "marker").read_bytes() == b"candidate"
        assert not any((root / "empty").iterdir())
        assert (root / "occupied" / "sentinel").read_bytes() == b"original"
        if "dangling" in occupied:
            assert os.readlink(root / "dangling") == "absent-target"
        rc = fn(fd, b"stage", fd, b"new", 1)
        err = ctypes.get_errno() if rc != 0 else 0
        print("new", "rc", rc, "errno", err)
        assert rc == 0, (rc, err)
        assert not (root / "stage").exists()
        assert (root / "new" / "marker").read_bytes() == b"candidate"
    finally:
        os.close(fd)
PY
```

Un error cargando el símbolo, `ENOSYS`, `EINVAL`, `EOPNOTSUPP`, permiso denegado, `EXDEV` o un resultado inesperado deja el requisito sin acreditar. Complementar en el mismo montaje con dos procesos que intenten simultáneamente publicar **dos directorios propios con marcadores distintos** al mismo nombre nuevo: exactamente uno debe ganar; el perdedor conserva su original y el ganador no es reemplazado. Probar también resolución confinada de un enlace en un componente intermedio y el control de escritores del snapshot bajo la identidad real de la CLI, sin usar entradas de proyecto. La sonda de nombre secuencial no demuestra por sí sola estos controles ni resistencia a pérdida de energía. No se añadieron ni ejecutaron esas pruebas en la fase documental.

## 7. Qué queda sin verificar

- Montaje y capacidades efectivas del teléfono Android 16 / HyperOS 3 para los padres elegidos; acceso real a Bionic, kernel, FUSE y permisos del proceso.
- Mecanismo disponible en la instalación prevista para congelar los árboles y excluir modificaciones por el mismo UID o sustituciones de rutas. En particular, no se da por hecho que Android stock y Termux sin aislamiento adicional puedan imponerlo.
- Versión/ABI objetivo y carga local de NumPy/SoundFile/libsndfile, rendimiento, recuperación en interrupción real y cualquier exportación a compartido. **Sin resultado de pruebas sintéticas ni de procesamiento musical.**

## 8. Fuentes técnicas consultadas

1. [Android Developers: almacenamiento específico de la app](https://developer.android.com/training/data-storage/app-specific).
2. [AOSP: sandbox de aplicaciones y UID](https://source.android.com/docs/security/app-sandbox).
3. [AOSP: almacenamiento con alcance y FUSE/MediaProvider](https://source.android.com/docs/core/storage/scoped).
4. [Termux: organización del sistema de archivos](https://github.com/termux/termux-packages/wiki/Termux-file-system-layout).
5. [Linux man-pages: rename, renameat y renameat2](https://man7.org/linux/man-pages/man2/rename.2.html) y [resolución restringida de rutas en openat2](https://man7.org/linux/man-pages/man2/openat2.2.html). El diseño permite alternativas equivalentes verificables; no presupone disponibilidad de openat2 en el dispositivo.
6. [Python 3.14: funciones de archivos y renombrado en os](https://docs.python.org/3.14/library/os.html#os.rename).
7. [Bionic, rama Android 16: declaración de renameat2 y flags](https://android.googlesource.com/platform/bionic/+/refs/heads/android16-release/libc/include/stdio.h).
8. [Linux man-pages: alcance y límites de fsync](https://man7.org/linux/man-pages/man2/fsync.2.html).
9. [CPython PEP 738: plataforma Android y Bionic](https://peps.python.org/pep-0738/).
10. Recetas de Termux: [Python](https://github.com/termux/termux-packages/blob/master/packages/python/build.sh), [NumPy](https://github.com/termux/termux-packages/blob/master/packages/python-numpy/build.sh) y [libsndfile](https://github.com/termux/termux-packages/blob/master/packages/libsndfile/build.sh). Son referencias de distribución, no pruebas de instalación.
11. [SoundFile: dependencias y carga de libsndfile](https://python-soundfile.readthedocs.io/en/latest/).
12. [Android Developers: ciclo de vida de procesos](https://developer.android.com/guide/components/activities/process-lifecycle).

**Siguiente decisión:** Cris audita el diseño y la evidencia exigida en el teléfono; Will conserva la autorización final. Solo se añade este informe. **C7 permanece `NOT_EXECUTED`.**
