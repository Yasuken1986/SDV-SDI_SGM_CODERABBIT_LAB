# Matriz contractual de los seis consensos — I1–I6 · V0.1

**Proyecto:** SDV-SDI_SGM · **Versión:** V0.1 · **Revisión:** R5 (2026-12-15, correcciones R4-A01…A03 de la tercera auditoría de CodeRabbit sobre R4 `e0c9cdd` — informe `4c6da56f`) · **Fecha:** 2026-12-13 (UTC)
**Dirección técnica:** Cris (ChatGPT) · **Publicación documental:** Arena.ai · **Auditoría posterior:** CodeRabbit · **Aprobación final:** Will

**Alcance:** consolidación documental exclusivamente. Este documento resume y traza requisitos ya aprobados; **no** modifica ninguna fuente, **no** cierra discrepancias, **no** inventa parámetros, **no** declara métodos ganadores ni superioridad perceptual, **no** autoriza implementación, código ni pruebas. Su publicación no constituye aprobación técnica.

---

## A. Identificación y trazabilidad

### A.1 Propósito

Consolidar en un solo documento los requisitos, principios, restricciones, métodos y dependencias de las seis investigaciones oficiales del proyecto SDV-SDI_SGM, como referencia inicial para elaborar posteriormente las seis fichas técnicas operativas C1–C6. Cada afirmación de esta matriz es trazable a una fuente fijada por commit; donde las fuentes divergen, la divergencia se registra en §D sin resolverse.

### A.2 Repositorios y commits de referencia

| Rol | Repositorio | Commit fijo |
| :--- | :--- | :--- |
| **Fuente principal** (las seis investigaciones + README) | `Yasuken1986/G-mini_v2` | `9025a4e951763216c53e8af00cd30da59b5886ac` |
| **Fuente contractual complementaria** (CR-01.2) | `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB` | `3b11d63b35cde3fa33298c28a8673815e3eaa919` |
| **Referencia arquitectónica complementaria** (informes V2) | `Yasuken1986/Antigravity-G-mini` | `d2cf9bb720850d5f75c0c72647aa78d0da0dbc38` |
| **Adendas numéricas de I5** (antecedentes, LAB) | `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB` | `17f9906686970f0b47df3161fa9a2edc7e6f8522` |

Los informes V2 son referencia complementaria: **no** sustituyen las investigaciones originales ni modifican por sí solos sus decisiones contractuales. CR-01.2 se usa como referencia contractual complementaria y **no** fue modificado.

**Trazabilidad de esta matriz (consulta 2026-12-14):** el **merge-base** respecto de `main` consultado es `ec10758c6e31a559250b4280205c94877f0f9f0b` (punto de divergencia de la rama de sesión, no un commit padre de esta línea de trabajo); **R1** = `dd8c715cfbde6fba19985eab5fa52b09bf753c65`, con **padre inmediato** `65857d39d487067b43cb86bb1363ec3f9327b111` (publicación inicial de la matriz); **auditoría independiente de CodeRabbit sobre R1** = `1f849c5dd43aa47ecb43f76047a5ce57a0aaeda3`. Son roles distintos que no deben confundirse.

### A.3 Documentos originales consultados

Fuente principal (`G-mini_v2` @ `9025a4e9`), con blob SHA-1 de contenido verificado:

| # | Documento | Blob | Líneas |
| :--- | :--- | :--- | :--- |
| — | `public/investigaciones/README.md` (índice y reglas invariables) | `881a9b33` | 30 |
| 1 | `Investigacion_1_Promedios_y_Ponderaciones.md` | `c51543c7` | 397 |
| 2 | `Investigacion_2_Consensos_Robustos.md` | `7776f8fd` | 364 |
| 3 | `Investigacion_3_Consensos_Adaptativos_y_Seleccion.md` | `c760a36e` | 481 |
| 4 | `Investigacion_4_Consensos_Estadisticos_y_Probabilisticos.md` | `710dbc8f` | 486 |
| 5 | `Investigacion_5_Fusiones_Especificas_para_Audio.md` | `e8b98087` | 381 |
| 6 | `Investigacion_6_Consensos_Hibridos.md` | `c4873d36` | 474 |

Complementarias: CR-01.2 (`afd186fe`, 121 líneas) @ `3b11d63`; informes V2 (`01` `38b7437a`, `02` `45a56c4e`, `03` `95a9df45`, `04` `be2c7dfa`, `MATRIZ_CAMBIOS` `ac11574d`) @ `d2cf9bb`; adendas de I5 (`PROPUESTA` `53e7f0a2`, `SEGUNDA` `19db8001`, `TERCERA` `8648bead`) @ `17f9906`; ficha C3 v0.2 (`d36b8e06`, 647 líneas) @ `60b967e2`; informes del piloto C3 — inicial (`08f6ed4c`, 40 líneas) @ `d765452` y adenda complementaria (`238d9e81`, 32 líneas) @ `e1aab67e`.

**Convención de citas de este documento:** `[I1 §6.1, L259–272]` = investigación, apartado y rango de líneas de la fuente fijada. `README` = índice de `G-mini_v2`. `CR-01.2` = matriz contractual complementaria. `V2-01…V2-05` = los cinco informes V2 en el orden de §A.2 (05 = `MATRIZ_CAMBIOS`). `PROPUESTA`/`SEGUNDA`/`TERCERA` = adendas de I5 @ `17f9906`. `Ficha C3 v0.2` = `auditorias/continuidad/DISENO_OPERATIVO_CONSENSO_3_V0_2.md` @ `60b967e2`. `INFORME inicial`/`INFORME adenda` = informes del piloto C3 @ `d765452`/`e1aab67e`.

### A.4 Criterios de clasificación

Para distinguir en este documento qué clase de afirmación es cada una:

| Etiqueta | Criterio |
| :--- | :--- |
| **[R] Requisito obligatorio** | Exigencia ineludible declarada como tal en una fuente aprobada: reglas invariables, validaciones obligatorias, prohibiciones y condiciones de aplicación. |
| **[P] Propuesta** | Enunciado sujeto a aprobación, evaluación futura o decisión de Will: arquitecturas candidatas, exploraciones acotadas, fichas no aprobadas, adendas pendientes. |
| **[H] Hipótesis** | Enunciado no demostrado que requiere evidencia experimental o auditiva para sostenerse; no puede tratarse como requisito. |
| **[A] Abierta** | Cuestión pendiente de resolución, registrada en §D de este documento o en las «cuestiones abiertas» de cada investigación (§8.x). |

Reglas de uso: (1) esta matriz **no** genera deducciones nuevas: todo lo que resume cita su sección de origen; (2) las fuentes conservan sus propias leyendas (E/D/P en CR-01.2; `DOCUMENTED_FACT`/`OWNER_DECISION`/`RECOMMENDATION` en V2) y esta clasificación no las sustituye; (3) una afirmación [R] documentada **no** está validada experimentalmente por estar documentada; (4) las discrepancias [A] no se cierran en este documento.

---

## B. Contrato común

Principios transversales compartidos por las seis líneas, tal como los declaran las fuentes. Sin ampliaciones.

**B.1 · Independencia de las ramas SDV y SDI [R].** El consenso instrumental (`branch_sdv`) y el vocal (`branch_sdi`) son independientes: pueden diferir en modelos, stems, cardinalidad, dominio y método. [README L26] [I4 §0, L22] [I5 §0, L18] [I6 §0, L36]

**B.2 · Derivación desde el Mix Original [R].** `SDV_c = Mix_c − Ŝ_inst,c` y `SDI_c = Mix_c − Ŝ_voc,c`, para `c ∈ {L, R}`, en las dos ramas. [README L25] [I3 §0, L19–20] [I4 §0, L20–21] [I5 §0, L16–17] [I6 §0, L34–35]

**B.3 · Cardinalidad independiente por rama [R].** Cada rama declara su propio `K_inst` / `K_voc`. El contrato base del manifiesto de I1 admite `K ≥ 1` por rama (`K ≥ 2` para consenso). **Los mínimos efectivos dependen de cada investigación y método** —p. ej., I2 exige `K ≥ 3` para consenso robusto, I3 opera desde `K ≥ 2` con DES en `K ≥ 3` y H2 de I6 exige `K ≥ 4`—; no se establece un mínimo universal. [I1 §6.1, L264–265] [I1 §2.3, L101–109] [I2 §2.1, L76–83] [I3 §2.1, L123–126] [I4 §2.1, L120–132] [I5 §2.1, L170–174] [I6 §2.1, L129–145]

