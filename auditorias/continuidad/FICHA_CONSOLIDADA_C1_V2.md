# Ficha consolidada C1 — V2 · Consenso de promedios y ponderaciones (Investigación 1)

**Proyecto:** SDV-SDI_SGM · **Fecha:** 2026-12-15 (UTC) · **Colaborador ejecutor:** Arena.ai · **Dirección técnica:** Cris · **Autoridad final:** Will.
**Procedencia:** **V2 deriva de C1 V1** (`61ad0db87f6ffa75dfdcb323b4e00d02329d704c`, blob `54c02e095ca527af7a24ae7769c2a6069be5c0e2`), conservada **intacta** como antecedente. V2 aplica exclusivamente las tres correcciones de la **auditoría independiente de CodeRabbit** (`AUDITORIA_CODERABBIT_FICHA_CONSOLIDADA_C1_V1.md`, commit `c498e86f24a1bb639cdcb91d68cf8467e4dbfbff`, blob `8d450d9432cb3d725ede924b162854b4a475ec0c`, dictamen: **NO APTO PARA APROBACIÓN DOCUMENTAL** — 1 MEDIUM, 2 LOW). Nada más se modifica respecto de V1.
**Alcance:** exclusivamente documental. Este documento es una **referencia única, coherente y trazable** para C1; integra las fuentes listadas sin reabrir decisiones aprobadas, sin convertir recomendaciones en requisitos y sin sustituir a ninguna fuente. **No** modifica C1-CR02, I1–I6 ni la matriz R5; **no** constituye aprobación documental ni autoriza implementación, pruebas ni ejecución.

## Fuentes fijadas (jerarquía)

| Rol | Fuente | Commit fijo | Blob |
| :--- | :--- | :--- | :--- |
| **A. Contrato normativo** | `G-mini_v2` — `Investigacion_1_Promedios_y_Ponderaciones.md` | `9025a4e951763216c53e8af00cd30da59b5886ac` | `c51543c7` |
| **A. Contrato normativo** | `G-mini_v2` — `public/investigaciones/README.md` | ídem | `881a9b33` |
| **B. Matriz transversal aprobada** | `MATRIZ_CONTRACTUAL_SEIS_INVESTIGACIONES_I1_I6_V0_1.md` (revisión R5) | `0b1ab1024e967f3866716c33ad9bca91fc21cdbd` | `16f4bcbf` |
| **C. Ficha C1 existente** | `CR_02_1_FICHA_TECNICA_INVESTIGACION_1.md` (C1-CR02) | `bd183d395b3188996bfe26d973bbd09b277bd558` | `bf02a421` |
| **D. Revisión arquitectónica** | `Antigravity-G-mini` — `informes/01_…_V2.md`, `02_…_V2.md` (§10 = C1), `MATRIZ_CAMBIOS_…_V2.md` | `d2cf9bb720850d5f75c0c72647aa78d0da0dbc38` | `38b7437a` / `45a56c4e` / `ac11574d` |
| **E. Auditoría de referencia** | `AUDITORIA_CODERABBIT_FICHA_CONSOLIDADA_C1_V1.md` (CodeRabbit sobre C1 V1) | `c498e86f24a1bb639cdcb91d68cf8467e4dbfbff` | `8d450d94` |
| **F. Evidencia de validación sintética** | `auditorias/validacion_c1/INFORME.md` — 34 PASS, casos A–F, motor `824543bf` | `d97e7f50b8811d29bb2e747e06023e5a7b962683` | `45231601` |

**Convención de citas:** `[I1 §6.1, L259–272]` = apartado y rango de líneas de la fuente fijada A. `[C1-CR02 §H]` = sección de la ficha C. `[V2-02 §10.5]` = subsección de la revisión D. `[R5 §B.3]` = sección de la matriz B (revisión R5). `CR-01.2` = matriz complementaria @ `3b11d63`.

**Clasificación epistémica (categorías sin mezclar):** `[DOCUMENTED_FACT]` hecho explícito en una fuente · `[INFERENCE]` deducción declarada · `[RECOMMENDATION]` propuesta sujeta a decisión · `[UNKNOWN]` no determinable con las fuentes · `[PENDING_EXPERIMENTAL_VALIDATION]` requiere evidencia experimental/auditiva · `[OWNER_DECISION]` decisión vigente de Will. Estados: `NOT_IMPLEMENTED`, `NOT_EXECUTED`, `NOT_EVALUATED`.

**Gobernanza que preserva este documento:** `Core-4` es la referencia documental aprobada de C1 (`[OWNER_DECISION]`). No se descarta, no se sustituye, no se alteran sus modelos ni variantes, y no se reabren los `34 PASS` de C1 sin un defecto material demostrado. Las alternativas limpias multifamilia de Antigravity se conservan como `[RECOMMENDATION]`, separadas de la referencia aprobada. Cualquier cambio futuro corresponde exclusivamente a Will.

