# Auditoría Arena — Corrección F‑01 / C456 (barrera de autorización de ejecución revisada)

**Objeto:** commit `e0a948557ec4ff327c4d40dd4b984c41985b5de3` — «Exigir autorización explícita para la ejecución revisada C456»
**Padre directo declarado y verificado:** `86945532ad4a21b4ab71dcb20918f2087c0e0f32` (`git rev-parse e0a94855^` = padre exacto; `rev-list --count` = 1)
**Rama:** `coderabbit/c456-f01-authorization/a1252bd4`
**Diff:**6 archivos, +203/−3 — `revisados.py` (M, +20), `test_cierre_c456.py` (M, +75) y la evidencia `auditorias/integracion_c1_c6/c456_f01/` (INFORME.md, SHA256SUMS, ejecucion.log, validar.sh). Nada más cambia: los motores C1–C6, el certificador, H3 y F‑02/F‑03/F‑04 **quedan intactos** (verificado por `--name-status`).

**Dictamen F‑01: `PASS_LIMITED`** — la corrección satisface el requisito F‑01 tal como fue escrito (confirmación explícita e independiente, por invocación, registrada, `BLOCKED` por defecto); la identidad del propietario **no** se autentica, limitación declarada y propia del mecanismo, no un incumplimiento de F‑01 (§3). Sin hallazgos nuevos en el cambio; F‑02/F‑03/F‑04 siguen abiertos sin tocarse.

##1. Método y entorno

Inspección estática con `git show`/`cat -n` sobre el commit, verificación de manifiestos, reproducción focalizada y una sonda propia. Entorno de reproducción declarado: **Linux x86_64, CPython 3.11.2, NumPy 2.4.6, SoundFile 0.14.0/libsndfile 1.2.2, gmpy2 2.3.2** (venv aislado; la entrega usó CPython 3.14.4/NumPy 2.5.5/gmpy2 2.2.2 — distinto, sin efecto en resultados). Worktree limpio en `/tmp/f01wt` sobre `e0a94855`. Sin audio real, MVSEP, C7, Android/Termux ni campañas históricas completas.

##2. Respuestas a las preguntas obligatorias

**1. ¿La autorización se comprueba antes de abrir/resolver entradas, crear staging, ejecutar DSP o exportar WAV? — SÍ.**
La barrera son las primeras sentencias de `run_reviewed` (`revisados.py` L105‑114): el `if owner_authorization is not expected` (L109) precede a la validación de `variant` (L115), a `Path(...).resolve(strict=True)` de las tres entradas (L117‑118), a `_private_output_parent` (L119), al `TemporaryDirectory` de staging (L124) y a `_execute` (L126, único llamador, que contiene apertura de WAV, DSP y exportación).
*Prueba empírica propia:* llamada sin autorización con rutas de manifiesto/configuración **inexistentes** devuelve el dict `BLOCKED` en lugar de `FileNotFoundError` → `resolve(strict=True)` no se ejecutó. Con el miembro exacto del enum y las mismas rutas inexistentes → `FileNotFoundError` → la barrera era lo único por delante.

**2. ¿Ausencia y cualquier valor inválido producen `BLOCKED` y `NOT_EXECUTED`? — SÍ.**
Rechazo único en L111‑114: `status="BLOCKED"`, `stage="authorization"`, `processing="NOT_EXECUTED"`, `C7="NOT_EXECUTED"`, `branches={}`; motivo `owner_authorization_required` si el valor es ausente/`None` (L112) o `invalid_owner_authorization` para **cualquier** otro valor (presente pero no exacto). Nada se escribe en disco (retorno antes de toda E/S). La prueba helper `assert_authorization_blocked` (test L67‑80) exige el dict exacto.

