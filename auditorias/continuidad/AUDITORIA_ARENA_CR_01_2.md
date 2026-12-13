# Auditoría independiente CR-01.2 — Matriz contractual de los seis consensos

**Auditor:** sesión Arena.ai · **Fecha:** 2026-12-13 (UTC)
**Alcance:** auditoría documental estática. Sin ejecución de código, motores, audio ni pruebas sintéticas.
**Dictamen:** **APTO CON OBSERVACIONES** — 0 CRÍTICOS · 0 MAYORES · 3 MENORES NUEVOS · 4 INFORMATIVOS

---

## 1. Dictamen general

Las tres observaciones mayores de la auditoría CR-01.1 quedaron **corregidas de forma sustantiva, no nominal**. Las ocho menores se atendieron en siete casos de forma completa y en uno (A-10) de forma parcial, con pérdida de una condición de degeneración.

No se detectaron errores nuevos que alteren el significado contractual, no se cerró artificialmente ninguna discrepancia abierta y no se inventó ninguna equivalencia entre investigaciones. Los defectos residuales son de precisión referencial y de fidelidad de matiz; **ninguno impide la aprobación documental**, pero deben quedar registrados para corrección editorial.

---

## 2. Identificación exacta de CR-01.2 y SHA auditado

| Objeto | Valor |
|---|---|
| Documento auditado | `auditorias/continuidad/CR_01_MATRIZ_CONTRACTUAL_SEIS_CONSENSOS.md` |
| Repositorio | `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB` |
| Commit | `3b11d63b35cde3fa33298c28a8673815e3eaa919` |
| Padre | `17f9906686970f0b47df3161fa9a2edc7e6f8522` (CR-01.1) |
| Blob SHA | `afd186fe160ffc7ab201270ce5eb438fbbf040e7` |
| Tamaño | 67 961 B / 121 líneas |
| Fecha del commit | 2026-12-13T22:38:55Z |
| Mensaje | `Incorporar auditoría de Arena a la matriz CR-01.2` |

Blob recalculado localmente con `git hash-object` y contrastado con la API: **coincide**. Rama: `coderabbit/respond-spanish-greeting/a1252bd4`.

**Fuentes primarias** — `Yasuken1986/G-mini_v2` @ `9025a4e951763216c53e8af00cd30da59b5886ac`. Los siete documentos se citan apuntando exclusivamente a ese SHA (212 enlaces verificados, ninguno a otra revisión).

**Auditoría previa** — `AUDITORIA_ARENA_CR_01_1.md` @ `dc3f38bd406ca9ccfa483779145663d9cbc035fa`, enlazada correctamente desde §1.

---

## 3. Resultado individual de las tres observaciones mayores

### C-01 / D-01 — Contradicción documental y lógica de secuencia de I2 → **CORREGIDA**

**Verificación contra fuente**
- Índice: `IDX L4` define Opción C como cierre individual antes de iniciar la siguiente línea; `IDX L15` declara I2 `aprobado documentalmente`. ✓
- I2: `L7` mantiene `en investigación` con cierre «pendiente de aprobación»; `L345` exige aprobación explícita antes de iniciar I3; `L346` declara I3 «pendiente (no iniciada; bloqueada hasta cierre formal de Investigación 2)». ✓
- I3 `L8`, I4 `L8`, I6 `L10` presentan I2 como `aprobado documentalmente` / predecesora cerrada. ✓

**Qué hace CR-01.2**
Sustituye la formulación de CR-01.1 («¿qué texto requiere actualización editorial?») por una lectura estructural: **E** los tres bloques citados, **D** «dentro de la misma revisión, la secuencia Opción C figura simultáneamente como bloqueada y como ya superada», **P** «mantener abierta la discrepancia hasta resolución formal; la matriz registra los estados de cada fuente sin decidir cuál prevalece».

**Valoración**
- Conserva los estados contradictorios sin resolverlos. ✓
- No transforma la discrepancia en una aprobación inexistente: la matriz no afirma que I2 esté aprobada ni que I3 esté desbloqueada. ✓
- La deducción es la correcta: el problema es de secuencia lógica, no de redacción. ✓
- Referencias de línea verificadas una a una contra el SHA fijado. ✓

**Observación:** ninguna. C-01 cerrada.