---

## Control de versiones y resolución de hallazgos (V1 → V2)

**V1 (antecedente intacta):** `FICHA_CONSOLIDADA_C1_V1.md` @ `61ad0db87f6ffa75dfdcb323b4e00d02329d704c` — sin modificar. **Auditoría de referencia (guía de corrección, no sustituto de las fuentes):** `AUDITORIA_CODERABBIT_FICHA_CONSOLIDADA_C1_V1.md` @ `c498e86f24a1bb639cdcb91d68cf8467e4dbfbff`.

| Hallazgo | Sev. | Ubicación en V1 | Corrección aplicada en V2 | Estado |
| :--- | :--- | :--- | :--- | :--- |
| **C1V1-01** — atribución del contraste `avg_wave` vs `mask_stft` al Experimento B de I1 | MEDIUM | §6.2 L74; §14 L142 | §6.2: el Experimento B se describe conforme a [I1 §5.3, L250–253] (Vía B fija, varía el conjunto); el contraste de vías con conjunto fijo se identifica como vinculado al diseño A; la propuesta con `Demucs4 27` se conserva como comparación adicional `RECOMMENDATION` pendiente de decisión y autorización. §14: resumen de A/B corregido con la misma precisión. | **Resuelto** |
| **C1V1-02** — referencias que no acreditan las afirmaciones (Core-4 en C1-CR02 §M; 34 PASS en C1-CR02 §A) | LOW | §1 L28; §6.1 L62; §15.1 L149 | 34 PASS: cita directa al informe histórico [INFORME validacion_c1 @d97e7f50, L5–16] (fuente F). Core-4: atribuida a V2-02 §10.3/§10.4, V2-01 §9 y MATRIZ_CAMBIOS H-02, con declaración honesta de que la decisión del propietario se comunicó en el flujo documental (confirmada en el encargo) y **no** consta en un commit propio de GitHub; C1-CR02 §M se conserva solo para las decisiones que realmente enumera. | **Resuelto** |
| **C1V1-03** — etiqueta `[OWNER_DECISION] futura` para una decisión aún pendiente | LOW | §15.3 L168 | Fila reclasificada como **decisión pendiente de Will**, vinculada a la `RECOMMENDATION` de §15.2; el contraste experimental, si se autoriza, es `PENDING_EXPERIMENTAL_VALIDATION`; `OWNER_DECISION` queda reservada a decisiones que Will haya adoptado efectivamente. | **Resuelto** |

Los tres hallazgos quedan resueltos con evidencia verificable contra I1 §5.3, el informe histórico de validación y las secciones de V2 que sí documentan cada hecho. Ningún elemento listado como intacto en la auditoría ni en el encargo fue modificado.

---

## 1. Identidad y objetivo del consenso

- `[DOCUMENTED_FACT]` **C1** es el consenso de la **Investigación 1 — Promedios y ponderaciones**: combinar estimaciones homogéneas de una misma rama mediante media aritmética o combinaciones lineales convexas (`w_k ≥ 0`, `Σ w_k = 1`), fijando las dos referencias base comparables del proyecto: **Vía B** (media aritmética sobre `mask_stft` con `projected_real`) y **Vía A** (media aritmética directa en `waveform`, `avg_wave`). [I1 §7.1, L323–357] [I1 §8.2, L383–388] [C1-CR02 §B] [V2-02 §10.1]
- `[DOCUMENTED_FACT]` La diversidad de errores puede ayudar a reducir varianza; acumular modelos redundantes puede reforzar un fallo común. Las entradas son estimaciones instrumentales para SDV y vocales para SDI, **no** un par de stems mutuamente complementarios. [I1 §1.1, L23–47] [C1-CR02 §B]
- `[DOCUMENTED_FACT]` **Estado de gobernanza vigente:** I1 aprobada documentalmente (cierre 2026-12-09); diseño documental **C1 (C1-CR02) aprobado** (`[OWNER_DECISION]`); validación sintética cerrada con **`34 PASS`** en su alcance auditado. Integración en motor de producción, MVSEP real y evaluación perceptual con música real: **`NOT_IMPLEMENTED`** / **`NOT_EXECUTED`** / **`NOT_EVALUATED`**. [README L14] [C1-CR02 §A] [V2-02, L14] [INFORME validacion_c1 @d97e7f50, L5–16]
- `[DOCUMENTED_FACT]` Esta ficha consolidada (V1) es un entregable documental **pendiente de auditoría de Cris** y de decisión posterior; su publicación no reemplaza ni modifica las decisiones anteriores de C1. [Encargo de consolidación C1]

## 2. Contrato heredado de I1

