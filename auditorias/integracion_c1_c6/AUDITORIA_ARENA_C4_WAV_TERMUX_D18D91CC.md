# Auditoría independiente Arena — `write_verified()` C4 con `renameat2(RENAME_NOREPLACE)` (`d18d91cc`)

- **Repositorio:** `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`
- **Commit auditado:** `d18d91cc9e09b6c3d7a5e27673fd9872e019443a`
- **Padre directo verificado:** `d18d91cc^ = 74d9e7b8d8f3de526c05caf17ec1dd0817718272` (**exacto** = base autorizada; `git merge-base --is-ancestor` ✓)
- **Rama:** `coderabbit/c456-c4-wav-termux/a1252bd4` (punta = `d18d91cc`, `git ls-remote` ✓)
- **Dictamen:** **PASS_LIMITED** (§8)
- **Límites del encargo respetados:** sin modificación/publicación de código, sin merges, sin audio real/MVSEP/C7, sin afirmar compatibilidad Termux demostrada, sin repeticiones gratuitas de campañas.

## 1. Identidad y alcance del commit — VERIFICADO

```text
$ git diff --name-status 74d9e7b8 d18d91cc
A  auditorias/integracion_c1_c6/c456_c4_wav_termux/{INFORME.md, SHA256SUMS, pruebas-linux.log, regresiones-linux.log, resultados-linux.json, validar.py}
M  experimentos/consenso_4/consenso.py
7 files changed, 347 insertions(+), 11 deletions(-)
```

- **Un único fichero productivo modificado:** `experimentos/consenso_4/consenso.py`, con **exactamente dos hunks**: imports (L1-15) y `write_verified` (L332-373). Ningún otro archivo de `experimentos/`; los tests **no** se modificaron; los requirements **no** se modificaron (`git diff --stat -- "*.txt"` vacío).
- El INFORME declara la base/padre idénticos a los verificados ✓.

## 2. Revisión de `write_verified()` e imports (checklist 2)

Código en `consenso_4/consenso.py:328-373` (líneas verificadas con `sed -n | cat -n`):

| Elemento | Línea | Evaluación |
|---|---|---|
| Imports añadidos: `ctypes`, `os`, `secrets`; eliminado `tempfile.NamedTemporaryFile` | L4, L9, L12, L13 | ✓ sin `NamedTemporaryFile`/`hardlink` residuales en todo el repo (`grep -rn hardlink` → vacío) |
| Límites del contenedor WAV (sin cambios) | L331-332 | ✓ idéntico a la base (contexto del diff) |
| Búsqueda del símbolo: `ctypes.CDLL(None, use_errno=True).renameat2` → `AttributeError` → `OSError("renameat2_unavailable")` | L340-343 | ✓ **fail-closed**, sin fallback alternativo |
| Firma explícita `argtypes`/`restype` (`c_int, c_char_p, c_int, c_char_p, c_uint`) | L344-346 | ✓ evita propagación de `c_char_p` en structs y garantiza la conversión |
| Validación del nombre: no vacío, no `.`/`..`, sin NUL → `ValueError("invalid_wav_destination")` | L347-349 | ✓ defensa en profundidad (nota: `Path` colapsa `.` antes, I-6) |
| Directorio destino abierto y sostenido: `os.open(path.parent, O_RDONLY\|O_DIRECTORY)` | L350 | ✓ ancla al inode resuelto en ese instante (ver §5) |
| Temporal exclusivo `.c4-wav-<32 hex>` con `O_RDWR\|O_CREAT\|O_EXCL\|O_NOFOLLOW`, 0600, `dir_fd` | L352-354 | ✓ nombre imposible de precrear (128 bits), sin symlinks |
| Escritura + verificación **antes** de publicar: `fdopen` → write → flush → seek(0) → `sf.read(tmp)` → rate + `array_equal` | L357-363 | ✓ mismo criterio de verificación que la versión anterior (`output_wav_verification_failed`) |
| Publicación: `rename(parent_fd, staged, parent_fd, target, 1)` — **flag 1 = `RENAME_NOREPLACE`** | L364-366 | ✓ fallo → `OSError(errno, …)` tipificado (EEXIST=17 → `FileExistsError` por mapeo nativo de `OSError`) |
| Limpieza: `finally → if not published: os.unlink(staged, dir_fd=parent_fd)` | L367-370 | ✓ solo el temporal propio, relativo al descriptor |
| Cierre: `finally → os.close(parent_fd)` | L371-372 | ✓ se ejecuta en todos los caminos de salida (verificado en ejecución) |
| Retorno `sha256(raw)` (sin cambios) | L373 | ✓ paridad con la versión anterior |