---

### C-02 / D-12 — Referente `prior_weights` de I4 hacia I1 → **CORREGIDA**

**Verificación contra fuente**
- I4 `L382`: «con K < 3 en modo ciego se suspende o degrada determinísticamente a `prior_weights` de Inv. 1». ✓
- **I1 no define `prior_weights`.** Su §6.2 (`L276–287`) declara `weighting_scheme` con `arithmetic | static | frequency_bands | time_smooth | time_frequency` y el bloque `weights`. Búsqueda exhaustiva en I1: **0 apariciones** de la clave. ✓
- La clave `prior_weights` sí existe formalmente en I2 `L254` (π_k > 0), I3 `L383` (π_k(b) > 0, uniforme 1/K por defecto) e I4 `L396` (π(b)). ✓
- I3 `L401` declara el fallback a π_k(b) como «equivalente a promedio ponderado estático de Investigación 1». ✓

**Qué hace CR-01.2**
Registra la inexistencia en I1, la existencia en I2/I3/I4, y formula la equivalencia como **D**: «podría haber equivalencia conceptual con `weights` bajo el esquema `arithmetic` si el prior es uniforme, o bajo `static` si el vector fijo declarado coincide». Añade expresamente: «La matriz no establece una equivalencia contractual general ni importa una configuración de otra investigación».

**Valoración**
- No inventa equivalencia automática con `weights`, `arithmetic` o `static`: la marca como deducción condicionada, no como mandato. ✓
- La condición enunciada es técnicamente correcta: `arithmetic` ⇒ wₖ = 1/K (que coincide con π uniforme); `static` ⇒ vector fijo declarado, que sólo coincide si el vector es idéntico. ✓
- La suspensión se mantiene explícitamente como alternativa válida no dependiente del referente: «la suspensión es una alternativa explícita y no depende de esa referencia». ✓
- El asunto **continúa abierto**: **P** «definir el referente y su correspondencia para la degradación; no se selecciona una clave ni se condiciona la alternativa de suspensión». ✓
- La fila I4 de §3 queda coherente: «`prior_weights` de I1, tal como lo enuncia I4, con referente pendiente (D-12)». ✓

**Observación (informativa, I-03):** D-12 no cita I3 `L401`, que ya afirma la equivalencia π_k(b) ≡ promedio ponderado estático de I1. Es un dato de apoyo relevante para quien resuelva la pregunta, y su ausencia no genera error.

---

### C-03 — Tres revisiones numéricas de I5 → **CORREGIDA**

**Verificación contra fuente** (blobs recalculados: `53e7f0a2…`, `19db8001…`, `8648bead…`)
- **PROPUESTA**: §1 H5-C03 voto ponderado · §2 H5-C01 unidades y alcance de estabilizadores · §3 H5-C02 energía finita, entradas inválidas y desbordamiento · §4 Diagnóstico · §5 Correcciones localizadas · §6 Decisiones que requieren aprobación humana. Estado declarado: «propuesta documental pendiente de aprobación». ✓
- **SEGUNDA REVISIÓN**: §1 H5-C01 ratio de magnitud común y ratio complejo · §2 H5-C02 frontera de la fase compleja · §3 Diagnóstico, orden y precedencia · §4 Perfil numérico, presupuesto exacto y rango de energía · §5 Compatibilidad y decisiones pendientes. Estado: «pendiente de aprobación». ✓
- **TERCERA REVISIÓN**: H5-N01 presupuesto de suma compleja exacta · H5-N02 rango del ratio de magnitud · H5-N03 masa intermedia y agotamiento · H5-N04 eventos y atomicidad · H5-N05 rango de energía como restricción de perfil. **Dictamen**: «listo para someter a aprobación documental. Las políticas propuestas aún requieren aprobación humana». Cierre: «listo para revisión y aprobación documental de Cris; la aprobación efectiva y la implementación siguen pendientes». ✓

**Qué hace CR-01.2**
Nueva §8 con tabla de los tres documentos, rango de apartados citado y estado por fila. Establece en **E** que «el contrato principal es I5 en la revisión fijada, con aprobación documental según el índice y su propio cierre» (`IDX L18`, `I5 L349–353`), y que las tres propuestas «se registran como antecedentes pendientes de aprobación humana. Sus fórmulas y reglas todavía no están incorporadas al contrato normativo ni cierran D-05, D-06 o D-07».