- `[DOCUMENTED_FACT]` **Manifiesto variable** (no replica las 15 entradas fijas de motores anteriores): entrada obligatoria única `mix_original` (WAV estéreo 2 canales L/R, PCM float32/int24/int16) + `inst_estimates` y `voc_estimates` como listas variables, cada entrada descrita por `{ id, model_name, family, domain_origin, file_path, weight_spec }`. [I1 §6.1, L259–265]
- `[DOCUMENTED_FACT]` **Validaciones previas obligatorias** (sin alterar audio): (1) `sample_rate` idéntica al Mix — rechazo si difiere, sin remuestreo automático; (2) estéreo exacto de 2 canales — rechazo de mono/multicanal; (3) longitud exacta de `N` muestras — rechazo o bloqueo explícito, sin desplazamientos temporales ni *time-stretching* ocultos; (4) finitud e integridad — sin `NaN`/`Inf` y sin silencio digital completo inesperado; (5) trazabilidad **SHA-256 de `mix_original`, de cada entrada y del archivo de configuración**. [I1 §6.1, L267–272]
- `[DOCUMENTED_FACT]` **Prohibiciones de control:** sin remuestreo automático, sin desplazamiento temporal oculto, sin normalización, EQ, limitación, dither, remuestreo ni cambio de fase en las salidas. [I1 §6.1, L267–272] [I1 §6.4, L313–317] [C1-CR02 §H]
- `[DOCUMENTED_FACT]` **Parámetros declarativos:** `fusion_domain` (`mask_stft` | `waveform` | `complex_stft`), `mask_extraction_mode` (`projected_real` | `magnitude_ratio`, solo con `mask_stft`), `weighting_scheme` (`arithmetic` | `static` | `frequency_bands` | `time_smooth` | `time_frequency`), `stft_params` (`n_fft`, `hop_length`, `analysis_window`, `synthesis_window`, `center_padding` con recorte exacto a `N`) y `weights`. La fuente ejemplifica FFT 4096 / salto 1024 / ventanas Hann o raíz de Hann que satisfagan COLA/NOLA **sin fijarlos como valores por defecto**; `ε` de máscaras permanece como símbolo configurable **sin nombre de clave ni valor por defecto**. [I1 §6.2, L274–287] [I1 §2.2, L85–100] [C1-CR02 §I]
- `[DOCUMENTED_FACT]` La matriz transversal R5 registra que **I1 no define `prior_weights`** (define `weighting_scheme`/`weights`): cualquier equivalencia con `prior_weights` de I4 está **abierta** en CR-01.2 D-12. [R5 §B.8] [R5 §C.4.7] [CR-01.2 §6, D-12, L86–104]

## 3. Arquitectura y ramas independientes SDV/SDI

- `[DOCUMENTED_FACT]` `branch_sdv`: combina `inst_estimates` y resta la estimación instrumental del **mismo** Mix Original: `SDV_c = Mix_c − Ŝ_inst,c`. `branch_sdi`: combina `voc_estimates` y resta la estimación vocal: `SDI_c = Mix_c − Ŝ_voc,c`. Ambas para `c ∈ {L, R}`. [README L25] [I1 §2.1, L101–106] [C1-CR02 §C]
- `[DOCUMENTED_FACT]` Cada rama configura **por separado** entradas, cardinalidad, pesos, representación y variante. **Una salida nunca se deriva de la otra.** [I1 §2.1, L101–106] [I1 §3.1, L112–145] [R5 §B.1]
- `[DOCUMENTED_FACT]` **No se impone complementariedad:** ni `M_inst + M_voc = 1` ni `SDV + SDI = Mix`. El residuo `R_c = Mix_c − (SDV_c + SDI_c)` es **exclusivamente diagnóstico**. [README L27] [I1 §6.4, L313–317] [R5 §B.6]
- `[DOCUMENTED_FACT]` El Mix Original es la referencia común de ambas ramas; la secuencia operativa se escribe para `q = inst` (SDV) y se remite a una análoga e independiente para `q = voc` (SDI). [I1 §3.1, L112–145] [C1-CR02 §J]

## 4. Entradas instrumentales

- `[DOCUMENTED_FACT]` `inst_estimates`: conjunto variable de estimaciones instrumentales para `branch_sdv` (`K_inst ≥ 1` para inventario; `K_inst ≥ 2` para consenso). [I1 §6.1, L259–265] [I1 §2.3, L101–109]
- `[DOCUMENTED_FACT]` **Objetivo acústico declarado:** la estimación instrumental debe minimizar voz, incluidos coros y colas vocales que se desean conservar en SDV. [I1 §1.1, L23–32] [C1-CR02 §B]
- `[DOCUMENTED_FACT]` Las familias citadas en I1 son **ejemplos de entradas compatibles**, no una lista cerrada ni una elección de modelos. No se exige incluir modelos De-Reverb o Karaoke; su eventual inclusión se justifica caso por caso. [I1 §0, L11–17] [I1 §8.2, L383–388] [C1-CR02 §F]

## 5. Entradas vocales