**B.4 · Procesamiento estéreo L/R independiente [R].** Las fuentes separan tres conceptos: (i) **independencia de las señales** — toda operación temporal, espectral, de máscara o de ratio se calcula por separado para L y R, y las señales L/R nunca se mezclan ni promedian [README L28] [I3 §3.4, L274] [I4 §0, L24] [I5 §0, L20] [I6 §0, L38]; (ii) **cálculo de la decisión estadística** — puede ser autónomo por canal (I3 `independent_lr_gating`) o acoplado en solo lectura (I3 `shared_read_only_regime`, experimental; I2 `joint_lr_distance`, con peso compartido — véase §C.2.6 y §C.3.6); (iii) **aplicación de los pesos** — I5 fija `stereo_mode = "strict_independent_lr"` como obligatorio e invariable [I5 §6.2, L294]. Regla específica de I1 —**no extrapolable a las demás investigaciones sin respaldo explícito**: la igualdad de pesos entre canales `w_{k,L} = w_{k,R}` se exige **para todos los esquemas, incluido el tensor tiempo–frecuencia `w_k(t,f)`**, «en todo punto evaluado». [I1 §6.2, L286–287] [I1 §8.2, L386]

**B.5 · Ausencia de downmix mono [R].** Prohibido el downmix mono o el intercambio de audio entre canales como sustituto de la evaluación o combinación estéreo. [README L28] [I4 §0, L24] [I5 §0, L20] [I6 §0, L38]

**B.6 · Sin requisito de reconstrucción exacta `SDV + SDI = Mix` [R].** No se exige complementariedad perfecta (`M_inst + M_voc = 1`) ni reconstrucción exacta. [README L27] [I3 §0, L21] [I4 §0, L23] [I5 §0, L19] [I6 §0, L37]

**B.7 · Compatibilidad de representación, frecuencia de muestreo, longitud y alineación temporal [R].** I1 define el contrato base de **integridad física**: mismo `sample_rate` que `mix_original` (rechazo si difiere, sin remuestreo automático), 2 canales exactos, longitud exacta en muestras, finitud e integridad; todas las líneas lo heredan sin alterar audio. La **acreditación temporal y polaridad** tiene alcance propio por línea y aquí **no** se equipara: I3 fija el protocolo por procedencia (`source_mix_sha256` **o identificador común de sesión de origen**, offset/trim/lag en cero, polaridad declarada; NCC diagnóstico auxiliar); I4 lo hereda íntegramente (§2.3 y §6.1), y su §6.1 **enumera `source_mix_sha256` sin reenumerar la alternativa de sesión — relación abierta**; I5 lo declara en §2.3 y §6.1 («acreditación de alineación temporal y polaridad por procedencia, sin correcciones automáticas») y **no recoge la excepción de I6**; I6 (§6.1) **no** exige certificación externa ni convierte NCC, offsets, trims, lag o polaridad en condiciones de bloqueo, pero su §2.2 remite además las rutas simples (`none_single_family`) a **su propia investigación y a §6.1** — tensión de alcance **abierta**, sin decidir precedencia. **Los perfiles de admisión son condiciones específicas por investigación y ruta: no hay política universal de admisión.** Estas diferencias y tensiones están registradas en CR-01.2 (su D-02, de alineación/procedencia — no confundir con este D-02 de adendas) y permanecen **pendientes**. [I1 §6.1, L267–271] [I1 §2.2, L85–100] [I2 §6.1, L233–240] [I3 §6.1, L356–370] [I4 §2.3, L145–148] [I4 §6.1, L376–383] [I5 §2.3, L184–193] [I5 §6.1, L278–280] [I6 §2.2, L162] [I6 §6.1, L345–348] [CR-01.2 §6, D-02, L86–104]

**B.8 · Procedencia, identidad y trazabilidad de entradas [R].** Capa separada de la integridad física y de la acreditación temporal/polaridad. **Contrato de trazabilidad de I1** —no se presume extensivo de oficio a las demás líneas—: hash SHA-256 de `mix_original`, de cada entrada y del archivo de configuración de pesos/parámetros (validación 5), más `report.json` de procedencia con hashes, configuración exacta por rama y métricas de residuo. **Herencia expresamente declarada en cada §6.1:** I2 reutiliza íntegramente el contrato y las 5 validaciones (incluidos los hashes); I3 hereda las 5 validaciones más `target_scope` de I2; I4 hereda íntegramente las validaciones de contrato de I1; I5 reutiliza la infraestructura común I1–I4 con trazabilidad SHA-256 y `target_scope`. **I6 no hereda ese contrato de hashes:** su §6.1 exige únicamente trazabilidad mediante `source_mix_sha256` y homogeneidad de `target_scope` por rama, y su §6.3 define su propio `report.json` de trazabilidad obligatoria por etapa; **no** se le imponen hashes individuales de cada entrada, hash del archivo de configuración ni manifiestos adicionales de evidencia. Añadidos con alcance propio: I3 — trazabilidad por estimación (`source_mix_sha256` **o sesión común de origen**, `offset=0`, `trim=0`, `lag=0`, polaridad declarada). [I1 §6.1, L272] [I1 §6.4, L313–317] [I2 §6.1, L235] [I3 §6.1, L358–365] [I4 §6.1, L378] [I5 §6.1, L279] [I6 §6.1, L345–348] [I6 §6.3, L380–389]

**B.9 · Diferencia entre calidad estadística y calidad perceptual [R].** La robustez o la optimalidad estadística no implican calidad perceptual; la distinción es explícita y estructural. [I2 §1.1, L42–47] [I4 §1.3.B, L100–104] [I4 §8.2, L455] [I5 §8.2, L347]

**B.10 · Evaluación auditiva y experimentación controlada antes de resultados definitivos [R].** Ninguna línea cuenta con pruebas auditivas ni ejecución sobre audio real; ningún método se declara ganador sin evidencia experimental real. [README L29–30] [I1 §5.2–5.3, L235–256] [I2 §5.2–5.3, L209–230] [I4 §5.2, L359–365] [I5 §5.2, L261–266] [I6 §5.1, L305–310] [I6 §5.3, L319–342]

---

## C. Matriz individual I1–I6

Para cada investigación: objetivo, función, métodos, representaciones, cardinalidad, estéreo, entradas/salidas, validación, decisiones heredadas, limitaciones, cuestiones abiertas y referencias de sección.

### C.1 · Investigación 1 — Promedios y ponderaciones (`c51543c7`, 397 líneas)

1. **Objetivo.** Desarrollar exclusivamente las etapas 1 a 8 de la investigación de promedios y ponderaciones bajo la Opción C, sin implementar motores ni ejecutar audio. [I1 §0, L11–17]
2. **Función en el proyecto.** Línea base del sistema: fija las dos referencias comparables (media aritmética Vía B y Vía A) que I2 toma como punto de comparación obligatorio. [I1 §8.2, L385] [I2 §0, L16]
3. **Métodos y familias.** Seis variantes: media aritmética; media ponderada estática; ponderación por frecuencia; por tiempo; tiempo–frecuencia; y comparación conceptual entre consenso de máscaras (Vía B) y fusión directa (Vía A). [I1 §1.3, L52–66] [I1 §3.2, L147–186]
4. **Representaciones y dominios.** Vía A: `waveform` / `complex_stft`. Vía B: máscaras sobre STFT común (`mask_stft`), proyectadas o ratio de magnitud recortados a [0,1]. [I1 §2.2, L85–100]
5. **Cardinalidades y precondiciones.** Manifiesto variable: `K_inst ≥ 1` y `K_voc ≥ 1` por rama (`≥ 2` para consenso). K=1 es modelo único; `K ≥ 3` diverso es oportunidad de ponderación, no mínimo. [I1 §6.1, L264–265] [I1 §2.3, L101–109]
6. **Reglas estéreo L/R.** Pesos simétricos entre L y R **para todos los esquemas, incluidos `w_k(f)`, `w_k(t)` y el tensor `w_k(t,f)`** («igualdad de pesos entre canales… en todo punto evaluado»), para no introducir asimetrías de balance estéreo; estimaciones L y R evaluadas en independencia; contrato exige exactamente 2 canales. [I1 §6.2, L286–287] [I1 §8.2, L386] [I1 §6.1, L269]
7. **Entradas y salidas.** Entrada obligatoria única `mix_original` + conjuntos variables `inst_estimates` / `voc_estimates`, con 5 validaciones previas (sample_rate, canales, longitud, finitud, trazabilidad SHA-256). Salidas: `SDV.wav`, `SDI.wav` (mismo formato/SR, sin normalización ni dither) y `report.json` de procedencia con hashes y residuo `R_c = Mix_c − (SDV_c + SDI_c)`. [I1 §6.1, L259–272] [I1 §6.4, L313–317]
8. **Requisitos de validación y trazabilidad.** Métricas objetivas con y sin referencia; criterios de evaluación auditiva ciega y comparativa; protocolo de comparaciones controladas; auditoría frente a Reglas Invariables y Sección 10 del Plan. [I1 §5, L217–256] [I1 §7.2, L358–371]
9. **Decisiones documentales heredadas.** (a) par de referencias base comparables sin declarar ganadora; (b) pesos `w_k`, `w_k(f)`, `w_k(t)` simétricos L/R; (c) la variante 5 (TF libre o aprendida) restringida a lo que resuelvan I3 e I4; (d) modelos De-Reverb/Karaoke no obligatorios, requieren justificación por caso. [I1 §8.2, L383–388]
10. **Limitaciones y riesgos.** Promedios lineales sensibles a outliers y sin selección dinámica por pasaje (justifican I2/I3/I4); superioridad literaria reportada en métricas SDR, no perceptual. [I1 §4, L188–216] [I1 §8.3, L392–393]
11. **Cuestiones abiertas.** Calibración empírica de `w_k(f)` pendiente de experimentos controlados autorizados. [I1 §8.3, L394] [A]
12. **Referencias de sección.** §0 L11–17 · §1.1 L23 · §1.3 L52–66 · §2.1 L69 · §2.2 L85–100 · §2.3 L101–109 · §3.1 L112–146 · §3.2 L147–186 · §4 L188–216 · §5 L217–256 · §6.1 L259–272 · §6.2 L274–288 · §6.3 L289–312 · §6.4 L313–317 · §7.1 L323–357 · §7.2 L358–371 · §8.1 L374–382 · §8.2 L383–388 · §8.3 L390–394 · cierre L397.