**Valoración**
- Las tres propuestas están identificadas con su rango de apartados y su contenido descrito con precisión. ✓
- La tercera se registra como «Lista para someter a aprobación documental según su dictamen; la aprobación humana sigue pendiente». ✓ Exacto.
- **Ninguna se presenta como normativa aprobada.** La separación entre I5 aprobado y anexos pendientes es explícita. ✓
- No se confunde la aprobación del documento principal con la de las adendas. ✓
- La afirmación de que las propuestas «no cierran» D-05/D-06/D-07 es correcta en sentido estricto: una propuesta sin aprobación humana no cierra una discrepancia.

**Observación (informativa, I-04):** §8 no indica qué discrepancia toca cada código H5. Sería útil porque H5-C02 (`magnitude_with_mix_phase` en baja energía, §3 punto 3) incide directamente sobre **D-07**. La omisión no genera error: el lector puede reconstruirlo desde la descripción de materias.

---

## 4. Resultado individual de las ocho observaciones menores

| ID | Observación original | Tratamiento en CR-01.2 | Resultado |
|---|---|---|---|
| **A-03** | Variante 5 de I3 (predictores entrenados / `argmax` bin a bin) omitida | Añadida en la fila I3: «la variante 5 inventariada (predictores entrenados o `argmax` por bin sin regularizar) está desaconsejada para SDV-SDI sin reentrenamiento musical ni regularización» [I3 L110–115] [I3 L107–117] | **CORREGIDA** — fiel a I3 L115, que la clasifica «Baja / Desaconsejada». No la eleva a prohibición ni la omite |
| **A-04** | α-Wiener de I5 y prevención de acoplamiento SDV/SDI | «entre los ratios, la subvariante relativa entre stems (α-Wiener interno) requiere ambos stems del mismo modelo, sin compartir denominador entre `branch_sdv` y `branch_sdi` ni forzar complementariedad» [I5 L135–141] | **CORREGIDA** — coincide con I5 L140, incluida la prohibición de acoplar ramas |
| **A-05** | AP-1 a AP-5 de I6 | Nueva subsección §5 «Anti-patrones de I6 (A-05)» con los cinco, ubicada correctamente en §1.3.C de I6 | **CORREGIDA con salvedad** — ver M-2 y M-3 |
| **A-06** | Distinción de fases y fallbacks de I5 por representación | D-07 reescrita con las cuatro citas explícitas ([I5 L291–293] [I5 L299–301] [I5 L106–114] [I5 L281–283] [I5 L302–305]) y deducción marcada como **D** | **CORREGIDA** — sustituye el vago «no se encuentra» por el texto exacto y una deducción explícita |
| **A-07** | Tres formulaciones de `w_min` en I4 | D-09 recoge §3.4, §4.1 y §6.2: «§3.4 dice `w_min > 0`, §4.1 dice `w_k ≥ w_min ≥ 0` y §6.2 admite `w_min ∈ [0,1/K]`» con las tres citas | **CORREGIDA en contenido** — ver M-1 (etiqueta de apartado errónea) |
| **A-08** | Parámetros STFT de I3 y su remisión a COLA/NOLA de I1 | «§6.3 remite a COLA/NOLA de I1; §6.2 de I3 no declara un bloque propio completo de `stft_params`. Es una remisión documental al contrato de reconstrucción, sin fijar aquí FFT, salto ni ventanas» [I3 L371–400] [I1 L274–281] | **CORREGIDA** — no inventa parámetros; declara la remisión. Verificado: I3 §6.2 no contiene `stft_params` y L400 remite a Inv. 1 |
| **A-09** | `card(A_c(t,f)) ≥ 3` vs. pesos IRLS estrictamente positivos | «el soporte efectivo por celda `card(A_c(t,f)) ≥ 3` se comprueba antes de IRLS. Por separado, los factores de reponderación de Huber IRLS son estrictamente positivos y no redescendentes; la mediana es sólo inicialización comparativa» [I6 L261–271] | **CORREGIDA** — separa correctamente las dos condiciones, tal como I6 L263–269 |
| **A-10** | Mediana / Huber / Tukey ante K=3 heterogéneo | Añadido en la fila I2 con cita a I6 L121 y la advertencia «es la advertencia AP-3 de I6, no una garantía de calidad acústica» [I2 L76–83] [I6 L121] | **CORREGIDA parcialmente** — ver M-2 (pierde la condición MAD=0) |