**3. ¿Puede manifiesto, configuración, registro de procedencia, variable de entorno o llamada anterior conceder autorización? — NO.**
La comprobación lee **únicamente** el parámetro de palabra clave y lo compara por identidad (`is not`, L109):
- *Documentos:* la prueba `test_documentary_fields_cannot_provide_authorization` (test L106‑116) inyecta `owner_authorization="explicit_operator_confirmation"` dentro de manifiesto, configuración y registro → sigue `BLOCKED`. En el código, estos archivos solo se leen en `_execute`, posterior a la barrera.
- *Entorno:* `grep getenv|environ` sobre `revisados.py` → **ninguna** ocurrencia; el módulo no consulta el entorno.
- *Llamadas anteriores:* no hay estado mutable de módulo; `expected` se recalcula por llamada. Prueba propia: segunda llamada sin parámetro tras una vuelve a `BLOCKED`; la prueba `test_authorization_is_per_call…` elimina el parámetro tras un éxito y la siguiente llamada queda bloqueada.
- *Valores «casi» válidos:* cadena idéntica al valor del enum, `True`, `False`, `1`, dict u objeto → todos `invalid_owner_authorization` (prueba L82‑92 y sonda propia); la comparación por identidad de miembro de enum exige importar y pasar el miembro exacto.

**4. ¿Independiente de `admission_mode="reviewed_real"` y exigida en cada invocación? — SÍ.**
Parámetro nuevo, keyword‑only (L105‑106), sin relación con el manifiesto; la prueba `test_authorization_is_per_call_and_does_not_override_admission` (L118‑139) demuestra las dos direcciones: (a) con autorización válida pero `admission_mode` alterado → `ValueError("reviewed_manifest_required")` con `_c4_branch` parcheado para fallar si hay DSP (no llamado, destino inexistente) — la autorización **no reemplaza** la admisión documental; (b) sin parámetro en la llamada siguiente → `BLOCKED`. `_execute` sigue exigiendo `admission_mode=="reviewed_real"` sin cambios. Ambas condiciones son necesarias; ninguna es suficiente sola.

**5. ¿Registro de autorización coherente y sin secretos? — SÍ.**
En éxito: `report["authorization"] = dict(presented=True, mode="explicit_operator_confirmation")` (L127) — se guarda el **valor fijo del enum**, nunca el objeto recibido ni texto libre; se inyecta antes de serializar `report.json` (L128‑130, con readback L131‑132). En rechazo: `dict(presented=<bool>, mode=None)` (L113). Sin tokens, credenciales ni secretos; coherente entre ambos desenlaces. La prueba negativa exige además que valores inválidos **nunca aparezcan** reportados (nombre: `…never_coerced_or_reported`).

**6. ¿Las pruebas demuestran que no se entra en procesamiento ni publicación ante un rechazo? — SÍ.**
`assert_authorization_blocked` parchea `_execute` con `AssertionError("entrada a DSP")` y `publish` con `AssertionError("publicación")`, exige `assert_not_called()` para ambos, el dict exacto, `dest.exists()==False` y cero temporales `.c456-*` (test L67‑80). Cobertura: ausencia, seis valores inválidos, tres campos documentales inyectados, retiro del parámetro tras un éxito, y las dos subpruebas C4/C6 del caso documental. Mi sonda independiente confirma: sin destino creado, sin staging, dict correcto.

**7. ¿Ruta alternativa, llamada indirecta o defecto de interfaz que evite la barrera? — NO dentro de la ruta revisada; observaciones fuera de su alcance (INFO).**
- `_execute` tiene **un único** llamador (`revisados.py` L126, dentro de `run_reviewed`); `run_reviewed` no tiene otros llamadores productivos (solo pruebas); la barrera es la primera sentencia y el parámetro es keyword‑only (imposible de omitir por desplazamiento posicional).
- *INFO‑1:* código dentro del proceso puede invocar `_execute` directamente o componer `admit_c4_manifest` + `render_admitted_branch` (funciones con guion bajo o de composición). Es la misma clase que la limitación declarada de pasar el miembro del enum a mano: la barrera es una **decisión de API**, no un sandbox — el propio informe de la entrega lo declara («impide que código con acceso al proceso proporcione deliberadamente ese miembro» como algo que **no** garantiza).
- *INFO‑2:* la CLI nativa C4 y `run_synthetic` siguen gateando por la bandera declarada `synthetic_fixture` (`consenso_4/consenso.py` L424‑425; `consensos.py` L290‑291) — es la puerta documental de la **ruta sintética**, preexistente y distinta de la ruta revisada; F‑01 nunca la cubrió.