### C.2 · Investigación 2 — Consensos robustos (`7776f8fd`, 364 líneas)

1. **Objetivo.** Investigar consensos robustos tomando como punto de comparación obligatorio las dos líneas base de I1. [I2 §0, L16]
2. **Función en el proyecto.** Segunda línea: aporta estimadores robustos con tolerancia (`m_max`) y ruptura (`ε*_break`) cuantificadas para proteger detalles minoritarios. [I2 §1.3, L60–70]
3. **Métodos y familias.** Siete variantes: mediana estándar; mediana geométrica (Vía A compleja); media recortada simétrica; media recortada asimétrica; media winsorizada; estimador M de Huber (IRLS); estimador M redescendente Tukey biweight (IRLS). [I2 §1.3, L60–70]
4. **Representaciones y dominios.** Vía B: máscaras sobre STFT común en sus **dos modos**, `projected_real` (M^proj) y `magnitude_ratio` (M^mag), ambos recortados a [0,1]. Vía A: `waveform` restringido a `median` y `complex_stft` a `geometric_median` o `huber_complex`; `median_wave` **solo es aplicable si todas las entradas WAV comparten alineamiento temporal y polaridad/fase coherentes respecto al Mix Original** —la mediana se calcula por canal (`Ŝ_c(n) = median_k(ŝ_{k,c}(n))`), con L y R separados, **sin exigir coherencia de fase entre canales ni downmix**—; en STFT complejo, mediana geométrica en C o Huber/Tukey IRLS sobre norma euclídea. [I2 §2.2, L89–94] [I2 §6.2, L245–246] [I2 §3.2, L116–149] [I2 §3.3, L150–153]
5. **Cardinalidades y precondiciones.** K=2 no viable para consenso robusto; K=3 mínimo operativo para mediana y Huber (`σ_min > 0` obligatorio en IRLS ante MAD=0); Tukey **recomendado** desde K=4. Para trimmed/winsorized, la **guarda general de recorte es `K − p_low − p_high ≥ 2`** —el caso bilateral `p_low = p_high = 1` exige `K ≥ 4`— y **cumplir la guarda aritmética no autoriza por sí solo la configuración**: el apartado **§8.2 («Decisiones propuestas para registro»)** enuncia K ≥ 4 para medias recortadas/winsorizadas **no degeneradas** como **propuesta**, no como requisito obligatorio ya aprobado. Las fuentes mantienen formulaciones distintas —§§6.1–6.2 usan la guarda aritmética; §8.2 propone K ≥ 4 no degeneradas—: **esta matriz no adjudica la discrepancia de autoridad**; la conciliación corresponde a la fuente o al propietario. Discrepancia visible y sin resolver: Tukey complejo — §2.2 contempla «Huber/Tukey IRLS sobre norma euclídea», mientras §6.2 enumera `geometric_median` y `huber_complex` **sin** `tukey_complex` (CR-01.2 D-03). [I2 §2.1, L76–83] [I2 §6.2, L248–249] [I2 §8.2, L350–352] [CR-01.2 §6, D-03, L86–104]
6. **Reglas estéreo L/R.** `stereo_weight_coupling` ofrece `independent_lr` o `joint_lr_distance` (H13). **No es selección marginal independiente:** en el modo conjunto las señales L y R permanecen independientes y nunca se mezclan; lo que se acopla es la **decisión estadística** — cada canal se normaliza por separado (con protección γ_c contra canal silencioso), la distancia RMS conjunta combina los residuos normalizados de ambos canales y genera **un peso compartido** `w_k^(r)`, con el que después se actualiza cada canal por separado. El impacto auditivo real en imagen estéreo queda por verificar. [I2 §6.2, L255–256] [I2 §6.3.B, L276–286] [I2 §8.3, L361]
7. **Entradas y salidas.** Reutiliza íntegramente el contrato y las 5 validaciones de I1. Además de `SDV.wav`/`SDI.wav`/`report.json`, registra métricas de desacuerdo estadístico, contadores `irls_fallback_zero_weight` e estabilidad numérica. [I2 §6.1, L233–240] [I2 §6.4, L303–306]
8. **Requisitos de validación y trazabilidad.** Métricas específicas, evaluación auditiva y comparaciones controladas; reglas deterministas para escala, denominadores, Tukey nulo y no convergencia en IRLS. [I2 §5, L196–230] [I2 §6.3.A, L260–275]
9. **Decisiones documentales heredadas.** (a) K ≥ 3 exigido con cautela explícita en K=3,4 y **propuesta de K ≥ 4 para medias recortadas/winsorizadas no degeneradas en §8.2 («Decisiones propuestas» — no requisito obligatorio aprobado)**, distinta de la guarda aritmética `K − p_low − p_high ≥ 2` (§6.2), cuya conciliación de autoridad **no se adjudica aquí**; (b) no mezclar stems de definición incompatible en una misma votación robusta; (c) evaluación paralela de variantes suaves y estrictas sin declarar ganador; (d) comparabilidad Vía A/Vía B sin ganador previo. Hereda las líneas base de I1. [I2 §8.2, L350–355] [I2 §0, L16]
10. **Limitaciones y riesgos.** Dilema central «detalle legítimo minoritario vs. outlier estadístico»: un estimador robusto por dispersión no distingue una minoría valiosa de un artefacto aislado. [I2 §4.1, L159–176] [I2 §8.3, L359]
11. **Cuestiones abiertas.** Calibración pendiente de `δ` (Huber), `c_T` (Tukey), `σ_min`/`α_min`, `τ_sil` y asimetrías de la recortada; impacto estéreo del `joint_lr_distance`; **estado de cierre del documento (D-01, ver §D)**. [I2 §8.3, L360–361] [I2 §8, L340] [I2 §8.1, L342–348] [A]
12. **Referencias de sección.** §0 L12–18 · §1.1 L24–47 · §1.3 L60–70 · §2.1 L76–83 · §2.2 L85–95 · §2.3 L96–105 · §3.1 L108 · §3.2 L116–149 · §3.3 L150–156 · §4 L157–195 · §5 L196–230 · §6.1 L233–240 · §6.2 L241–257 · §6.3 L258–302 · §6.4 L303–306 · §7.1 L312 · §7.3 L331 · §8.1 L342–348 · §8.2 L350–355 · §8.3 L357–361 · cierre L364.

### C.3 · Investigación 3 — Consensos adaptativos y selección (`c760a36e`, 481 líneas)