---

## 5. Errores nuevos detectados

### M-1 · Etiqueta «§4.1» inexistente en I4 · **MENOR**
- **Ubicación en CR-01.2:** D-09, §6.
- **Texto:** «§4.1 dice `w_k ≥ w_min ≥ 0`».
- **Comprobación:** I4 **no tiene apartado 4.1**. Su §4 es «Etapa 4 — Análisis de riesgos» (L318) con seis riesgos numerados y sin subsecciones. La cláusula citada está en **§4, riesgo 1** (L322): «restricción estricta al simplex **w** ∈ Δ_K (wₖ ≥ w_min ≥ 0)».
- **Naturaleza:** error referencial comprobable. El contenido citado es correcto; el rótulo del apartado no.
- **Origen:** heredado de mi propia auditoría CR-01.1, donde también escribí «§4.1/L322». **La imprecisión es mía**, no de CR-01.2; procede corregirla en ambos.
- **Corrección:** sustituir «§4.1» por «§4, riesgo 1».

### M-2 · A-10 pierde la condición de degeneración MAD=0 · **MENOR**
- **Ubicación:** fila I2 de §3.
- **Texto:** «Tukey puede asignarle peso nulo».
- **Fuente (I6 L121):** «**`tukey_biweight`** es redescendente y puede asignarle **peso nulo** (w_k^(T)=0, **especialmente si MAD=0 fuerza σ̂=σ_min**)».
- **Diferencia:** se omite el mecanismo de degeneración. Sin él, «peso nulo» parece una propiedad general de Tukey en K=3, cuando en I6 es un riesgo condicionado a la escala degenerada.
- **Consecuencia:** un lector podría leer Tukey como siempre descartante. I6 §2.1 ya exige σ_min > 0 precisamente por esto; la matriz lo recoge en otros puntos, pero no en esta frase.
- **Corrección:** añadir «(especialmente si MAD = 0 fuerza σ̂ = σ_min)».

### M-3 · AP-4 pierde la atribución de etapa · **MENOR**
- **Ubicación:** §5, subsección anti-patrones.
- **Texto CR-01.2:** «AP-4: Múltiples suavizados o pesos dinámicos rápidos muestra a muestra en `waveform`».
- **Fuente (I6 L122):** «AP-4: Encadenar múltiples suavizados o pesos dinámicos rápidos **de Inv. 3 + Inv. 4** en `"waveform"` muestra-a-muestra».
- **Diferencia:** desaparece la atribución a I3 e I4. El anti-patrón nace de la combinación de ambos, no de cualquiera de ellos por separado.
- **Consecuencia menor:** se pierde la trazabilidad de qué etapas lo originan; el radio de la prohibición queda indeterminado.
- **Corrección:** restituir «de Inv. 3 + Inv. 4».

---

## 6. Observaciones informativas

### I-01 · La subsección de anti-patrones no distingue «prohibido» de «desaconsejado»
El encabezado de §1.3.C de I6 habla de «explícitamente desaconsejados **o prohibidos**», y CR-01.2 afirma «se conserva el alcance de su clasificación». Sin embargo ninguna de las cinco viñetas indica cuál es cada cual. I6 L371 sí establece una prohibición dura para uno de ellos: «rechazar combinaciones prohibidas como **AP-1 `tukey + wiener`**». La afirmación de que se conserva la clasificación no queda materializada para AP-1. No hay contradicción, sólo gradiente sin declarar. Recomendación: anotar «AP-1: configuración con rechazo estático explícito (I6 L371)».

### I-02 · A-11, A-12 y A-13 sin atender (eran informativas)
- **A-11** (declarar el convenio E/D/P al inicio): el convenio sigue en §1; no se elevó a §0. Sin efecto.
- **A-12** (trazabilidad de la propia matriz): **parcialmente atendida** por el nuevo párrafo «Trazabilidad de la revisión» de §1, que enlaza a CR-01.1 y a la auditoría de Arena con commit fijo. Mejora real.
- **A-13** (I1 «líneas base … máscara proyectada»): persiste en §5 sin distinguir `projected_real` de `magnitude_ratio`. I1 L385 sólo dice «máscaras sobre STFT común». Imprecisión de paráfrasis, sin efecto contractual.