**8. ¿Satisface F‑01 o solo evita activaciones accidentales? — Satisface F‑01 (más abajo, §3), y va más allá de lo accidental.**
Más allá de lo accidental porque ni documentos, ni entorno, ni llamadas previas, ni cadenas/booleanos con el texto correcto pueden satisfacerla: exige un acto deliberado de importar y pasar el miembro exacto en cada invocación. No autentica identidad (§3).

##3. Distinción crítica: confirmación explícita vs identidad autenticada

**Qué exigía F‑01 originalmente** (auditoría previa `1fc5b344`, §5.2, texto literal): *«exigir en `run_reviewed()` un parámetro de autorización explícito e independiente (p. ej. `owner_authorization=` con valor literal/credencial verificable contra el registro de revisión), registrar su presencia en `report.json`, y rechazar por defecto (`BLOCKED`) sin él; mantener `admission_mode` como condición necesaria pero no suficiente»*.

Desglose del remedio mínimo en su texto:
1. parámetro `owner_authorization=` **explícito e independiente** → **implementado** (keyword‑only, enum propio, identidad por miembro; L105‑109);
2. «valor literal/**credencial verificable contra el registro**» → introducido como **ejemplo ilustrativo** («p. ej.»), no como requisito mandatorio; la implementación eligió el literal (miembro de enum) — la variante «credencial verificable» no estaba exigida;
3. registrar su presencia en `report.json` → **implementado** (L127);
4. `BLOCKED` por defecto sin él → **implementado** (L111‑114, además `NOT_EXECUTED`);
5. `admission_mode` necesario pero no suficiente → **implementado y probado** (test L127‑139).

**Determinación: F‑01 exigía una confirmación explícita e independiente, no una autenticación verificable del propietario.** El propio título del hallazgo («autorización **explícita** separada de la admisión documental») y su párrafo de protección mínima definen una decisión explícita por invocación; la autenticación de identidad nunca se formuló como requisito.

**Qué garantiza realmente el mecanismo (`ReviewedAuthorization.OWNER_APPROVED_THIS_RUN`, L23‑26):**
- una decisión **deliberada, por invocación, en el límite de la API**, imposible de satisfacer con documentos, entorno, estado previo o valores accidentales/falsados por cadena;
- separación respecto de la admisión documental (ambas exigidas);
- fail‑closed total: `BLOCKED` + `NOT_EXECUTED`, sin E/S, sin staging, sin publicación;
- registro no sensible en el informe (valor fijo del enum).

**Qué NO garantiza:**
- **que el aprobador sea el propietario** (autenticidad de identidad): cualquier código con acceso al proceso puede importar el miembro y pasarlo; no hay credencial, firma ni verificación contra el registro de revisión;
- consentimiento fuera de la API ni resistencia a código malicioso en proceso.

Esta limitación está **declarada en el propio código** (docstring L24: «Confirma la intención del llamador; no acredita su identidad») y en el INFORME de la entrega. Conforme a la instrucción del encargo, **no se convierte en defecto**: no era requisito de F‑01. Queda como frontera de garantía que la dirección técnica debe conocer si en el futuro exige identidad autenticada (mecanismo aparte, p. ej. credencial firmada verificable contra el registro — recomendación, no implementada aquí).

##4. Evidencia reproducida y comandos

**SHA‑256 publicados (`c456_f01/SHA256SUMS`) —5/5 verificados** contra los bytes del commit (`git show e0a94855:<f> | sha256sum`):
`revisados.py ec403acf…`, `test_cierre_c456.py 2cabc0c4…`, `INFORME.md 6398ae87…`, `validar.sh 6df6738c…`, `ejecucion.log 108d7282…`.

**Reproducción con el script publicado (misma selección que la entrega):**
- **4 pruebas nuevas → `Ran 4 … OK`** (0,570 s): `test_valid_documentary_admission_is_not_execution_authorization`, `test_invalid_authorization_is_never_coerced_or_reported`, `test_documentary_fields_cannot_provide_authorization`, `test_authorization_is_per_call_and_does_not_override_admission`.
- **12 regresiones focalizadas → `Ran 12 … OK`** (8,630 s):7 de `test_cierre_c456` (C4/C6 revisadas, rechazo de guía, colisión, fallo de exportación, destinos enlazados/solapados, C5 certificada) +5 de `test_consensos.Integration` (despacho C4, puente C6, C1 ambos variantes, C2, C3). Total **16/16 PASS, exit0**. Cero FAIL; los `BLOCKED` observados son los estados negativos esperados de los casos de prueba.

**Sonda independiente propia** (fixtures sintéticos en directorio temporal; sin reproducción de la suite): los seis comportamientos del §2 (rechazo sin E/S con rutas inexistentes, cadena falsa, `True`, dict, paso de barrera con miembro exacto → `FileNotFoundError` posterior, y ausencia de estado entre llamadas) verificados fuera de las pruebas del candidato.

```sh
git rev-parse e0a948557ec4ff327c4d40dd4b984c41985b5de3^        # = 86945532…
git diff --name-status 86945532…e0a94855…                       # 6 archivos, F-02/03/04 intactos
git show e0a94855:auditorias/integracion_c1_c6/c456_f01/SHA256SUMS | sha256sum -c   # (tras extraer)
git show e0a94855:experimentos/integracion_c1_c6/revisados.py | grep -n 'getenv\|environ'  # vacío
git worktree add --detach /tmp/f01wt e0a94855…
cd /tmp/f01wt && PYTHON=<venv> bash auditorias/integracion_c1_c6/c456_f01/validar.sh
# → Ran 4 … OK ; Ran 12 … OK ; exit 0
```

##5. Hallazgos

| ID | Gravedad | Hallazgo | Rutas/líneas |
|---|---|---|---|
| — | — | **Sin hallazgos nuevos** en la corrección F‑01: las8 preguntas se responden de forma satisfactoria y la evidencia se reprodujo | — |
| INFO‑1 | INFO | La barrera es una decisión de API, no un sandbox: código en proceso puede llamar a `_execute` (privado por convención) o componer `admit_c4_manifest`+`render_admitted_branch`; misma clase que la limitación de identidad declarada | `revisados.py` L126; `preparacion.py` L196 |
| INFO‑2 | INFO | La ruta sintética nativa sigue gateando por `synthetic_fixture` declarado (puerta documental preexistente, fuera de F‑01) | `consenso_4/consenso.py` L424‑425; `consensos.py` L290‑291 |
| F‑02/F‑03/F‑04 | LOW (heredados) | Sin cambios, tal como exigió el encargo: TOCTOU fd en ruta C5; excepciones de entrada de `run_reviewed` sin `failure.json`; `render_admitted_branch` asume config validada | `sintesis.py` L365/L371; `revisados.py` L117‑119 (excepciones posteriores a la barrera); `consenso_4/consenso.py` L356 |

**Cambio mínimo restante:** ninguno exigible para F‑01. Solo si la dirección técnica eleva el requisito a **identidad autenticada** (más allá de lo pedido en F‑01) sería necesario un mecanismo aparte con credencial verificable contra el registro de revisión — recomendación futura, no implementada.

##6. Confirmaciones

- **No se ejecutó audio real ni archivos musicales del usuario:** todas las pruebas usan fixtures WAV generados artificialmente en directorios temporales; mi sonda usó rutas sintéticas inexistentes/temporales.
- **No se ejecutó MVSEP, C7 ni pruebas Android/Termux** (`C7="NOT_EXECUTED"` verificado en los informes generados; ninguna prueba de esa selección los invoca).
- **No se repitieron campañas históricas completas** — solo las16 pruebas focalizadas autorizadas (4+12).
- **No se modificó código, contratos ni documentación:** el commit bajo auditoría es de CodeRabbit; esta entrega solo añade este informe en una rama propia con padre `e0a94855`. **F‑02, F‑03 y F‑04 no se tocaron.**
- No se basa el PASS en el informe de CodeRabbit: todas las afirmaciones proceden de inspección propia con líneas verificadas, verificación de SHA‑256 y reproducción independiente.

---
*Auditoría independiente Arena — F‑01/C456. Dictamen = revisión técnica; la decisión operativa (incluida cualquier exigencia futura de identidad autenticada) corresponde a la dirección técnica.*