1. **Objetivo.** Investigar adaptación por contexto y selección de subconjuntos, bajo principios invariables y Opción C, con cierre documental aprobado que no implica validación auditiva ni experimental. [I3 §0, L14–29] [I3 §8.1, L442–444]
2. **Función en el proyecto.** Tercera línea: pesos dinámicos por contexto y selección de entradas competentes, como alternativa a la ponderación estática de I1 y a la robustez global de I2. [I3 §1.1, L35–43]
3. **Métodos y familias.** Cinco variantes inventariadas: (1) enrutamiento adaptativo por subbandas y régimen (*Mix-Driven Soft Gating*); (2) selección dinámica de subconjunto competente (DES / Top-M); (3) selección discreta regularizada (Viterbi / histéresis por segmentos); (4) compuerta asimétrica por actividad vocal; (5) predictores entrenados / `argmax` bin a bin sin regularizar — desaconsejada para SDV-SDI sin reentrenamiento ni regularización. [I3 §1.4, L107–118] [I3 §3.3, L200–270]
4. **Representaciones y dominios.** Vía A y Vía B con acreditación previa de alineación temporal; parámetros configurables independientes por rama (perfil de rasgos, umbrales, modos L/R). [I3 §2.2, L129–142] [I3 §6.2, L371–397]
5. **Cardinalidades y precondiciones.** Mínimo `K ≥ 2` entradas acreditadas; `K ≥ 3` habilita DES (`M < K`). I3 presenta la complementariedad en K=2 como **motivación de viabilidad hipotética** («mínimo viable hipotético si existe complementariedad real»), no como requisito de acreditación; la acreditación del par exacto es **salvaguarda operativa del piloto de la ficha C3**, «no es una obligación literal añadida a I3 §6.1». [I3 §2.1, L123–126] [Ficha C3 v0.2, L173, L433] [V2-02, L145] Abierta la tensión `M < K` (§2.1) vs `1 ≤ des_top_m ≤ K` (§6.2) — D-11 en CR-01.2. [I3 §6.2, L371–397]
6. **Reglas estéreo L/R.** Dos modos con distinto estatus normativo: `independent_lr_gating` — **modo estrictamente conforme y referencia base**, en el que cada canal calcula descriptores, puntajes y pesos de forma autónoma; `shared_read_only_regime` — **variante experimental de decisión estéreo acoplada** de solo lectura sobre descriptores, que produce un único vector de pesos acoplado **sin mezclar ni promediar nunca señales L/R** (las señales de audio nunca se promedian). [I3 §3.4, L271–277] [I3 §0, L22]
7. **Entradas y salidas.** Hereda las 5 validaciones de I1 más acreditación estricta (`target_scope`, `source_mix_sha256` o sesión común, `offset=0`, `trim=0`, `lag=0`, `declared_polarity_inverted=false`). Salidas: `SDV.wav`, `SDI.wav` y `report.json` con estado de acreditación, suspensiones y entropía de pesos. [I3 §6.1, L356–370] [I3 §6.4, L406–409]
8. **Requisitos de validación y trazabilidad.** Métricas específicas, evaluación auditiva prioritaria/eliminatoria, experimentos futuros; separación estricta de evidencia demostrada vs. hipótesis. [I3 §5, L309–353] [I3 §7.1, L415–424]
9. **Decisiones documentales heredadas.** Principios invariables de §0 (derivación del Mix, no complementariedad, L/R estricto, prioridad de naturalidad y detalle minoritario); exclusión práctica de la variante 5 como ruta recomendada. [I3 §0, L18–24] [I3 §1.4, L115]
10. **Limitaciones y riesgos.** Suavizado temporal puede introducir borrosidad perceptible; incertidumbre del detector vocal y HPSS/flujo; dependencia de perfiles declarados `Φ_k`; ambigüedad física de `e_proj`/`e_quad` en polifonía; impacto auditivo de los modos L/R por verificar. [I3 §4, L281–308] [I3 §8.2, L448–452]
11. **Cuestiones abiertas.** Parámetros C1–C3 explícitamente pendientes de calibración experimental; D-11 (cardinalidad DES); **D-04 (alcance del piloto sintético, ver §D)**. [I3 §8.2, L453] [A]
12. **Referencias de sección.** §0 L14–29 · §1.2 L44 · §1.3 L92 · §1.4 L107–118 · §2.1 L121–128 · §2.2 L129–142 · §2.3 L143–151 · §3.1 L154 · §3.2 L162–199 · §3.3 L200–270 · §3.4 L271–280 · §4 L281–308 · §5 L309–353 · §6.1 L356–370 · §6.2 L371–397 · §6.3 L398–405 · §6.4 L406–409 · §7.1 L415–424 · §8.1 L440–444 · §8.2 L446–453 · §9 L457.

### C.4 · Investigación 4 — Consensos estadísticos y probabilísticos (`710dbc8f`, 486 líneas)

1. **Objetivo.** Investigar métodos estadísticos y probabilísticos de combinación con principios invariables y Opción C; cierre aprobado tras auditoría `READY_FOR_DOCUMENTARY_APPROVAL`. [I4 §0, L15–31] [I4 §8.1, L447]
2. **Función en el proyecto.** Cuarta línea: combinación óptima regularizada con modelado de incertidumbre, correlación de errores y redundancia entre modelos. [I4 §1.3, L82–104]
3. **Métodos y familias.** Cinco familias: (1) GLS/Bates-Granger regularizado con *shrinkage* y simplex; (2) fusión Bayesiana con prior externo vs. encogimiento hacia prior y *stacking* calibrado; (3A) EM de verosimilitud compuesta acotada; (3B) estimación iterativa regularizada no-EM; (4) *Three-Cornered Hat* (Grubbs) acotado — diagnóstico; (5) atenuación posterior tipo Wiener sobre incertidumbre — exploratoria. [I4 §1.4, L105–114] [I4 §3.3, L205–306]
4. **Representaciones y dominios.** Vía B (`mask_stft`) y Vía A (`complex_stft` con pesos convexos; `waveform` acotado `B=1` sin Wiener, según la matriz de restricciones de V2). [I4 §2.2, L133–144] [V2-01, L34]
5. **Cardinalidades y precondiciones.** Mínimos **por submodo** (§6.1): **Submodo Calibrado** — `K ≥ 2` entradas acreditadas con correspondencia al perfil calibrado; **Submodo Ciego** — `K ≥ 3` entradas acreditadas, con **`K ≥ 4` como recomendación general** (diagnóstico de Ω̂_c), distinta del mínimo contractual. K=1: sin consenso ni matriz de diferencias. Requisitos particulares: el submétodo **3A exige `K ≥ 3`**; **3CH** — `K ≥ 3` es mínimo algebraico teórico (§2.1) **bajo correlación neta nula** `σ_jm − σ_kj − σ_km = 0` (caso típico: todos los pares no correlacionados `σ_kj = 0`), junto a **estacionariedad** dentro de (m,b) y **muestreo suficiente** —no bajo la única formulación de «errores no correlacionados»—; método con **carácter diagnóstico** [H4-04]: si las correlaciones cruzadas son desconocidas y libres, el sistema es estructuralmente subdeterminado (C(K,2) ecuaciones observables frente a K + C(K,2) incógnitas) y **no se identifican varianzas reales**; **NNLS en `K ≥ 4`** opera bajo salvaguardas y **no** recupera varianzas reales bajo correlación desconocida. Con `K < 3` en modo ciego la fuente prevé **suspensión o degradación determinista** hacia `prior_weights` de I1, cuya remisión permanece **abierta** (CR-01.2 D-12) — no se inventa el prior ni la degradación se presenta como consenso ciego válido. No unificar (D-05, ver §D). [I4 §6.1, L380–382] [I4 §2.1, L124–131] [I4 §3.3, L265] [I4 §3.3, L287–300] [I4 §1.4, L113] [CR-01.2 §6, D-12, L86–104]
6. **Reglas estéreo L/R.** Regla Invariable 6: independencia estricta — matrices `Ω_c`, pesos `w*_c`, factores EM y salidas por canal, sin promediación entre canales. [I4 §3.4, L313–314] [I4 §0, L24]
7. **Entradas y salidas.** Hereda el contrato de I1 (`sample_rate`, 2 canales, longitud, finitud, SHA-256), las etiquetas `target_scope` de I2 y el **protocolo de acreditación de alineación temporal y polaridad por procedencia de I3** (§2.3: `source_mix_sha256`, offset/trim/lag en cero, polaridad nominal coherente; NCC diagnóstico auxiliar). Su §6.1 **reenumera `source_mix_sha256`**; la relación entre esa enumeración y la alternativa de sesión común de I3 permanece **abierta** (CR-01.2 D-02). Parámetros específicos por método en §6.2: `prior_weights` π(b) **como clave de I4** — I1 define `weighting_scheme` y `weights` pero **ningún campo general equivalente a `prior_weights`**, sin que se afirme equivalencia contractual — con la remisión del prior **abierta** en CR-01.2 D-12; `min_model_weight` admite `w_min ∈ [0, 1/K]` en la parametrización (§6.2) mientras §3.4 declara `w_min > 0` — discrepancia conservada (CR-01.2 D-09). Salidas: `SDV.wav`, `SDI.wav` y `report.json` con `stat_mode`, `calibration_source`, `ESS_diff`, número de condición. [I4 §6.1, L376–383] [I4 §2.3, L145–148] [I4 §6.2, L395–396] [I4 §6.4, L412–415] [CR-01.2 §6, L86–104]
8. **Requisitos de validación y trazabilidad.** Métricas específicas, criterios auditivos prioritarios/eliminatorios, diseño de experimentos controlados; separación estricta demostrado vs. deducción vs. hipótesis. [I4 §5, L340–373] [I4 §7.1, L421–429]
9. **Decisiones documentales heredadas.** Salvaguardas anti-descarte minoritario **distinguibles por método** (no un «piso convexo» único): piso `min_model_weight` —con la discrepancia `w_min > 0` (§3.4) vs `w_min ∈ [0, 1/K]` (§6.2), CR-01.2 D-09—; **techo de varianza `σ_max² < ∞` en 3A** (junto a `σ_min² > 0` y tolerancia de degeneración `σ_deg²`); **mezcla con piso `η_floor > 0`, exclusiva de 3B**; descuento explícito de redundancia; prohibición de confundir desacuerdo con error; independencia estéreo L/R. No se inventan valores, inicializaciones ni fallback. [I4 §3.4, L307–314] [I4 §6.2, L394–398] [CR-01.2 §6, D-09, L86–104]
10. **Limitaciones y riesgos.** Inobservabilidad del error común en inferencia ciega; límites de EM compuesto y 3CH bajo errores correlacionados; dependencia de representatividad de `D_cal`; brecha entre optimalidad `L2`/`log-score` y audición musical. [I4 §4, L318–339] [I4 §8.2, L452–455]
11. **Cuestiones abiertas.** Parámetros D1–D3 pendientes de calibración experimental (`δ_lw`, `σ_min²`, `w_min`, `γ_prior`, etc.); **D-05 (precondiciones por método, ver §D)**. [I4 §8.2, L456] [A]
12. **Referencias de sección.** §0 L15–31 · §1.3 L82–104 · §1.4 L105–114 · §2.1 L120–132 · §2.2 L133–144 · §2.3 L145–151 · §3.1 L154 · §3.2 L165 · §3.3 L205–306 · §3.4 L307–317 · §4 L318–339 · §5 L340–373 · §6.1 L376–383 · §6.2 L384–401 · §6.3 L402–411 · §6.4 L412–415 · §7.1 L421–429 · §8.1 L445–448 · §8.2 L450–456 · §9 L460.