Encabezado WAV, contenido PCM IEEE Float64, verificación, SHA-256 y cualquier operación DSP: **sin cambios** (los hunks no los tocan; las líneas L329-337 aparecen como contexto idéntico).

## 3. Atomicidad, colisión, limpieza (checks 3, 4, 5)

- **Ningún archivo incompleto visible en el nombre de destino:** el temporal lleva nombre oculto (`.c4-wav-*`) y el destino (`SDV.wav`/`SDI.wav`) solo aparece vía `renameat2` atómico **después** de la verificación. Prueba `test_verified_file_only_visible_after_publication` (parchea `sf.read` y afirma `assertFalse(target.exists())` **durante** la verificación; después: hash = digest del informe, round-trip exacto, raíz = solo el destino) — **reproducida PASS**.
- **Colisión sin sobrescritura:** flag `RENAME_NOREPLACE` → `EEXIST`; bytes y SHA-256 del destino previo intactos y temporal retirado (prueba `test_collision_preserves_bytes_and_hash`, **reproducida PASS**) + **sondas propias**: archivo previo → `FileExistsError errno=17` con bytes intactos; **directorio** existente como destino → `FileExistsError errno=17` (el flag protege también contra directorios); sin residuos `.c4-*` tras éxito o fallo.
- **Mutación propia (copia efímera `/tmp`, paquete intacto):** flag `1→0` (simula publicador sin NOREPLACE) ⇒ la suite focalizada **falla detectando** (`FileExistsError not raised`); control sin mutación ⇒ PASS. La garantía está efectivamente testeada.
- **Limpieza y descriptores:** `test_readback_failure_cleans_staging` (fallo de lectura → raíz vacía) y `test_unavailable_primitive_fails_closed` (sin símbolo → `renameat2_unavailable`, raíz vacía) — **ambas reproducidas PASS**; mis sondas (parent = fichero → `NotADirectoryError errno=20`; colisión; éxito) sin temporales ni descriptores huérfanos. **Riesgos teóricos (no reproducidos):** si `os.fdopen` fallara antes de enlazar el `with`, el descriptor del temporal se filtraría hasta fin de proceso (el unlink igual se ejecuta); si el `unlink` del `finally` fallara enmascararía la excepción original (misma clase que el R2 ya anotado en F-02).

## 4. Evaluación Android/Termux (check 6) — estática, NO demostrada en dispositivo

Evidencia de fuente primaria descargada de `github.com/aosp-mirror/platform_bionic` (rama `main`, host en allowlist):

| Afirmación | Evidencia |
|---|---|
| Símbolo `renameat2` en bionic desde **API 30** (Android 11) | `libc/include/stdio.h:201`: `int renameat2(…) __INTRODUCED_IN(30);` con `__BIONIC_AVAILABILITY_GUARD(30)` |
| `RENAME_NOREPLACE = (1<<0) = 1` — **el flag `1` del código es correcto** | `libc/include/stdio.h:178` |
| ABI aarch64: syscall disponible | `libc/kernel/uapi/asm-arm64/asm/unistd_64.h:269`: `#define __NR_renameat2 276` |
| Soporte declarado como extensión GNU | `docs/status.md:126` (`renameat2` and `statx`) |
| El propio bionic usa la syscall internamente (`rename()`/`renameat()` → `renameat2(…,0)`) | `libc/bionic/rename.cpp:33,37` |