- `[DOCUMENTED_FACT]` `voc_estimates`: conjunto variable de estimaciones vocales para `branch_sdi` (`K_voc ≥ 1` inventario; `K_voc ≥ 2` consenso), con la misma descripción por entrada. [I1 §6.1, L259–265]
- `[DOCUMENTED_FACT]` **Objetivo acústico declarado:** la estimación vocal debe recoger la voz y sus colas con mínimo *bleed* instrumental para evitar huecos en SDI. [I1 §1.1, L23–32] [C1-CR02 §B]
- `[DOCUMENTED_FACT]` Las dos ramas son independientes en configuración y cardinalidad; los inventarios se cuentan por separado. [I1 §2.3, L101–109] [R5 §B.3]

## 6. Modelos, variantes y stems

### 6.1 Referencia aprobada — `Core-4` `[OWNER_DECISION]`

- `[OWNER_DECISION]` **Conjunto vigente de C1 (K=4 por rama), intacto:** `BS Roformer 40:171` (124b) + `MelBand Roformer 48:11/4` + `BS PolarFormer 123:163` (124b) + `Sub Roformer 146:189`. En `branch_sdi` se emplean los mismos 4 modelos base extrayendo `"vocals"`. **No se descarta, sustituye ni altera por iniciativa propia.** Procedencia de la decisión (C1V1-02): decisión del propietario **comunicada en el flujo documental** (confirmada en el encargo de consolidación) y documentada como `OWNER_DECISION` en Antigravity V2 — **no existe un commit o registro propio de GitHub que la promulgue**, y no se inventa uno. [V2-02 §10.3] [V2-02 §10.4] [V2-01 §9] [V2-05, L12]
- `[DOCUMENTED_FACT]` **Stems (outputs) de `Core-4`:** en `branch_sdv` — `"other"` (`40`, `48`), `"instrumental"` (`123:163`), `"instrum"` (`146`); en `branch_sdi` — `"vocals"` en todos. [V2-02 §10.6]
- `[DOCUMENTED_FACT]` **Configuraciones verificadas en `algorithms.json` (2026-12-14):** `40:171/81` (`add_opt2="2"`, `add_opt3="0"`), `48:4/11` (`add_opt2="2"`), `123:158/163` (`add_opt2="2"`), `146:189`, `output_format="1"` (WAV 16b nominal). [V2-02 §10.5]
- `[DOCUMENTED_FACT]` **Contabilidad MVSEP por canción:** `Core-4` = 4 pares únicos compartidos → **4 ejecuciones/canción** (1 de ellas con cuota `free_daily: 5` por `40:171`). [V2-02 §10.5] [V2-01 §4.2]
- `[DOCUMENTED_FACT]` **Notas de tensión registradas (MVSEP `2026-12-14`):** `48:11` figura como «Max fullness, but noisy»; `123:163` emite obligatoriamente `*-fullness-level-1`; los 4 modelos pertenecen a la familia RoFormer. [V2-02 §10.3] [V2-01 §9]
- `[DOCUMENTED_FACT]` **Diversidad:** `Core-4` presenta **1 familia arquitectónica** (4 variantes RoFormer). `[UNKNOWN]` La correlación real de errores (`Σ_e`) de este conjunto **no está medida**; no se afirma independencia estadística. [V2-02 §10.11] [V2-01 §7]

### 6.2 Alternativas de Antigravity `[RECOMMENDATION]` — no son entradas obligatorias

- `[RECOMMENDATION]` **Comparación limpia diferenciada (Registered Free, K=4, 2 familias):** `40:81` (o `40:171` con cuota 5/día) + `48:4` + `123:158` (SDV) / `146:189` (SDI) + `SCNet 46:5` → 5 ejecuciones/canción. [V2-02 §10.3] [V2-02 §10.5]
- `[RECOMMENDATION]` **Comparación limpia compartida (sin cambiar modelos entre ramas):** `40:81` + `48:4` + `46:5` + `25:7` (K=4) → 4 ejecuciones/canción (sin tope 5/día). [V2-02 §10.5]
- `[RECOMMENDATION]` **Variante ligera K=3:** `40:81` + `48:4` + `46:5` → 3 ejecuciones/canción (reducir cuota). [V2-02 §10.8] [V2-02 §10.13]
- `[RECOMMENDATION]` **Contraste de onda con `Demucs4 27` — comparación adicional, pendiente de decisión y autorización (C1V1-01):** incorporar `Demucs4 27` (+1 ejecución) para contrastar composiciones del conjunto **con y sin modelo de onda**. **Precisión de diseño:** el **Experimento B** de I1 [§5.3, L250–253] **mantiene fija la Vía B** (media aritmética en máscaras) y varía **solo** la composición del conjunto (misma familia vs familias diversas, con y sin modelo de onda); el contraste de vías `avg_wave` vs `mask_stft` **con conjunto fijo** corresponde al diseño del **Experimento A** (conjunto idéntico fijo, comparación de variantes y vías) [I1 §5.3, L250–253] [C1-CR02 §L]. La formulación de V2-02 §10.13 que mezclaba vía y composición queda corregida aquí; ninguna comparación adicional se ejecuta sin decisión previa de Will. [V2-02 §10.13] [I1 §5, L217–256]
- `[INFERENCE]` La comparación técnica alternativa evalúa si sustituir `48:11` y `123:163` elimina el sesgo *Fullness* detectado en MVSEP-1/MVSEP-LIVE y si incluir `SCNet 46:5` (y/o `Demucs4 27`) rompe la homogeneidad de familia RoFormer en el promedio aritmético (75 % RoFormer + 25 % CNN si `w_k = 0.25` uniforme). **No es una decisión.** [V2-02 §10.7]
- `[DOCUMENTED_FACT]` Estas alternativas **no** son entradas obligatorias; **no** se ejecuta ninguna separación MVSEP en el alcance de esta ficha. [Encargo de consolidación C1 §5.3, §7]