### C.5 · Investigación 5 — Fusiones específicas para audio (`e8b98087`, 381 líneas)

1. **Objetivo.** Analizar familias de fusión de audio para SDV-SDI con separación estricta entre evidencia publicada, derivación matemática, hipótesis y no determinable. [I5 §0, L11–24] [I5 §7.1, L315–323]
2. **Función en el proyecto.** Quinta línea: **referencia transversal de representaciones y operadores de fusión** — inventaría las representaciones (§6.2) y sus condiciones de aplicación, sin sustituir los contratos específicos de I1–I4 ni la matriz normativa propia de I6 para H1–H3. La atribución de «gobierno del dominio de C1–C4 y C6» procede de la síntesis arquitectónica V2-03, **no de I5**, y aquí no se adopta como regla; cada restricción de compatibilidad se cita con su fuente y alcance exactos. [V2-03, L83] [I5 §1.2, L70] [I6 §2.2, L152]
3. **Métodos y familias.** Siete familias: fusión en onda; STFT compleja; magnitudes (con fase externa/Mix o compleja); máscaras binarias (solo diagnóstico); máscaras suaves; ratios y log-ratios (incluye logit de máscara); fusión multidominio/multirresolución. [I5 §1.2, L70–167]
4. **Representaciones y dominios.** Once valores de `fusion_representation` en §6.2 (`waveform`, `complex_stft`, `magnitude_with_mix_phase`, `magnitude_with_cpx_phase`, `soft_mask_proj`, `soft_mask_mag`, `unbounded_ratio_clipped`, `log_ratio_geom`, `logit_mask`, `binary_vote` —solo referencia diagnóstica—, `multi_res_subband`). Condiciones de equivalencia entre representaciones y precondiciones físicas de entrada sin alteración automática. [I5 §6.2, L283] [I5 §2.2, L175–183] [I5 §2.3, L184–193]
5. **Cardinalidades y precondiciones.** **Suspensión si `K = 0`** (o incompatibilidad de formato/alineación acreditada) según la secuencia operativa de §6.3 —no §2.1—, regla **propia de I5, no trasladable a I6** (véase §C.6.5); K=1 = modelo único sin fusión (§2.1); `K ≥ 2` suficiente en §2.1 para las vías allí agrupadas, sujeto a sus precondiciones. **Dos mecanismos de voto distintos, no intercambiables:** (a) **mayoría estricta sin empates** (§2.1): `K ≥ 3` impar o regla explícita de desempate en K par; (b) **voto ponderado inclusivo** (§1.2.4): `I[Σ_k w_k·M_k ≥ τ]` con τ ∈ (0,1] — el operador `≥` acepta la igualdad con el umbral, por lo que **la paridad impar de K no garantiza ausencia de empates con pesos desiguales** (ejemplo documental: K=3, pesos (1/2, 1/4, 1/4) y votos (1,0,0) alcanzan exactamente τ=1/2). Límites de esa fórmula —deducción **condicional** de CR-01.2 D-05, no regla vigente de I5—: **si los pesos son no negativos y normalizados (suma de pesos = 1)**, en τ=1 el voto equivale a unanimidad **entre los modelos con peso positivo**, y equivale a AND sobre los K modelos **únicamente cuando todos los pesos son estrictamente positivos**; **fuera de esas hipótesis no se afirma equivalencia alguna**. La condición OR de §1.2 (τ ≤ min_k w_k) no se cumple para ningún τ positivo si el mínimo de peso es cero. Dominio y normalización de los pesos, admisión de cero, empates y desempate permanecen **abiertos en CR-01.2 D-05** —sin aprobar aquí dominio, normalización ni criterio de desempate—; `binary_vote` sigue siendo solo diagnóstico. [I5 §6.3, L297] [I5 §1.2.4, L116–121] [I5 §2.1, L170–174] [I5 §2.2, L175–182] [CR-01.2 §6, D-05, L86–104]
6. **Reglas estéreo L/R.** Separación estéreo estricta en §3.3; `stereo_mode: "strict_independent_lr"` obligatorio e invariable. [I5 §3.3, L221–227] [I5 §6.2, L294]
7. **Entradas y salidas.** Reutiliza la infraestructura común I1–I4: validaciones de `sample_rate`, 2 canales L/R, longitud N, finitud, SHA-256 y `target_scope`, y —según §2.3 y §6.1— **acreditación de alineación temporal y polaridad por procedencia (`source_mix_sha256`), sin correcciones automáticas**; no se reenumera la alternativa de sesión común de I3 (**abierta**) y **la excepción de admisión de I6 no se extiende a I5** (CR-01.2 D-02). Parámetros de §6.2: `stft_params` (NOLA vs COLA según corresponda), `ratio_safety_params` (`den_eps`, `num_eps`, `mask_floor_eps` = ε_floor, `mix_energy_floor` = E_floor), pisos diagnósticos, fallbacks `low_energy_fallback_mode` y `unreliable_phase_fallback_mode` (sin passthrough del Mix), cascada determinista de 3 pasos para `magnitude_with_cpx_phase`. [I5 §6.1, L278–280] [I5 §6.2, L284–293] [I5 §6.3, L296–312]
8. **Requisitos de validación y trazabilidad.** Métricas diagnósticas no concluyentes; evaluación auditiva prioritaria/eliminatoria; alternativas candidatas a experimentación futura sin declarar ganador. [I5 §5, L249–275]
9. **Decisiones documentales heredadas.** (a) no equivalencia real entre operadores de fusión; (b) la resta al Mix exige coherencia temporal y marco de referencia compartido; (c) experimentación comparativa sin ganador anticipado; (d) protección de detalles musicales minoritarios. [I5 §8.1, L339–342] [I5 §0, L21]
10. **Limitaciones y riesgos.** Parámetros STFT y pisos numéricos sin calibrar; dispersión de fase desconocida entre arquitecturas externas; brecha entre métricas de consistencia/SDR y calidad perceptual. [I5 §4, L228–248] [I5 §8.2, L345–347]
11. **Cuestiones abiertas.** **D-02 (adenda numérica pendiente, ver §D)**; **D-03 (log_ratio_geom vs logit_mask, ver §D)**; en CR-01.2 permanecen abiertas D-05…D-08 sobre I5. [I5 §8.2, L344–347] [CR-01.2 §6, L86–104] [A]
12. **Referencias de sección.** §0 L11–24 · §1.1 L30–69 · §1.2 L70–167 · §2.1 L170–174 · §2.2 L175–183 · §2.3 L184–193 · §3.1 L196 · §3.2 L212 · §3.3 L221–227 · §4 L228–248 · §5 L249–275 · §6.1 L278–280 · §6.2 L281–294 · §6.3 L296–312 · §7.1 L315–323 · §8.1 L339–342 · §8.2 L344–347 · §8.3 L349–351 · §9 L355.