Análisis:
- **Disponibilidad del símbolo:** `ctypes.CDLL(None).renameat2` resuelve en **runtime** contra la libc del dispositivo — el guard de compilación `__INTRODUCED_IN(30)` no aplica a `dlsym`. Dispositivo de Will (Android 16) ≫ 30 → presente. En Android ≤ 10 (API < 30) → `AttributeError` → **`renameat2_unavailable` fail-closed** (sin publicación alternativa). El `android_api: 24` observado en el preflight es el nivel de compilación de Termux (NDK), no el runtime — no gatea este `dlsym`.
- **Flags:** `1` = `RENAME_NOREPLACE` confirmado en fuente bionic (arriba).
- **Comportamiento esperado del FS:** el HOME privado de Termux (`/data/data/…`) reside en ext4/f2fs, que implementan `RENAME_NOREPLACE` (colisión → `EEXIST`); en FUSE/sdcardfs (almacenamiento compartido) puede devolver `EINVAL` → el código lanza `OSError` **sin fallback** (fail-closed); el runner del validador de campaña ya restringe el alcance a HOME privado aarch64.
- **Evidencia empírica en el mismo dispositivo (limitada):** el preflight F-02 ejecutado por Will en el Poco X6 Pro demostró **esta misma primitiva** (`renameat2(RENAME_NOREPLACE)`, colisión `EEXIST errno=17`, limpieza) en su Termux HOME — registro que **audité** en `929783b8`. Eso acredita primitiva+flag+FS **para el publicador JSON**, no este exportador WAV.
- **NO demostrado:** el nuevo `write_verified()` **no se ha ejecutado en Termux** → `NOT_EXECUTED` (restricción del encargo y declaración explícita del INFORME). **Compatibilidad Android/Termux: evaluación favorable pero estática.**

## 5. Anclaje al descriptor sin ruta de publicación inesperada (check 7)

- Ambos nombres (`staged` y `target`) se pasan relativos al **mismo** `parent_fd` (L364): la publicación queda confinada al directorio abierto; `target` es solo `path.name` validado (sin separadores ni `..` posibles) — no hay forma de escapar del directorio.
- `os.open(path.parent)` sigue symlinks **una sola vez** (resolución del caller) y a partir de ahí todo es relativo al inode: la prueba `test_parent_descriptor_remains_anchored` (reproducida PASS) renombra el directorio durante la verificación y recrea otro con fichero homónimo → la publicación aterriza en el **inode sostenido** (el directorio movido) y el directorio sustituto queda intacto — comportamiento idéntico al de `publicacion.promote`, sin rutas inesperadas. Nota: a diferencia de `publicacion.staging`, aquí **no** se usa `O_NOFOLLOW` ni re-verificación `samestat` en el nombre del padre (resolución única + ancla; I-4).

## 6. Pruebas (check 8): reproducidas y no reproducidas

**Entorno de reproducción:** Linux x86_64, kernel 6.1.158+, **Python 3.11.2**, NumPy 2.4.6, SoundFile 0.14.0/libsndfile 1.2.2, **gmpy2 2.2.2 / MPFR 4.2.1** (contrato). Entrega: Ubuntu 26.04.1, Python 3.14.4, NumPy 2.5.5, kernel 6.18.67 — **declarado**. Desviaciones: dos shims documentados en la herramienta (no en el SUT): `pathlib.UnsupportedOperation` ausente en 3.11 → alias de `io.UnsupportedOperation` (B-1) y `tarfile.extractall(filter=…)` ausente en 3.11.2 → kwarg eliminado (H-1 previo de la campaña, I-7).