## 7. Cardinalidad y requisitos de admisión

- `[DOCUMENTED_FACT]` Mínimo contractual de consenso de I1: **`K ≥ 2`** por rama para consenso (`K ≥ 1` de inventario; `K = 1` = modelo único sin consenso). `K_inst` y `K_voc` son **independientes** y pueden diferir entre ramas. No existe número fijo ni lista fija de modelos. [I1 §6.1, L264–265] [I1 §2.3, L101–109] [R5 §B.3] [C1-CR02 §F]
- `[DOCUMENTED_FACT]` **Requisitos de admisión de C1** = las 5 validaciones de I1 (§2 de esta ficha) aplicadas a cada entrada antes de procesar. Sin excepciones documentadas. [I1 §6.1, L267–272]
- `[OWNER_DECISION]` `Core-4` opera con **K=4 por rama**; la alternativa comparativa también usa K=4 (diferenciada o compartida), con variante ligera K=3 como `[RECOMMENDATION]`. [V2-02 §10.8]
- `[DOCUMENTED_FACT]` I1 presenta `K ≥ 3` con familias distintas como **oportunidad** de mayor complementariedad, no como mínimo (matriz R5: «no mínimo»). V2-02 señala `K ≥ 3` *sugerido* para `frequency_bands`. **Ninguno de los dos se convierte aquí en requisito.** [I1 §2.3, L101–109] [R5 §C.1.5] [V2-02 §10.8]

## 8. Dominios y representaciones

- `[DOCUMENTED_FACT]` Tres dominios de fusión: **`waveform`** (señal temporal; la fusión directa requiere comprobar alineamiento — diferencias submuestra o de retardo pueden provocar filtrado peine), **`complex_stft`** (coeficientes en rejilla STFT común al Mix, fase propia y pesos reales) y **`mask_stft`** (máscaras reales respecto a `X_c(t,f)` extraídas de los stems; no se presuponen máscaras internas de los modelos). [I1 §2.2, L85–100] [C1-CR02 §E]
- `[DOCUMENTED_FACT]` Con `mask_stft`, `mask_extraction_mode` admite: **`projected_real`** (proyección colineal sobre la fase del Mix recortada a [0,1]) o **`magnitude_ratio`** (razón de magnitudes recortada a [0,1]). Ambas usan la fase del Mix al aplicar `M_c · X_c`. [I1 §2.2, L93–99] [C1-CR02 §E]
- `[DOCUMENTED_FACT]` **Las vías A y B no se declaran equivalentes ni ganadoras:** Vía A (`Σ w_k ŝ_k` en onda o `Σ w_k Ŝ_k` en STFT compleja) conserva la fase propia de las estimaciones, con riesgo de interferencia si no son coherentes; Vía B (`(Σ w_k M_k) · X`) evita cancelación directa entre fases durante el promedio pero queda ligada a la fase del Mix, al recorte y a posible inconsistencia STFT. [I1 §3.2, L174–184] [I1 §8.2, L383–388] [C1-CR02 §D.6] [R5 §C.1.4]

## 9. Métodos de ponderación

- `[DOCUMENTED_FACT]` Cinco esquemas (`weighting_scheme`), todos con **pesos no negativos, suma unitaria en el punto evaluado e igualdad de pesos entre L y R**:
  1. **`arithmetic`** — `w_k = 1/K` implícito; referencia determinista sin pesos que ajustar; da la misma contribución a cada entrada. [I1 §3.2, L149–152]
  2. **`static`** — vector global `[w_1,…,w_K]` constante en `(t,f)`, compartido entre L y R de la rama; no se adapta a pasajes ni corrige por sí solo redundancia, ganancia o desfase. [I1 §3.2, L154–156]
  3. **`frequency_bands`** — `w_k(f) = Σ_b α_{k,b} · φ_b(f)` con curvas solapadas `φ_b` y normalización por banda; permite fortalezas por zona espectral; transiciones bruscas arriesgan escalones tímbricos y *ringing*. [I1 §3.2, L158–164]
  4. **`time_smooth`** — `w_k(t)` por trama/ventana con límite de variación entre tramas; puede tratar fallos localizados, pero cambios bruscos arriesgan bombeo y clics. [I1 §3.2, L166–168]
  5. **`time_frequency`** — tensor `w_k(t,f)` o factorización `w_k(f)·g_k(t)` normalizada, con variación suave en ambos ejes; **la generación automática adaptativa o probabilística queda para I3 e I4**. [I1 §3.2, L170–172] [I1 §8.2, L383–388]