### C.6 · Investigación 6 — Consensos híbridos (`c4873d36`, 474 líneas)

1. **Objetivo.** Explorar combinaciones híbridas bajo el principio de parsimonia: no asume que combinar familias sea superior, y exige justificar cada etapa. [I6 §0, L29–32]
2. **Función en el proyecto.** Sexta línea exploratoria y no obligatoria: evalúa H1–H3 frente a familias simples con ablación obligatoria; `none_single_family` es la opción declarada por defecto hasta justificación. [I6 §0, L29–32] [I6 §6.2, L355]
3. **Métodos y familias.** Tres arquitecturas intra-rama candidatas: H1 fusión multi-resolución por subbandas con ponderación por banda/régimen; H2 prior estructural anti-redundancia + enrutamiento contextual suave; H3 selección de subconjunto competente + agregación suave (DES + lineal o Huber). Más la especialización asimétrica entre ramas (§1.3.B) y cinco anti-patrones AP-1…AP-5 (§1.3.C). [I6 §1.3, L83–125] [I6 §3.2, L202–280]
4. **Representaciones y dominios.** La tabla de §2.2 es **la única matriz normativa** de compatibilidad de H1–H3: H1 exterior `multi_res_subband` con bancos `soft_mask_proj`/`complex_stft` (`waveform` solo interno en H1a); H2 exterior `soft_mask_proj` o `complex_stft`; H3 `soft_mask_proj`, `soft_mask_mag` o `complex_stft`, excluyendo `log_ratio_geom` tras DES. Combinaciones no listadas quedan excluidas; las rutas simples (`none_single_family`) se rigen **por su propia investigación y por §6.1** — remisión doble cuyo alcance de admisión **no resuelve la fuente**: la excepción de §6.1 frente a los requisitos de la investigación propia de la ruta es una tensión **abierta** (CR-01.2 D-02). [I6 §2.2, L152–162] [I6 §6.1, L345–350]
5. **Cardinalidades y precondiciones.** K=1 no define topología; K=2 solo H1 con condiciones; K=3 H1 y H3 (Huber suave si soporte efectivo ≥ 3 y escala positiva conforme a §3.2); K ≥ 4 H1/H2/H3 con guardas; H2 exige K ≥ 4. **K=0: las fuentes de I6 no establecen regla explícita equivalente** (la tabla §2.1 comienza en K=1); la suspensión por K=0 es de I5 §6.3 y **no se traslada** a I6 — ausencia conservada como cuestión abierta (§C.6.11), **sin inventar** suspensión, degradación ni fallback. [I6 §2.1, L129–145] [I6 §3.2, L255–279] [I6 §6.1, L345–350] [I5 §6.3, L297] [A]
6. **Reglas estéreo L/R.** Flujo conceptual desacoplado por rama y canal conforme a Reglas Invariables 1–6; todo análisis de descriptores, matrices, pesos y síntesis por separado para L y R. [I6 §3.1, L179–201] [I6 §0, L38]
7. **Entradas y salidas.** Conserva controles de integridad, formato, codificación, frecuencia idéntica al Mix, estéreo 2 canales, longitud exacta y finitud; añade **trazabilidad al Mix mediante `source_mix_sha256` y homogeneidad de `target_scope` por rama**. **No exige certificación externa de alineación o polaridad** ni manifiestos de evidencia: NCC, `declared_offset_samples`, `declared_trim_samples`, `known_residual_lag_samples` y polaridad **no son condiciones de bloqueo** (la NCC, si se reporta, es indicio auxiliar). **Esta excepción no se extiende automáticamente** a las rutas simples remitidas a su propia investigación y a §6.1 (§C.6.4) ni a I3–I5 (CR-01.2 D-02). Esquema declarativo configurable por rama (`hybrid_topology`, `stage_domain`, parámetros de seguridad). `report.json` obligatorio por etapa con trazabilidad completa. [I6 §6.1, L345–348] [I6 §6.2, L352–379] [I6 §6.3, L380–389]
8. **Requisitos de validación y trazabilidad.** Ablación obligatoria frente a familias simples (principio de comparación); métricas objetivas específicas de hibridación (diagnósticas, no concluyentes); evaluación auditiva y experimentos E1–E3. [I6 §5, L303–342]
9. **Decisiones documentales heredadas.** Parsimonia: si una simple iguala o supera perceptualmente a una híbrida, conservar la simple; criterios explícitos para preferir solución simple (§2.3); protección prioritaria del detalle minoritario; prohibición de cadenas que castiguen reiteradamente consonantes, respiraciones, transitorios o colas. [I6 §0, L32] [I6 §2.3, L166–176] [I6 §0, L39]
10. **Limitaciones y riesgos.** Ninguna arquitectura híbrida cuenta con evidencia auditiva de superioridad; todos los parámetros heredados de I2–I5 y los umbrales de redundancia sin calibrar; la decisión de integración (uno, dos o tres motores) aplazada. [I6 §4, L281–302] [I6 §8.2, L434–437]
11. **Cuestiones abiertas.** **D-06 (H1–H3 sujetas a evaluación, ver §D)**; experimentos E1–E3 pendientes; ausencia de regla explícita de K=0 en I6 (§2.1 comienza en K=1; la regla de I5 §6.3 no se traslada); C7 `NOT_EXECUTED`. [I6 §8.1, L430] [I6 §8.2, L435] [I6 §2.1, L129–145] [A]
12. **Referencias de sección.** §0 L25–42 · §1.1 L47 · §1.2 L71 · §1.3 L83–125 · §2.1 L129–145 · §2.2 L146–162 · §2.3 L166–176 · §3.1 L179–201 · §3.2 L202–280 · §4 L281–302 · §5.1 L305 · §5.2 L311 · §5.3 L319–342 · §6.1 L345–351 · §6.2 L352–379 · §6.3 L380–389 · §7.1 L392–400 · §8.1 L417–430 · §8.2 L434–437 · §8.3 L439.

---

## D. Registro de discrepancias

Asuntos conservados explícitamente. **Ninguno se resuelve en este documento.** Donde una discrepancia ya está registrada en CR-01.2, se mantiene además allí con su propia numeración (§D.7).

### D-01 · Estado de I2

- **Asunto.** El índice oficial (`README` de `G-mini_v2`) refleja a I2 como `aprobado documentalmente` (cierre aprobado tras auditoría técnica y correcciones H9–H14), mientras el documento de I2 presenta **estados internos coexistentes**: el título de su §8 («Pendiente de aprobación tras correcciones H9–H14»), el contenido de su §8.1 («`en investigación` — correcciones H9–H14 aplicadas; pendiente de aprobación explícita del usuario/auditoría antes de iniciar formalmente la Investigación 3») y su cierre («Pendiente de revisión y aprobación formal de cierre de la Investigación 2…»). Las tres fuentes se registran como coexistentes; **no** se establece precedencia entre ellas ni se califica ninguna de «antigua» sin evidencia.
- **Fuentes.** [README L15] [I2 §8, L340] [I2 §8.1, L342–348] [I2 cierre, L364] [CR-01.2 §6, D-01, L86–104]
- **Dato añadido.** La ficha operativa **C2 v0.4 recibió aprobación documental del propietario** (`OWNER_DECISION` de Will), sin cerrar por ello la discrepancia sobre el estado de I2: la aprobación de la ficha **no resuelve** la discrepancia de la investigación. [V2-01, L130] [V2-02, L81, L134]
- **Tratamiento.** Se conservan ambos estados sin resolverlos. **No** se modifica el documento original de I2.
- **Estado: ABIERTA.**

### D-02 · I5 y su adenda numérica

- **Asunto.** El documento principal de I5 está **aprobado documentalmente**, mientras que la adenda numérica (tres revisiones en el LAB) sigue **pendiente de aprobación humana**. Son dos estados distintos que no deben confundirse.
- **Fuentes.** I5: [README L18] [I5 §8.3, L349–351]. Adendas @ `17f9906`: `PROPUESTA` [L5] «propuesta documental pendiente de aprobación»; `SEGUNDA` [L5] ídem; `TERCERA` [L5] «listo para someter a aprobación documental. Las políticas propuestas aún requieren aprobación humana» y [L82] «la aprobación efectiva y la implementación siguen pendientes. Sin validación experimental». CR-01.2 las registra como antecedentes pendientes que **no** cierran sus D-05, D-06 ni D-07. [CR-01.2 §8, L116–121]
- **Tratamiento.** Se declaran ambos estados por separado. Las fórmulas y reglas de las adendas **no** forman parte del contrato normativo vigente hasta aprobación humana.
- **Estado: PENDIENTE de aprobación humana.**