| Prueba | Resultado publicado | Mi reproducción |
|---|---|---|
| 5 focalizadas (`validar.py` Publication): visibilidad, colisión, lectura intermedia, primitiva ausente, anclaje | `pruebas-linux.log`: Ran 5, OK | **Ran 5 OK** ✓ |
| 2 regresiones C4 (`test_success_reproducible`, `test_write_failure_isolated` — aislamiento: SDV falla → `FAILED` global, SDI `SUCCESS`, destino `{SDI.wav, report.json}`) | `regresiones-linux.log`: Ran 2, OK | **Ran 2 OK, exit 0** ✓ |
| Campaña de 13 casos **con superposición** del módulo corregido y `Path.hardlink_to` bloqueado (`validar.py:main`) | `resultados-linux.json`: 13/13 PASS, `PASS_LIMITED`, cleanup PASS | **13/13 PASS, exit 0, cleanup PASS** ✓ |
| Correspondencia JSON publicado vs mío | — | **Diferencia SOLO en 3 campos de entorno** (`python`, `numpy`, `kernel`); los 13 estados y todas las mediciones WAV **idénticas** (diff estructural completo) |

La campaña se ejecutó **una sola vez** y solo porque es parte del propio comando de validación del commit (superposición + veto de `hardlink_to`): verificar la claim del INFORME lo exigía; no es una repetición gratuita (la campaña base ya estaba auditada en `74d9e7b8`). **No reproducidas:** cualquier cosa en Android/Termux (restricción), durabilidad ante corte de energía (no reclamada), audio real/MVSEP/C7 (restricción).

## 7. Alcance científico y manifiesto (checks 9, 10)

- **Sin cambios de algoritmos, DSP, autorización, admisión ni `gmpy2==2.2.2`:** diff de `consenso.py` limitado a imports + `write_verified` (2 hunks); requirements intactos; tests intactos; la campaña confirma `gmpy2: 2.2.2` en su reporte de dependencias. No hay ninguna otra referencia `hardlink` en el repo.
- **Manifiesto:** `sha256sum -c SHA256SUMS` → **6/6 OK** (incluye el módulo productivo vía ruta relativa `../../../experimentos/consenso_4/consenso.py`, INFORME, validador, 2 logs y JSON), exit 0.
- **Correspondencia resultados ↔ archivos:** los 5 nombres de `pruebas-linux.log` = tabla del INFORME = métodos de `validar.Publication`; los 2 de `regresiones-linux.log` = comandos del INFORME; `resultados-linux.json` = 13 casos = tabla de campaña; `status: PASS_LIMITED`, `scratch_cleanup: PASS`, `C7: NOT_EXECUTED` coherentes. (I-5: el JSON no lleva marca de tiempo — la corrida nueva y una copia en el mismo entorno serían byte-idénticas; ambas son consistentes con la evidencia.)

## 8. Hallazgos y veredicto

**Críticos: 0. Altos: 0.**

