# Auditoría independiente Arena — Registro de cierre del preflight F-02 en Termux (`929783b8`)

- **Repositorio:** `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`
- **Commit auditado:** `929783b8dadbbab5834f4b4c177791df63afbb27`
- **Padre directo verificado:** `929783b8^ = 5e5e830dd2ae274c10a192ab0051cd69a7fadabc` (**exacto**, coincide con el padre declarado)
- **Rama publicadora del commit:** `coderabbit/c456-f02-termux-evidence/a1252bd4` (punta = `929783b8`, verificada con `git ls-remote`)
- **Objetos de referencia:** paquete ejecutado `f594663f96ffa6c82edf95aee95ebc77691dde72`; candidato C456 `5633ffbea8ed20a992a0db51ad44d451dea225d9`; árbol de referencia `864b16cc21221a5ce5fe5b966b4b8b4f6024c615`
- **Alcance:** 5 puntos del encargo (identidad, fidelidad del JSON, distinción de actores, alcance del PASS, manifiesto)
- **Dictamen:** **PASS_LIMITED** (§6)

## 0. Método y restricciones

Rol: auditor independiente, solo lectura. Restricciones cumplidas: **no se reejecutó el preflight ni pruebas en Termux**; no se ejecutó audio, síntesis, MVSEP ni C7; no se modificó código, contratos ni matriz; sin merges ni operaciones Git destructivas; ningún dictamen más amplio que la evidencia disponible. Trabajo en worktree aislado `/tmp/f02twt` (HEAD `929783b8`, limpio). Todas las citas con línea exacta verificadas con `grep -n`/`sed`/`git show` antes de redactar.

## 1. Identidad del commit y del padre

```text
$ git log --format="%H %P" -1 929783b8dadbbab5834f4b4c177791df63afbb27
929783b8dadbbab5834f4b4c177791df63afbb27 5e5e830dd2ae274c10a192ab0051cd69a7fadabc
```

- **Padre directo = el declarado, exacto.** Cadena completa verificada: `…→5633ffbe→f594663→7887bb4→14a5959→5e5e830→929783b` (todos los objetos fetchados y resueltos).
- El registro nace en `5e5e830` ("Registrar el preflight F-02 de Termux y los pendientes C456": A `CIERRE…md`, A `SHA256SUMS_CIERRE`, M `INFORME.md`; padre `14a5959b`) y se corrige en `929783b` ("Precisar la evidencia del preflight F-02 de Termux", co-authored coderabbitai).
- `14a5959b` **es ancesto** de `929783b8` (`git merge-base --is-ancestor`) y es la punta de `coderabbit/c456-f02-termux-preflight/a1252bd4` — coherente con la trazabilidad del registro (L31).

## 2. Archivos y cambios examinados

**Diff del commit auditado (limitado al registro y su manifiesto):**

```text
$ git show --name-status --format="" 929783b8
M  auditorias/integracion_c1_c6/c456_f02_termux_preflight/CIERRE_F02_TERMUX_Y_PENDIENTES_C456.md
M  auditorias/integracion_c1_c6/c456_f02_termux_preflight/SHA256SUMS_CIERRE
2 files changed, 20 insertions(+), 9 deletions(-)
```

**Exactamente 2 ficheros, ambos en el dir del expediente** — el alcance pedido se cumple. Contexto examinado (en el árbol de `929783b8`, sin modificar): `INFORME.md`, `SHA256SUMS`, `preflight.py`, `vendor/experimentos/consenso_1/adaptador_termux.py`, `vendor/experimentos/integracion_c1_c6/publicacion.py`, y el diff de creación en `5e5e830`. Linaje `5633ffbe→929783b8` completo: **sin cambios de producción fuera del dir `c456_f02_termux_preflight/`** (`git diff --name-status 5633ffbe 929783b8`), confirmando "No se ha cambiado ningún archivo de producción" (INFORME L21).

**Contenido del diff (corrección):** el registro pasa de "salida resumida aportada" a "salida JSON completa en la conversación"; la fila API/kernel pasa a "Valores del script: `android_api: 24`; `kernel: 16`" con no-equiparación explícita; se añaden los valores individuales de `published`, `reference_commit/reference_tree`, los párrafos de distinción de actores (CodeRabbit/Arena) y la trazabilidad; el manifiesto de cierre actualiza **solo** la línea de hash del propio registro (`d7e0b8c0…→9060ae87…`), manteniendo la de `INFORME.md`.