- `[PENDING_EXPERIMENTAL_VALIDATION]` La **calibración empírica** de los pesos estáticos (`static`) y por frecuencia (`frequency_bands`) para un conjunto concreto permanece **pendiente** de experimentos controlados autorizados. [I1 §8.3, L394] [V2-02 §10.14] [R5 §C.1.11]
- `[DOCUMENTED_FACT]` **Sin equivalencia `prior_weights`:** I1 define `weighting_scheme`/`weights` pero **ningún campo general equivalente a `prior_weights`**; la remisión de I4 permanece abierta en **CR-01.2 D-12** (sin resolver, sin inventar prior ni fallback). [R5 §C.4.7] [CR-01.2 §6, D-12, L86–104] [C1-CR02 §O]

## 10. Compatibilidad de fase y reconstrucción

- `[DOCUMENTED_FACT]` **Vía A:** la fusión directa exige comprobar alineamiento temporal; alineación imperfecta o fases incoherentes pueden atenuar agudos y transitorios o causar filtrado peine. La mitigación documentada **no** convierte una vía en ganadora. [I1 §2.2, L85–99] [I1 §4, L188–216] [C1-CR02 §N]
- `[DOCUMENTED_FACT]` **Vía B:** una máscara acotada a [0,1] **no garantiza** reconstruir el stem; la modificación del espectro puede ser inconsistente incluso si el par STFT/iSTFT reconstruye el Mix sin modificar. Pérdida de cuadratura, baja energía y recorte limitan la reconstrucción. [I1 §2.2, L93–99] [C1-CR02 §E]
- `[DOCUMENTED_FACT]` La identidad `iSTFT(STFT(x)) = x` se condiciona en I1 a **COLA/NOLA** del par de ventanas, `hop_length` divisor adecuado de `n_fft` y bordes/padding simétricos. Antes de validar una implementación futura debe medirse el error numérico de reconstrucción directa con `M ≡ 0`; esa prueba **no** demuestra consistencia del espectro modificado por una máscara variable. [I1 §6.3, L289–311] [C1-CR02 §J]
- `[PENDING_EXPERIMENTAL_VALIDATION]` Compatibilidad real de fase entre los modelos de `Core-4` (y de las alternativas) bajo `avg_wave`, y comportamiento real de fase en `avg_wave`, permanecen pendientes. [V2-02 §10.9] [V2-02 §10.14]

## 11. Independencia estéreo L/R

- `[DOCUMENTED_FACT]` Señales, espectros y máscaras se procesan **separados para L y R**, sin downmix mono ni intercambio de canales (Regla Invariable 2 del índice). [README L28] [I1 §6.1, L269] [R5 §B.5]
- `[DOCUMENTED_FACT]` **Pesos simétricos por contrato de I1:** en el mismo punto de evaluación y dentro de cada rama, `w_{k,L} = w_{k,R}` **para todos los esquemas, incluido el tensor tiempo–frecuencia `w_k(t,f)`** («igualdad de pesos entre canales… en todo punto evaluado»). Aplicar el mismo peso a señales separadas **no** las mezcla ni autoriza calcular pesos independientes por canal. Las ramas sí pueden usar configuraciones de pesos distintas entre sí. [I1 §6.2, L286–287] [I1 §8.2, L383–388] [R5 §B.4] [C1-CR02 §G]
- `[UNKNOWN]` El acoplamiento L/R **interno** de los checkpoints cerrados de MVSEP no es verificable con las fuentes documentales. No se afirma independencia interna de dichos checkpoints sin evidencia. [V2-02 §10.10]

## 12. Salidas y trazabilidad

- `[DOCUMENTED_FACT]` Salidas por rama: **`SDV.wav`** y **`SDI.wav`** — estéreo L/R, mismo formato y `sample_rate` que el Mix, **sin normalización, dither ni limitación**; `report.json` con hashes de entradas, configuración exacta de ambas ramas, métricas objetivas del residuo, correlación L/R y estado de validación. [I1 §6.4, L313–317] [C1-CR02 §K]
- `[DOCUMENTED_FACT]` Trazabilidad = las validaciones de §2 (SR, canales, longitud, finitud/integridad con silencio digital, **SHA-256 de Mix + entradas + configuración**). Prohibiciones de remuestreo y correcciones temporales ocultas preservadas. No se impone objetivo de residuo que fuerce complementariedad. [I1 §6.1, L267–272] [I1 §6.4, L313–317] [R5 §B.8]
- `[DOCUMENTED_FACT]` Según la matriz R5, el contrato de hashes de I1 es **propio de I1** y lo heredan expresamente I2–I5; no se presume extensivo de oficio a otras líneas. (Consistencia transversal registrada; C1 opera con el contrato completo de I1.) [R5 §B.8]