### D-03 · `log_ratio_geom` y `logit_mask`

- **Asunto.** No atribuir a ambos el mismo riesgo AM–GM. El **veto multiplicativo AM–GM** corresponde a `log_ratio_geom`: por la desigualdad aritmético-geométrica, con **peso positivo** en el modelo y **sin piso efectivo** en el ratio, un único `r_k → 0` veta el producto y arriesga borrar consonantes, respiraciones o colas. El riesgo de `logit_mask` es **diferente**: con `clamp` fijo dentro de su dominio, `η_k` permanece **acotado** y el sigmoid resultante se mantiene en (0,1) — saturación fuerte pero dependiente de `ε_floor`, no divergente. [I5 §1.2.6, L145–150]
- **Alcance de la prohibición.** I5 **no** prohíbe `log_ratio_geom`: su §5.3.2 propone expresamente «exploración acotada de ratios / log-ratios con piso en `branch_sdi` vs `branch_sdv`». La prohibición estricta pertenece únicamente a I6 §2.2 dentro de H1/H2/H3. [I5 §5.3.2, L270] [V2-04, L136] [V2-03, L88] [I6 §2.2, L159–162]
- **Tratamiento.** No extender automáticamente recomendaciones de I5 a representaciones que la investigación no haya autorizado expresamente; no confundir la exploración acotada con autorización de producción.
- **Estado: ABIERTA como advertencia de lectura.**

### D-04 · I3 y validación sintética

- **Asunto.** El piloto sintético de C3 —**campaña inicial: 48 PASS, 1 FAIL (D06) y 1 caso opcional `NOT_EXECUTED`**— más la **campaña complementaria** de 8 PASS suman **56 PASS acumulados** («no se duplican por repetir la adenda»); la validación sintética de C1 (34 PASS) **tampoco demuestra** integración, funcionamiento con audio real ni calidad perceptual. Las dos campañas de C3 se registran por separado y **no se suman dos veces**.
- **Alcance probatorio (sin elevarlo).** Los 56 PASS están acotados a la validación inicial y a su adenda complementaria: «ese resultado pertenece al piloto. No demuestra que la arquitectura operativa propuesta aquí esté implementada, integrada ni validada». [Ficha C3 v0.2, L612, L614, L622]
- **FAIL histórico D06 — adicional y no contractual; se conserva como FAIL.** D06 fue una comprobación **adicional** de identidad byte a byte del contenedor WAV: la diferencia quedó localizada en metadatos RIFF/PEAK con muestras y SHA de muestras coincidentes, y «por sí solo no demuestra incumplimiento contractual». **No se convierte en PASS** por esa coincidencia. [Ficha C3 v0.2, L615] [INFORME inicial, L9] [INFORME adenda, L19]
- **Caso opcional no ejecutado.** La campaña inicial incluye 1 caso `NOT_EXECUTED` opcional, reportado **por separado** de los 48 PASS y del FAIL D06. [Ficha C3 v0.2, L616] [INFORME inicial, L9]
- **Registro de la campaña complementaria (verificado).** La adenda complementaria **conserva** su registro independiente de resultados: `auditorias/adenda_validacion_inv3/resultados.json` (8 PASS; claves `base`, `C7`, `environment`, `results`) @ `e1aab67e`, blob `cb962ff7`, junto al registro inicial `auditorias/validacion_inv3/resultados.json` @ `d765452`, blob `d77b8b06`. Verificado en el árbol del repositorio; no procede registrar su pérdida.
- **C7 permanece `NOT_EXECUTED`.** [Ficha C3 v0.2, L620] [I6 §8.1, L430]
- **Fuentes del alcance.** [V2-02, L14] (C1: «Integración en motor de producción, MVSEP real y evaluación perceptual con música real: `NOT_EXECUTED` / `NOT_EVALUATED`») [V2-02, L144] (C3: «No integrado en motor principal; audio real y escucha: `NOT_EXECUTED`») [I3 §8.1, L443] (la aprobación documental «no implica validación auditiva ni experimental»).
- **Tratamiento.** El piloto se registra como validación sintética acotada a su alcance; no se presenta como validación de I3 en producción ni como evidencia perceptual.
- **Estado: conservada como restricción de interpretación.**

### D-05 · I4 y sus precondiciones

- **Asunto.** No unificar artificialmente los requisitos de **cardinalidad**, **identificabilidad** y **parametrización** de todos los métodos estadísticos de I4, ni resumirlos en una sola condición. Mínimos documentados en §6.1: **Submodo Calibrado** `K ≥ 2` acreditadas; **Submodo Ciego** `K ≥ 3` acreditadas con `K ≥ 4` como **recomendación general** (distinta del mínimo y de la condición NNLS `K ≥ 4`); **3A exige `K ≥ 3`**; con `K < 3` en ciego, la fuente prevé **suspensión o degradación determinista** hacia `prior_weights` de I1 cuya remisión permanece abierta (CR-01.2 D-12). Salvaguardas **diferenciadas**: techo de varianza `σ_max²` en 3A, mezcla con piso `η_floor` exclusiva de 3B, piso `min_model_weight` con discrepancia `w_min > 0` (§3.4) vs `w_min ∈ [0, 1/K]` (§6.2) — CR-01.2 D-09. I1 define `weighting_scheme`/`weights` sin campo equivalente a `prior_weights`: **sin equivalencia contractual**.
- **Fuentes.** [I4 §1.3, L82–104] [I4 §1.4, L107–114] [I4 §2.1, L120–132] [I4 §3.3, L265] [I4 §3.4, L307–314] [I4 §6.1, L380–382] [I4 §6.2, L384–401] [I4 §8.2, L453–454] [I1 §6.2, L279–287] [CR-01.2 §6, D-09/D-12, L86–104]
- **Tratamiento.** Se conserva la heterogeneidad de precondiciones como propiedad del documento; **sin resolver CR-01.2 D-09 ni D-12**; cualquier consolidación requiere decisión explícita, no esta matriz.
- **Estado: ABIERTA como restricción de redacción.**
- **Aviso de numeración.** Este D-05 **no** es el D-05 de CR-01.2 (que trata del dominio y normalización de pesos del voto ponderado). Ver §D.7.

### D-06 · I6 y arquitecturas híbridas

- **Asunto.** H1, H2 y H3 son **propuestas sujetas a evaluación**. No constituyen arquitecturas ganadoras ni autorizaciones de implementación.
- **Fuentes.** [I6 §0, L29–32] (carácter exploratorio y no obligatorio; parsimonia) [I6 §5.1, L305–310] (ablación obligatoria frente a familias simples) [I6 §8.1, L422–430] (aprobación documental sin validación experimental; C7 `NOT_EXECUTED`) [I6 §8.2, L435] (justificación empírica pendiente) [README L30] (ningún método ganador sin evidencia experimental real).
- **Tratamiento.** Se conservan como candidatas [P]; ninguna ruta híbrida se declara preferente y `none_single_family` permanece como opción por defecto hasta justificación. [I6 §6.2, L355]
- **Estado: ABIERTA.**
- **Aviso de numeración.** Este D-06 **no** es el D-06 de CR-01.2 (que trata de las unidades de `den_eps` en H5-C01). Ver §D.7.

### D.7 · Relación con el registro de CR-01.2

CR-01.2 @ `3b11d63` mantiene su propio registro de doce discrepancias (D-01…D-12) [CR-01.2 §6, L86–104], abierto íntegramente en estado **P**. Este documento no lo modifica ni lo cierra. Correspondencias y avisos de numeración:

| Este documento | CR-01.2 | Relación |
| :--- | :--- | :--- |
| D-01 (estado de I2) | D-01 | **Mismo asunto.** |
| D-02 (adenda I5) | tratado en §8 / C-03 | Complementario: aquí se registra el estado de aprobación de las adendas. |
| D-03 (log_ratio vs logit) | — | Propio de esta matriz (observación de V2 e I5). |
| D-04 (piloto sintético I3) | — | Propio de esta matriz. |
| D-05 (precondiciones I4) | D-05 (**distinto**: voto ponderado de I5 — dominio/normalización de pesos, admisión de cero, empates y desempate; véase §C.5.5) | **Numeración distinta, no confundir.** Su estado en CR-01.2 permanece **P** (abierta). |
| D-06 (H1–H3 propuestas) | D-06 (**distinto**: unidades de `den_eps`) | **Numeración distinta, no confundir.** |
| — | D-02, D-03, D-04, D-07…D-12 | Permanecen abiertos en CR-01.2; este documento no los reproduce ni los altera. |