## 3. Verificaciones realizadas y evidencias

### P1 — Descendencia y alcance del cambio → **VERIFICADO** (§1, §2)

### P2 — Fidelidad del registro al JSON de Will → **VERIFICADO para los campos exigidos; parcial en general (§6 L2)**

| Campo exigido | En el registro | Verificación |
|---|---|---|
| Siete controles `PASS` | L18: `collision, dependencies, descriptor, environment, publish, publisher_cleanup, scratch_cleanup` — los 7 | Coinciden con el set del script (`preflight.py:59-60`, `dict.fromkeys` de exactamente esos 7) |
| `device: 65100`, `inode: 2281280`, `size: 40` | L20, literal | Coinciden con el encargo |
| SHA-256 de `published`: `1904b7d0…a63c` | L20, literal | Cadena idéntica al encargo (32 bytes hex) |
| `reference_commit` / `reference_tree` | L21: `5633ffbe…` / `864b16cc…` | `preflight.py:15-16` (`BASE`/`TREE`) los contiene idénticos; y **verificado en Git**: `git rev-parse 5633ffbe^{tree}` = `864b16cc21221a5ce5fe5b966b4b8b4f6024c615` ✓ |
| `android_api: 24`, `kernel: 16`, sin equiparar con Android 16 | L16: "Valores del script… **no se equipara** con la versión comercial Android 16"; L13 "Android 16 **según Will**" | Explícito, sin equiparación; `preflight.py:52-53,70` emite esos campos |
| `status: PASS`, `exit=0`, `collision_errno: 17` (`EEXIST`) | L17, L19 | Internamente consistente con el protocolo del script (`preflight.py:118-119` exige `errno.EEXIST`) y con INFORME L111 (`0/PASS`) |

**No verificado:** el JSON íntegro original de Will no está en el expediente (el propio registro lo lista como pendiente "Baja", L52), por lo que la fidelidad campo-a-campo solo es comprobable para los campos listados arriba — todos coinciden. La ejecución del dispositivo **no se reejecutó** (restricción) → sus valores se aceptan como testimonio atribuido, no como reproducción propia (§6).

### P3 — Distinción de actores → **VERIFICADO**

- **Ejecución de Will:** L9 "Will lo ejecutó en su Poco X6 Pro y compartió la salida JSON completa en la conversación"; L13 "Android 16 según Will".
- **Cotejo estático de CodeRabbit:** L23 "Verificación estática de CodeRabbit… **CodeRabbit no ejecutó el preflight ni verificó de forma independiente la ejecución en el dispositivo**", y el SHA-256 de `published` queda atribuido como "el valor aportado por Will" (no como verificado).
- **Auditoría Arena:** L25 "**Auditoría independiente de Arena: pendiente** para esta evidencia de Termux" — verdadero en `929783b8`; esta entrega lo satisface **sin modificar** el registro (línea histórica conservada).

### P4 — Alcance del PASS → **VERIFICADO (sin ampliaciones)**