### I-03 · D-12 no cita I3 L401
I3 afirma expresamente que el fallback a π_k(b) es «equivalente a promedio ponderado estático de Investigación 1». Es evidencia de apoyo para resolver la pregunta de D-12 y no está recogida.

### I-04 · §8 sin tabla de correspondencia H5 ↔ D-xx
Sería útil para Cris saber qué discrepancia aborda cada propuesta. H5-C02 (§3, punto 3) propone explícitamente el tratamiento de `magnitude_with_mix_phase` con E ≤ E_floor, que es el objeto de **D-07**.

---

## 7. Observaciones que deben permanecer abiertas

Las doce discrepancias D-01…D-12 siguen marcadas **P** en CR-01.2. **Ninguna fue cerrada artificialmente.** Verificado una por una:

| ID | Estado en CR-01.2 | ¿Se cierra? |
|---|---|---|
| D-01 | «mantener abierta la discrepancia hasta resolución formal» | No |
| D-02 | Pregunta sobre perfiles de admisión por ruta | No |
| D-03 | «¿Es Tukey complejo solamente conceptual…? No se añade como opción» | No |
| D-04 | **D** de conservar separadas ambas situaciones | No |
| D-05 | «precisar el dominio y la normalización de los pesos del voto» | No |
| D-06 | «¿Qué estabilizador y unidades corresponden a cada denominador?» | No |
| D-07 | «precisar el tratamiento y diagnóstico de baja energía en `magnitude_with_mix_phase`» | No |
| D-08 | Pregunta sobre esquema de síntesis por ruta | No |
| D-09 | «Se conservan las tres formulaciones sin crear alias ni fijar un rango nuevo» | No |
| D-10 | Pregunta sobre artefactos si una rama se degrada o suspende | No |
| D-11 | «decidir si M_top = K se admite…» | No |
| D-12 | «definir el referente y su correspondencia… no se selecciona una clave» | No |

**Consecuencia:** la matriz no convierte discrepancias documentales en decisiones de diseño. Es el criterio más importante del encargo y se cumple íntegramente.

---

## 8. Referencias verificables a las fuentes originales

Se resolvieron **212 citas de línea** contra los siete documentos fijados en `9025a4e`:

| Documento | Citas | Fuera de rango | Vacías |
|---|---|---|---|
| IDX (README) | 10 | 0 | 0 |
| I1 | 26 | 0 | 0 |
| I2 | 31 | 0 | 0 |
| I3 | 39 | 0 | 0 |
| I4 | 32 | 0 | 0 |
| I5 | 37 | 0 | 0 |
| I6 | 37 | 0 | 0 |
| **Total** | **212** | **0** | **0** |

Advertencia metodológica: **esta comprobación mecánica no sustituye la verificación semántica**. Por eso cada cláusula citada en §3 y §4 de este informe se leyó directamente en la fuente. Se verificaron semánticamente, entre otras: §1.3 de I6 (AP-1…AP-5 con su ubicación §1.3.C), §2.1 y §2.3 de I2, §2.1–§2.2 de I3, §3.4/§4/§6.2 de I4, §1.2.4–§1.2.6 y §6.2–§6.3 de I5, §3.2 de I6 (H3, Caso B), §6.1–§6.2 de I4, §8.3 de I5 y cabeceras de las seis investigaciones.

Las citas a las adendas de I5 apuntan al commit `17f9906` del LAB y sus §1–§6 / §1–§5 / H5-N01–N05 se corresponden con los índices reales de los tres documentos.

---

## 9. Diferencias respecto a la auditoría CR-01.1