## 13. Riesgos y limitaciones acústicas

- `[DOCUMENTED_FACT]` **Outliers y redundancia:** el promedio puede incorporar *bleed*, diluir detalles y sobreponderar fallos de una familia; medir acuerdo sin referencia **no** identifica errores comunes. [I1 §4, L188–216] [C1-CR02 §N]
- `[DOCUMENTED_FACT]` **Fase e interferencia:** en Vía A, fases incoherentes → atenuación de agudos/transitorios o filtrado peine; en Vía B, sobre-sustracción posible si una máscara sobreestima (puede eliminar cuerpo vocal o instrumental). [I1 §4, L188–216] [C1-CR02 §N]
- `[DOCUMENTED_FACT]` **Pesos variables:** transiciones abruptas → cambios tímbricos, *ringing*, clics o bombeo; I1 no fija una calibración general. [I1 §8.3, L394] [C1-CR02 §N]
- `[DOCUMENTED_FACT]` **Sesgo de familia en `Core-4`:** 1 familia arquitectónica (RoFormer) con riesgo de *bleed* registrado para `48:11` y `123:163` (MVSEP-1); dilución de respiraciones, consonantes y colas minoritarias (C1-CR02 §N). [V2-02 §10.11] [V2-02 §10.12] [C1-CR02 §N]
- `[UNKNOWN]` Correlación real de errores (`Σ_e`) de `Core-4` y de las alternativas: **no medida** en ambos conjuntos. [V2-02 §10.11]
- `[PENDING_EXPERIMENTAL_VALIDATION]` La evidencia bibliográfica de separación **no** valida la resta específica al Mix; dispersión/robustez estadística no equivalen a calidad audible. [I1 §5, L217–256] [R5 §B.9]

## 14. Pruebas, validación y estados

| Evento | Resultado | Clasificación |
| :--- | :--- | :--- |
| Validación sintética de C1 | **`34 PASS`** en alcance auditado | `[DOCUMENTED_FACT]` (resultado sintético, dentro de su alcance) |
| Diseño documental C1 (C1-CR02) | **Aprobado** | `[OWNER_DECISION]` |
| I1 | **Aprobada documentalmente** (cierre 2026-12-09) | `[DOCUMENTED_FACT]` |
| Implementación productiva | **`NOT_IMPLEMENTED`** | estado |
| Pruebas/integración con audio real, MVSEP, C7 | **`NOT_EXECUTED`** | estado |
| Evaluación auditiva / perceptual | **`NOT_EVALUATED`** | estado |

- `[DOCUMENTED_FACT]` Los `34 PASS` **no se reabren** sin un defecto material demostrado; no demuestran integración, funcionamiento con audio real ni calidad perceptual. La aprobación documental **≠** validación sintética **≠** implementación **≠** evaluación perceptual. [V2-02, L14] [R5 §E.3] [Encargo de consolidación C1 §3]
- `[PENDING_EXPERIMENTAL_VALIDATION]` **Evaluación futura prevista en I1 (no ejecutada):** métricas con referencia (SDR/SI-SDR, SIR, SAR, correlación de errores), métricas sin referencia (energía/espectro del residuo, ILD, fase interaural — «acuerdo entre estimaciones no demuestra correlación de errores»), escuchas ciegas de SDV/SDI con criterios específicos, **Experimento A** [I1 §5.3, L250–253] (conjunto de K entradas idéntico fijo; compara mejor modelo individual vs variantes ponderadas en Vía A y Vía B) y **Experimento B** [I1 §5.3, L250–253] (Vía B — media aritmética en máscaras — fija; varía solo el conjunto: misma familia vs familias diversas, con y sin modelo de onda). El contraste adicional `avg_wave` vs `mask_stft` con `Demucs4 27` **no forma parte del diseño del Experimento B**; queda como comparación adicional pendiente de decisión (§6.2, C1V1-01). Resultados objetivos y auditivos se registrarían **por separado**: una mejora de SDR **no** constituye aprobación perceptual. [I1 §5, L217–256] [C1-CR02 §L]
- `[DOCUMENTED_FACT]` **C7 permanece `NOT_EXECUTED`** (estado global del proyecto, no modificado por esta ficha). [R5 §C.6.11]

## 15. Decisiones aprobadas, recomendaciones y cuestiones pendientes

### 15.1 Decisiones aprobadas `[OWNER_DECISION]` / `[DOCUMENTED_FACT]`