| ID | Severidad | Hallazgo | Evidencia |
|---|---|---|---|
| **B-1** | **Baja** | `validar.py:3` importa `pathlib.UnsupportedOperation`, **no disponible en Python 3.11.2** (sandbox) → `ImportError` al importar, sin ejecutar nada. En el entorno declarado de la entrega (3.14.4) funciona (logs + mi reproducción con shim). Limita la reproducibilidad de la validación en Pythons antiguos; no afecta al producto ni a los entornos declarados. | ImportError reproducido; `python3 -c "from pathlib import UnsupportedOperation"` falla en 3.11.2 |
| **I-1** | Informativa | El temporal es visible con nombre oculto (`.c4-wav-*`) durante la operación; el **destino** nunca muestra parcialidad (eso es lo testado). Patrón coherente con `.c456-*` del publicador. | §3 |
| **I-2** | Informativa | Fuga teórica de descriptor si `os.fdopen` fallara antes de enlazar el `with` (unlink igual se ejecuta). | §3 |
| **I-3** | Informativa | Si el `unlink` de limpieza fallara, enmascararía la excepción original (clase R2 ya conocida). | §3 |
| **I-4** | Informativa | Padre abierto sin `O_NOFOLLOW` ni re-`samestat` (resolución única + ancla al inode), a diferencia de `publicacion.staging`. Comportamiento documentado por la prueba de anclaje. | §5 |
| **I-5** | Informativa | `resultados-linux.json` sin marca de tiempo: corrida vs copia indistinguibles (consistentes ambas). | §7 |
| **I-6** | Informativa | Guardia `.`/`..` (L348) inalcanzable para entradas `Path` (pathlib las normaliza) — defensa en profundidad; el caso `path='.'` real acaba en `EEXIST` seguro (sonda propia). | §2 |
| **I-7** | Informativa | El H-1 previo de la campaña (`extractall(filter=…)`, Python <3.11.4) **sigue vigente** (el runner no se tocó): reproducido de nuevo al correr la campaña. No es regresión de este commit; ya informado en `74d9e7b8`. | §6 |
| **NOT_EXECUTED** | — | Ejecución en Termux/Android de este exportador; audio real/MVSEP/C7; durabilidad (no reclamada). | §4, §6 |

### Veredicto: **PASS_LIMITED**

**PASS** en las diez comprobaciones obligatorias dentro del alcance Linux: padre y alcance exactos; `write_verified()` revisado línea a línea con imports correctos y sin fallback; atomicidad, colisión sin sobrescritura, limpieza y cierre verificados por pruebas reproducidas + sondas propias + mutación detectada; anclaje al descriptor sin ruta inesperada; 5 focalizadas + 2 regresiones + 13 casos de campaña **reproducidos PASS** (JSON equivalente salvo campos de entorno); sin cambios de algoritmos/DSP/autorización/admisión/`gmpy2==2.2.2`; manifiesto 6/6 y correspondencia completa.

**LIMITADO por:** (1) la compatibilidad Android/Termux es **solo estática** — el nuevo exportador **no se ha ejecutado en Termux** (restricción; evidencia empírica disponible solo para la primitiva vía preflight F-02 del mismo dispositivo); (2) **B-1** (herramienta de validación con suelo de Python no declarado); (3) reproducción en entorno con desviaciones declaradas (shims de stdlib, Python/NumPy/kernel distintos).

## 9. Recomendación

**Dentro del alcance auditado, el cambio es técnicamente correcto y puede pasar a la siguiente etapa.** Para la decisión de Cris/Will sobre ejecución Termux: (a) ejecutar el validador + campaña en el Poco con autorización expresa (ese paso es el que convertiría la compatibilidad estática en demostrada); (b) anotar el suelo de Python de `validar.py` (≥3.14 según la entrega) o hacerlo portable — recomendación, no implementada; (c) mantener el veto de durabilidad y de aislamiento mismo-UID como están declarados. **Arena no autoriza ni ejecuta en Android; la aceptación final corresponde a Cris y al propietario del proyecto.**

## 10. Trazabilidad de citas

Líneas verificadas contra `d18d91cc`/`74d9e7b8` con `git diff`, `sed -n | cat -n`, `grep -n` y lectura completa antes de redactar: `consenso.py` L1-15 (imports), L328-373 (`write_verified` completo), `validar.py` L1-113, `test_consenso.py` (`Execution.test_success_reproducible`, `test_write_failure_isolated`), `test_cierre_c456.py` (campaña, intacta), `SHA256SUMS` (6 líneas). Fuente bionic: `github.com/aosp-mirror/platform_bionic` rama `main` (`libc/include/stdio.h:178,201`, `libc/bionic/rename.cpp:33,37`, `libc/kernel/uapi/asm-arm64/asm/unistd_64.h:269`, `docs/status.md:126`). Preflight F-02 Termux: registro auditable `929783b8` (misma serie de auditorías). Comandos de reproducción en §6.