- L9: "**PASS — preflight específico F-02 en Termux**" (acotado al preflight).
- L35: `dependencies: PASS` = carga del publicador y adaptador empaquetados, "**no verifica las dependencias científicas**"; el ensayo "**no cubre** la publicación dual WAV, las rutas de síntesis, la sustitución concurrente del directorio en el dispositivo, la durabilidad ante pérdida de energía ni otros dispositivos o montajes".
- L39: el PASS "**no cambia el `PASS_LIMITED` sintético de C5** ni acredita una suite Termux completa; tampoco resuelve el issue #2 de `linkat`" (issue #2 existe y está OPEN, verificado con `gh issue view 2`); estados C1–C4/C6 conservados, C7 `NOT_EXECUTED`.
- L41: los **6+11 PASS en Linux** se presentan como "evidencia del candidato, no una ejecución en Termux"; "El preflight de Will no volvió a recorrer F-01, F-03 ni F-04" (coherente con mi propia reproducción previa: 17/17 OK).
- L55: "Pruebas adicionales, síntesis, audio real, MVSEP y C7: `NOT_EXECUTED`… **C456 no se declara validado acústicamente ni integrado en producción**".
- El registro **no** reclama validación acústica en ningún punto.

### P5 — Manifiesto de cierre ↔ documentos publicados; sin hashes no comprobados presentados como verificados → **VERIFICADO**

```text
$ cd auditorias/integracion_c1_c6/c456_f02_termux_preflight && sha256sum -c SHA256SUMS_CIERRE
CIERRE_F02_TERMUX_Y_PENDIENTES_C456.md: OK      (9060ae87…87537)
INFORME.md: OK                                  (1e606874…100d4)
EXIT=0
```

- **2/2 correctos** en el árbol de `929783b8`: el manifiesto de cierre corresponde exactamente a los dos documentos que publica el commit, con el hash del registro ya actualizado por el propio commit.
- **Atribución honesta:** L23 distingue "el valor aportado por Will" (JSON, no verificado) de "el manifiesto de cierre verifica los documentos del expediente" (verificado). Ningún hash de ejecución se presenta como comprobado por el registro.
- **Manifiesto original `SHA256SUMS`:** cubre los 4 archivos del paquete `f594663f` salvo a sí mismo (5 ficheros en ese commit; 4 listados) — claim de INFORME L119 verificado. Ejecutado **contra el paquete `f594663f`**: **4/4 OK, EXIT=0**; auto-hash del manifiesto = `d02a271e…0377cc`, idéntico al que exigen los bloques de instrucciones (INFORME L74/L100). Ver hallazgo **H-1** para el comportamiento en el árbol de `929783b8`.
- **Identidades Git enlazadas, todas verificadas como objetos:** `5633ffbe` (árbol `864b16cc` ✓), `f594663f` (padre = `5633ffbe` ✓), `14a5959b` (ancestro ✓, punta de la rama preflight ✓), `0404e77b` (commit existe; **no** es ancesto de `929783b8` — "línea de historial distinta" L39 ✓), rama `coderabbit/c456-f02-f04/a1252bd4` = `5633ffbe` ✓, enlaces relativos (`INFORME.md`, `../c456_f02_f04/INFORME.md`) existen ✓.

### Verificaciones complementarias (claim del propio expediente)

- **Vendor:** `vendor/…/publicacion.py` **byte a byte** igual al blob de `5633ffbe` (`cmp` OK, hash `1d618b02…` en ambos); `vendor/…/adaptador_termux.py` = extracto literal — la instrucción del Bloque A (`sed -n '5p;9p;23,26p;105,118p' | cmp`) da **CMP OK**, y `class Rejected`/`publish` son idénticos al original (solo difieren líneas finales en blanco). INFORME L21 describe esto con exactitud.
- **`preflight.py` (estático, sin ejecutar):** `ast.parse` OK; `verify_parent()`/`failure_report()` en L104/L108/L116; chequeo `EEXIST` L119; limpieza L126; `BASE`/`TREE` L15-16. Coincide con lo descrito en registro L35 e INFORME §"Qué comprueba".
- **Cadena de verificación de entrega** (INFORME L117-119): identidad padre/árbol, comparación de fuentes, hashes y sintaxis — **re-verificados todos** por esta auditoría con los resultados anteriores.

## 4. Hallazgos por severidad

**Severidad Alta: 0. Severidad Media: 0.**

| ID | Severidad | Hallazgo | Estado |
|---|---|---|---|
| **H-1** | **Baja** | `sha256sum -c SHA256SUMS` ejecutado **en el árbol de `929783b8`** da `INFORME.md: FAILED` (el manifiesto espera `79fb6e15…`, hash del INFORME de `f594663f`; el actual es `1e606874…`). Causa: `SHA256SUMS` se creó en `f594663f` y no se actualizó cuando el INFORME se modificó en `7887bb4`/`14a5959b`/`5e5e830`. **Mitigación verificada:** INFORME L42 lo declara explícitamente ("Su `SHA256SUMS` verifica los cuatro archivos de ese commit… no verifica el texto de este informe actualizado. El manifiesto original permanece intacto") y las instrucciones siempre descargan el paquete `f594663f` antes de verificar — ahí es **4/4 OK**. No es un over-claim (un manifiesto que falla no presenta nada como verificado); es un ámbito que se documenta fuera del propio manifiesto. | Documentado; sin acción correctiva en este commit |
| **H-2** | Informativa | El JSON íntegro de la ejecución de Will no está en el expediente → fidelidad campo-a-campo no comprobable más allá de los campos exigidos (todos coinciden); el propio registro lo lista como pendiente (L52). | Declarado como no verificado |
| **H-3** | Informativa | La línea "Auditoría independiente de Arena: pendiente" (L25) era verdadera en `929783b8` y queda como registro histórico; esta entrega la satisface sin modificar el archivo. | Resuelto por esta auditoría |
| **H-4** | Informativa | Topología de ramas: el registro original vive en `…termux-closure…` (punta `5e5e830`), la corrección en `…termux-evidence…` (punta `929783b8`), la base en `…termux-preflight…` (punta `14a5959b`). La frase L31 ("Base y padre del registro original: `14a5959b`, rama `…preflight…`") es correcta en ese sentido (padre de `5e5e830` = `14a5959b`); se anota para evitar leerla como pertenencia del registro a esa rama. | Aclaración |

## 5. Reproducibilidad de esta auditoría

```text
git fetch origin 929783b8dadbbab5834f4b4c177791df63afbb27
git worktree add --detach /tmp/f02twt 929783b8
cd /tmp/f02twt
git rev-parse 929783b8^                                  # = 5e5e830d…
git show --name-status 929783b8                           # 2 ficheros (registro + manifiesto)
cd auditorias/integracion_c1_c6/c456_f02_termux_preflight
sha256sum -c SHA256SUMS_CIERRE                            # 2/2 OK
git archive f594663f <dir> | tar -x -C /tmp/pkgchk        # allí: sha256sum -c SHA256SUMS → 4/4 OK
git rev-parse 5633ffbe^{tree}                             # = 864b16cc…
git diff --name-status 5633ffbe 929783b8                  # sin cambios fuera del dir preflight
git show 5633ffbe:…/adaptador_termux.py | sed -n '5p;9p;23,26p;105,118p' | cmp - vendor/…/adaptador_termux.py  # OK
git show 5633ffbe:…/publicacion.py | cmp - vendor/…/publicacion.py                                            # OK
python3 -c "import ast; ast.parse(open('preflight.py').read())"                                               # OK
git ls-remote origin coderabbit/c456-f02-termux-evidence/a1252bd4   # = 929783b8
gh issue view 2 --repo Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB       # OPEN (linkat)
```

## 6. Dictamen

**PASS_LIMITED.**

**PASS** en los puntos verificables: identidad del commit y padre exactos; cambio limitado al registro y su manifiesto; valores del JSON exigidos presentes y coherentes con el script (`preflight.py`) y con Git (`reference_tree` comprobado); distinción neta Will/CodeRabbit/Arena; PASS acotado al preflight sin extrapolaciones (dependencias científicas, WAV dual, síntesis, durabilidad, otros dispositivos, C7, acústica: todo explícitamente excluido); manifiesto de cierre 2/2 verificado; ningún hash de ejecución presentado como verificado; sin cambios de producción en todo el linaje.

**LIMITADO por:**

1. **Ejecución no reejecutada** (restricción del encargo): los valores de dispositivo (`device`, `inode`, `size`, SHA-256 de `published`, `status`, `exit`) se aceptan como **testimonio atribuido a Will**, no como reproducción independiente de esta auditoría. Lo verificable (coherencia interna con el protocolo del script y con los hashes del expediente) está verificado.
2. **JSON íntegro ausente del expediente** (H-2): fidelidad campo-a-campo limitada a los campos del encargo, todos coincidentes.
3. **H-1** (manifiesto original con ámbito `f594663f`, falla en HEAD por diseño documentado).

**Límites explícitos de este dictamen:** no cubre — y no debe leerse como — reejecución en Termux/Android, validación de dependencias científicas, publicación dual WAV, rutas de síntesis, integración C456, audio real, validación acústica, durabilidad ante pérdida de energía, carreras concurrentes ni otros dispositivos/montajes; no modifica la matriz histórica ni los estados C1–C7; no resuelve el issue #2 (`linkat`); no emite PASS sobre el preflight en sí más allá de lo que la evidencia documental permite. La aceptación final corresponde a **Cris y al propietario del proyecto**.

## 7. Trazabilidad de citas

Todas verificadas contra `929783b8` (worktree limpio) con `grep -n`/`sed -n`/`git show`/`cat -n` antes de redactar. Registro (`CIERRE_F02_TERMUX_Y_PENDIENTES_C456.md`): L9, L13, L16-L21, L23, L25, L31, L35, L39, L41, L52, L55. `INFORME.md`: L9, L21, L42, L74, L100, L111, L117-L119. `preflight.py`: L15-16, L52-53, L59-60, L70, L104, L108, L116, L118-119, L126.