1. **`Core-4` como referencia vigente de C1** (`40:171`, `48:11/4`, `123:163`, `146:189`; K=4 por rama; stems `other`/`instrumental`/`instrum` en SDV y `vocals` en SDI) — intacta, sin reabrir. Decisión del propietario comunicada en el flujo documental y documentada en V2 (véase §6.1, procedencia; C1V1-02). [V2-02 §10.3] [V2-01 §9] [V2-05, L12]
2. **Dos referencias base comparables sin ganadora:** media aritmética en máscaras sobre STFT común (`projected_real`, Vía B) y media aritmética directa en onda (`avg_wave`, Vía A). [I1 §8.2, L383–388] [C1-CR02 §M]
3. **Simetría de pesos L/R** en todos los esquemas (incl. `w_k(t,f)`) y evaluación separada de estimaciones por canal. [I1 §6.2, L286–287]
4. **Variante tiempo-frecuencia:** I1 conserva su formulación y validación; el diseño operativo libre o aprendido queda sujeto a I3 e I4. [I1 §8.2, L383–388]
5. **Modelos especiales:** De-Reverb o Karaoke no obligatorios; inclusión justificada caso por caso. [I1 §8.2, L383–388]

### 15.2 Recomendaciones `[RECOMMENDATION]` — no son decisiones ni requisitos

- Alternativas limpias de Antigravity: **diferenciada**, **compartida**, **ligera K=3** y **contraste de onda con `Demucs4 27`** (§6.2 de esta ficha). Ninguna es entrada obligatoria; ninguna se ejecuta en este alcance.
- Presentar la configuración limpia sin *Fullness* (con `SCNet 46:5` y `40:81` para evitar la cuota 5/día) estrictamente como comparación técnica para análisis de Cris y eventual autorización experimental de Will. [V2-02 §10.15]

### 15.3 Cuestiones pendientes

| Cuestión | Estado | Clasificación |
| :--- | :--- | :--- |
| **CR-01.2 D-12** — referente de `prior_weights` en I4 (I1 no define la clave; sin equivalencia) | **ABIERTA** | `[DOCUMENTED_FACT]` |
| Calibración experimental de pesos `static` y `frequency_bands` | Pendiente de experimentos autorizados | `[PENDING_EXPERIMENTAL_VALIDATION]` |
| Compatibilidad de fase real en `avg_wave` entre modelos | Sin evidencia | `[PENDING_EXPERIMENTAL_VALIDATION]` |
| Correlación real de errores `Σ_e` (`Core-4` y alternativas) | No medida | `[UNKNOWN]` |
| Decisión de Will sobre contrastar `Core-4` con la alternativa limpia en fase experimental futura | **Pendiente de Will** — vinculada a la `RECOMMENDATION` de §15.2; el contraste experimental, si se autoriza, sería `PENDING_EXPERIMENTAL_VALIDATION` | `[RECOMMENDATION]` (pendiente de decisión de Will; **no** es `OWNER_DECISION` hasta que Will la adopte) |
| Evaluación objetiva/auditiva de C1 (Exp. A y B, escuchas ciegas) | `NOT_EXECUTED` / `NOT_EVALUATED` | `[PENDING_EXPERIMENTAL_VALIDATION]` |

---

## Alcance, limitaciones y confirmaciones

**Ejecutado:** lectura y verificación de las cuatro fuentes fijadas por SHA (I1 + README @ `9025a4e9`; matriz R5 @ `0b1ab10`; C1-CR02 @ `bd183d3`; informes V2 @ `d2cf9bb`); consolidación documental en **este único archivo nuevo**; sin reabrir ni modificar decisiones aprobadas.

**`NOT_EXECUTED` (por diseño y por restricción):**
- `NOT_EXECUTED` — modificación de C1-CR02, de I1–I6, del índice, de la matriz R5, de CR-01.2, de adendas o de informes.
- `NOT_EXECUTED` — ejecución de código o scripts; pruebas sintéticas nuevas; pruebas de estrés o regresión.
- `NOT_EXECUTED` — ejecución de MVSEP, motores de separación o procesamiento de WAV/audio real.
- `NOT_EXECUTED` — evaluación auditiva o perceptual.
- `NOT_EXECUTED` — implementación de motores o cambios en decisiones aprobadas.
- `NOT_EXECUTED` — inicio de C2 (condición de parada: esta ficha debe ser auditada por Cris antes de cualquier continuidad).

**C7: `NOT_EXECUTED`.**

**Estado:** **ficha consolidada C1 V2**, derivada de V1 con las correcciones C1V1-01/02/03, **pendiente de auditoría independiente de Cris** (contraste con los tres hallazgos originales de CodeRabbit y con las fuentes contractuales) y de **decisión documental final de Will**. La publicación de V2 **no** declara C1 aprobada; solo después de la aprobación de Will podrá comenzar C2. Este encargo **no** modifica ni reemplaza las decisiones documentales anteriores de C1.