### D.8 · Hallazgos adicionales (conservados, no resueltos)

- **H-1 · Colisión de numeración.** Las numeraciones D-01…D-06 (este documento), D-01…D-12 (CR-01.2) y las referencias D-05…D-08 de V2 (que apuntan a CR-01.1/CR-01.2) coinciden parcialmente en forma y difieren en contenido. Se documenta para evitar lecturas cruzadas erróneas. No se unifican numeraciones sin autorización.
- **H-2 · V2 agrupa AM–GM para ambas representaciones.** `V2-03` [L118] afirma que «`log_ratio_geom` y `logit_mask` sufren veto AM-GM», mientras que `V2-04` [L136] atribuye el veto AM–GM solo a `log_ratio_geom` y I5 [L150] describe el riesgo de `logit_mask` como doble saturación dependiente de `ε_floor`. Se conserva la distinción de I5 (D-03) sin corregir unilateralmente ningún documento.
- **H-3 · Contratos de admisión no equivalentes entre I3–I6 (R1-A03).** Las diferencias de acreditación temporal/polaridad y de bloqueos entre I3, I4, I5 e I6 ya están registradas en CR-01.2 (su D-02, de alineación/procedencia). R2 las separa en §B.7–8 y §C sin equipararlas, sin convertir la salvaguarda del piloto de I3 en regla universal y sin resolver CR-01.2 D-02. [CR-01.2 §6, D-02, L86–104]
- **H-4 · Atribución normativa no seguida de I5 (R1-A06).** `V2-03` [L83] presenta a C5 como «gobierna el dominio de C1–C4 y C6»; I5 no establece esa jerarquía y I6 §2.2 [L152] es la matriz normativa propia de H1–H3. R2 reformula §C.5.2 atribuyendo la frase a V2-03 y **sin** adoptarla como regla. [V2-03, L83] [I6 §2.2, L152]

---

## E. Estado de aprobación

### E.1 Los siete estados que deben distinguirse

| # | Estado | Definición operativa |
| :--- | :--- | :--- |
| 1 | **Investigación original aprobada** | Cierre documental de la investigación aprobado conforme a la Opción C. |
| 2 | **Ficha operativa aprobada** | Decisión de diseño (`OWNER_DECISION`) del propietario sobre una ficha C1–C6. |
| 3 | **Aprobación documental pendiente** | Documento listo o propuesto pero sin aprobación humana efectiva. |
| 4 | **Validación sintética realizada** | Pruebas sintéticas ejecutadas y cerradas **dentro de su alcance acotado**. |
| 5 | **Integración no ejecutada** | Ninguna ficha está integrada en motor de producción. |
| 6 | **Evaluación con audio real no ejecutada** | Sin separaciones ni pruebas sobre audio real. |
| 7 | **Evaluación perceptual no ejecutada** | Sin escucha humana ni juicio de calidad perceptual. |

### E.2 Mapa por entidad

| Entidad | Estado 1 | Estado 2 | Estado 3 | Estado 4 | Estados 5–7 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **I1** | `aprobado documentalmente` [README L14] | — | — | — | `no ejecutado` / `no evaluado` / `no implementado` [README L14] |
| **I2** | `aprobado documentalmente` según índice [README L15]; **estados internos coexistentes → D-01**: §8 «Pendiente de aprobación» [I2 L340], §8.1 «`en investigación`… pendiente de aprobación explícita» [I2 L342–348], cierre «pendiente de revisión y aprobación formal» [I2 L364] | — | — | — | `no ejecutado` / `no evaluado` / `no implementado` [README L15] |
| **I3** | `aprobado documentalmente` [README L16] [I3 §8.1, L442] | — | — | — | `no ejecutado` / `no evaluado` / `no implementado` [I3 §8.1, L444] |
| **I4** | `aprobado documentalmente` [README L17] [I4 §8.1, L447] | — | — | — | `no ejecutado` / `no evaluado` / `no implementado` [I4 §8.1, L448] |
| **I5** | `aprobado documentalmente` [README L18] [I5 §8.3, L350] | — | **adenda numérica pendiente → D-02** | — | `no ejecutado` / `no evaluado` / `no implementado` [I5 §8.3, L351] |
| **I6** | `aprobado documentalmente` [README L19] [I6 §8.1, L422] | — | — | — | `no ejecutado` / `no evaluado` / `no implementado`; C7 `NOT_EXECUTED` [I6 §8.1, L430] |
| **Ficha C1** (C1-CR02) | — | aprobada (`OWNER_DECISION`) [V2-02, L14] | — | `34 PASS` en alcance auditado [V2-02, L14] | integración, MVSEP real y percepción: `NOT_EXECUTED` / `NOT_EVALUATED` [V2-02, L14] |
| **Ficha C2 v0.4** | — | **aprobada documentalmente por Will (`OWNER_DECISION`)** [V2-01, L130] [V2-02, L81] | — | — | D-01 abierta sobre I2 [V2-01, L130] |
| **Ficha C3 v0.2** | — | aprobada documentalmente (`OWNER_DECISION`) [V2-02, L144] | — | campaña inicial: `48 PASS` + **1 FAIL `D06`** (contenedor RIFF/PEAK con muestras y hash coincidentes; adicional y no contractual) + **1 opcional `NOT_EXECUTED`**; campaña complementaria: `8 PASS` — **56 PASS acumulados sin duplicar** [INFORME inicial, L9] [Ficha C3 v0.2, L614–616] → **D-04** | «No integrado en motor principal; audio real y escucha: `NOT_EXECUTED`» [V2-02, L144]; **C7 `NOT_EXECUTED`** [Ficha C3 v0.2, L620] |
| **Ficha C4 v0.2** | — | revisión técnica favorable de Cris; **aprobación de Will PENDIENTE** [V2-01, L132] | aprobación pendiente | — | — |
| **Ficha C5 / C6** | — | ficha operativa **pendiente de consolidación** [V2-01, L133–134] | adendas LAB pendientes (C5) [V2-01, L133] | — | `none_single_family` por defecto; C7 `NOT_EXECUTED` (C6) [V2-01, L134] |

### E.3 Reglas de no conversión

1. Aprobación **documental** de una investigación o ficha ≠ aprobación de implementación, integración ni ejecución. [README L15–19] [I3 §8.1, L443]
2. Validación **sintética** (34/56 PASS) ≠ funcionamiento con audio real ≠ calidad perceptual. → D-04.
3. Aprobación del **documento principal** de I5 ≠ aprobación de su adenda numérica. → D-02.
4. Estado del **índice** ≠ estado del **texto interno** cuando difieren: se conservan ambos. → D-01.
5. Una arquitectura **candidata** (H1–H3) ≠ arquitectura ganadora. → D-06.
6. Un método **documentado** como viable no está validado experimentalmente por estar documentado.
7. Ninguna discrepancia abierta se convierte en decisión de diseño por esta matriz.

---

## F. Alcance, limitaciones y confirmaciones

**Ejecutado:** lectura y verificación de las fuentes fijadas por SHA (README + I1–I6 @ `9025a4e9`; CR-01.2 @ `3b11d63`; informes V2 @ `d2cf9bb`; adendas @ `17f9906`; informe de auditoría de CodeRabbit sobre R1 @ `1f849c5d`); consolidación documental en este único archivo (revisión R2, corrección puntual R3 de §B.8, revisión R4 con H-R3-01…05 de la segunda auditoría de CodeRabbit y revisión R5 con R4-A01…A03 de la tercera @ `4c6da56f`); registro de discrepancias sin cerrarlas.

**NOT_EXECUTED (por diseño y por restricción):**
- `NOT_EXECUTED` — modificación de los seis documentos originales, de CR-01.2, de los informes V2 o de las adendas.
- `NOT_EXECUTED` — cambios de código, implementación de algoritmos o modificación de motores.
- `NOT_EXECUTED` — pruebas sintéticas, de estrés, de regresión o cualquier ejecución de audio/WAV.
- `NOT_EXECUTED` — ejecución de motores de separación o experimentos E1–E3.
- `NOT_EXECUTED` — elaboración de las fichas C1–C6 u otros documentos de arquitectura (a la espera de nuevas instrucciones).
- `NOT_EXECUTED` — merges, pull requests, cherry-picks, resets ni force-push.

**Límites de este documento:** V0.1 es una consolidación de referencia para la dirección técnica. Su publicación (R5) **no** significa aprobación técnica: R1, R3 y R4 recibieron las tres auditorías de CodeRabbit (NO APTO en las tres; R4-A01…A03 atendidos en R5); a partir de aquí el flujo es auditoría de Cris sobre R5 → posterior revisión de CodeRabbit sobre el SHA exacto de R5 → comparación de dictámenes → decisión de Will. La aprobación final corresponde a Will.