| Aspecto | CR-01.1 | CR-01.2 |
|---|---|---|
| Blob | `ea4f8fd9…`, 56 300 B, 90 líneas | `afd186fe…`, 67 961 B, 121 líneas |
| Citas de línea | 184 (135 únicas) | 212 (158 únicas) · +26 nuevas, −3 reformuladas |
| Discrepancias | D-01…D-11 | D-01…**D-12** |
| Secciones | §1–§7 | §1–§8 (+ anexos I5) |
| D-01 | Formulación editorial | Reformulada como contradicción de secuencia |
| D-07 | «No se encuentra una regla equivalente» | Cuatro citas exactas + deducción explícita |
| D-09 | Dos formulaciones de w_min | Tres formulaciones (§3.4, §4.1*, §6.2) |
| Anti-patrones | «excluidos», sin detalle | Subsección con AP-1…AP-5 |
| Anexos I5 | Ausentes | §8 con las tres propuestas y su estado |
| Dictamen | APTO CON OBSERVACIONES (3 MAYORES) | APTO CON OBSERVACIONES (0 MAYORES, 3 MENORES) |

**Pérdida de información:** ninguna. La comparación línea a línea confirma que todos los ejes de §2, las seis filas de §4, las seis filas de §5 y las once discrepancias de CR-01.1 se conservan; los cambios son ampliaciones o reformulaciones.

\* Etiqueta a corregir según M-1.

---

## 10. Confirmación de alcance ejecutado

**Ejecutado**
- Descarga por SHA exacto de CR-01.2, de la auditoría CR-01.1 y de los siete documentos fuente.
- Recálculo de los cuatro blobs SHA-256 de contenido y contraste contra la API.
- Resolución y verificación semántica de 212 citas de línea.
- Lectura directa de las cláusulas de las doce discrepancias y de las once observaciones previas.
- Verificación de la ubicación real de AP-1…AP-5 (I6 §1.3.C) y de los índices de las tres adendas de I5.

**No ejecutado, por restricción expresa**
- Modificación de CR-01.2 o de los documentos originales — **no se tocó ninguno**.
- Implementación o corrección de código.
- Pruebas sintéticas, de estrés o regresiones.
- Ejecución de motores de separación.
- Procesamiento de WAV o audio real.
- Diseño de fichas técnicas de implementación.
- Merges, pull requests, cherry-picks, resets o force-push.
- Modificación de la rama de CodeRabbit ni de `main` de ningún repositorio.

**Archivos modificados:** únicamente `auditorias/continuidad/AUDITORIA_ARENA_CR_01_2.md`. El informe CR-01.1 y `PRUEBA_ACCESO_ARENA.md` permanecen intactos.

---

## 11. Dictamen

# APTO CON OBSERVACIONES

**Justificación.** Las tres correcciones mayores son sustantivas y verificables: C-01 corrige el diagnóstico de la contradicción de secuencia sin resolverla; C-02 documenta la inexistencia de `prior_weights` en I1 sin inventar equivalencia y conservando la suspensión; C-03 registra las tres adendas con su estado real sin presentarlas como normativas. Siete de las ocho menores están plenamente cerradas y la octava lo está en su contenido.

**No procede NO APTO** porque ningún defecto residual altera el significado de las investigaciones, cierra una discrepancia abierta ni introduce un requisito inexistente.

**No procede APTO PARA APROBACIÓN DOCUMENTAL sin más** porque subsisten tres defectos comprobables, todos de precisión: una referencia a un apartado inexistente (M-1), una condición de degeneración omitida (M-2) y una atribución de etapa perdida (M-3). Son correcciones editoriales de una línea cada una.

**Correcciones recomendadas antes de la aprobación (ninguna bloqueante):**
1. M-1: «§4.1» → «§4, riesgo 1» en D-09.
2. M-2: añadir «(especialmente si MAD = 0 fuerza σ̂ = σ_min)» en la fila I2.
3. M-3: restituir «de Inv. 3 + Inv. 4» en AP-4.
4. Opcional (I-01, I-03, I-04): marcar AP-1 como rechazo estático explícito; citar I3 L401 en D-12; añadir correspondencia H5 ↔ D-xx en §8.

**Límites de este dictamen.** Aprobar CR-01.2 en términos documentales **no** autoriza implementación, ejecución, pruebas sintéticas ni validación con audio. Los seis consensos siguen `no ejecutado` / `no evaluado` / `no implementado`. Ningún método queda declarado superior. La aprobación final corresponde a Cris como directora técnica, con la autoridad definitiva reservada al usuario.
