<!-- coderabbit-ai-generated:v1 -->

# Segunda auditoría independiente de la matriz contractual I1–I6 — R3

## A. Identificación

- **Repositorio:** `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`.
- **Documento auditado:** [MATRIZ_CONTRACTUAL_SEIS_INVESTIGACIONES_I1_I6_V0_1.md](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/6a4143a3f429de4d7822877dce8ee9d0d59c2f44/auditorias/continuidad/MATRIZ_CONTRACTUAL_SEIS_INVESTIGACIONES_I1_I6_V0_1.md), revisión R3, ruta `auditorias/continuidad/`.
- **SHA auditado:** `6a4143a3f429de4d7822877dce8ee9d0d59c2f44`; **padre R2:** `e95a02cdc41efbc312f402709e634e00b5a4ac23`; **R1:** `dd8c715cfbde6fba19985eab5fa52b09bf753c65`.
- **Rama consultada:** `arena/60e5f1f0-sdv-sdi-sgm-coderabbit-lab`, cuya referencia remota apuntaba al SHA auditado al comprobarla. **Rama de publicación de esta auditoría:** `coderabbit/respond-spanish-greeting/a1252bd4`.
- **Fecha de revisión:** 2026-12-15 UTC. SHA-256 de los bytes de R3: `036fa37d1381a12d0096b964e23c60f21c2d3b2243b888466600f41da7898d45`; blob Git `f2bc3163164e350881d837bb0734400d910a35d1`.

### Fuentes y convención de citas

Las líneas I1–I6 y del índice corresponden exclusivamente al commit **`9025a4e951763216c53e8af00cd30da59b5886ac`** de `Yasuken1986/G-mini_v2`: [I1](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md), [I2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md), [I3](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md), [I4](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_4_Consensos_Estadisticos_y_Probabilisticos.md), [I5](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_5_Fusiones_Especificas_para_Audio.md), [I6](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_6_Consensos_Hibridos.md) e [índice](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/README.md).

Complementos consultados: [CR-01.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3b11d63b35cde3fa33298c28a8673815e3eaa919/auditorias/continuidad/CR_01_MATRIZ_CONTRACTUAL_SEIS_CONSENSOS.md) @ `3b11d63b35cde3fa33298c28a8673815e3eaa919`; [auditoría R1](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/1f849c5dd43aa47ecb43f76047a5ce57a0aaeda3/auditorias/continuidad/AUDITORIA_CODERABBIT_MATRIZ_CONTRACTUAL_I1_I6_R1.md) @ `1f849c5dd43aa47ecb43f76047a5ce57a0aaeda3`; [informes Antigravity V2](https://github.com/Yasuken1986/Antigravity-G-mini/tree/d2cf9bb720850d5f75c0c72647aa78d0da0dbc38/informes) @ `d2cf9bb720850d5f75c0c72647aa78d0da0dbc38`; adendas I5 @ `17f9906686970f0b47df3161fa9a2edc7e6f8522`; [ficha C3 v0.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/60b967e28b6e42237c09b274943320843c0d13e4/auditorias/continuidad/DISENO_OPERATIVO_CONSENSO_3_V0_2.md) @ `60b967e28b6e42237c09b274943320843c0d13e4`; [informe y resultados complementarios I3](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/tree/e1aab67e68b0b54d3c3ada84632ef315d4be87bf/auditorias/adenda_validacion_inv3) @ `e1aab67e68b0b54d3c3ada84632ef315d4be87bf`; [resultados iniciales I3](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/d765452978bd56c08667f7c1bda1b5e7d25b6cd6/auditorias/validacion_inv3/resultados.json) @ `d765452978bd56c08667f7c1bda1b5e7d25b6cd6`.

R3 Lx significa línea x de la matriz en el SHA auditado. Las fuentes complementarias documentan contexto y decisiones, sin sustituir los contratos originales.

## B. Seguimiento de A01–A10 de la auditoría R1

| ID | Descripción | Estado | Evidencia en R3 | Fuente original y razonamiento |
| --- | --- | --- | --- | --- |
| A01 | I2 y peso conjunto L/R | **RESUELTO** | §B.4 L72; §C.2.6 L114; §C.3.6 L129. | I2 §6.3.B L276–286 acopla la decisión por una distancia de residuos normalizados y aplica el mismo peso a señales separadas; I3 §3.4 L271–277 distingue el modo experimental; I1 §6.2 L286–287 exige igualdad para todos sus esquemas. R3 recoge estas diferencias. |
| A02 | Cardinalidad I4 | **PARCIALMENTE RESUELTO** | §C.4.5 L143 y D-05 L224. | I4 §6.1 L380–382 exige K≥2 calibrado y K≥3 ciego, recomienda K≥4 para diagnóstico; §3.3 L265 fija K≥3 para 3A. R3 lo incorpora, pero su formulación de 3CH excluye casos de correlación neta nula sin que todos los pares deban ser no correlacionados. Véase H-R3-03. |
| A03 | Acreditación I5/I6 | **PARCIALMENTE RESUELTO** | §B.7–8 L78–80, §C.4.7 L145, §C.5.7 L160, §C.6.7 L175, H-3 L256. | I5 §6.1 L279 exige acreditación por procedencia; I6 §6.1 L346–348 no exige certificación externa ni usa los metadatos como bloqueo en su contrato de entrada. La distinción principal se incorporó. No se explicita suficientemente la tensión entre §6.1 y la remisión a rutas simples de I6 §2.2 L162, ni el alcance de SHA/sesión entre I3 e I4–I5; véase H-R3-02. |
| A04 | Máscaras y recorte de I2 | **PARCIALMENTE RESUELTO** | §C.2.4–5 L112–113 y §C.2.9 L117. | I2 §6.2 L245–249 define `projected_real`, `magnitude_ratio` y la guarda K−p_low−p_high≥2; §8.2 L352 añade K≥4 para recortes no degenerados. Se conservan ambas formulaciones y la reserva sobre Tukey complejo. R3 introduce una condición de fase «entre L y R» que I2 §2.2 L93 refiere a las entradas respecto del Mix. Véase H-R3-01. |
| A05 | I4: `prior_weights` y `w_min` | **RESUELTO** | §C.4.7 y .9 L145–147; D-05 L224–226. | I1 §6.2 L279–287 define `weighting_scheme`/`weights`; I4 §6.1 L382 remite a `prior_weights`, y §3.4 L310 y §6.2 L395 mantienen formulaciones distintas del piso. R3 mantiene CR-01.2 D-09/D-12 abiertas y distingue las guardas de 3A y 3B. |
| A06 | Autoridad transversal de I5 | **RESUELTO** | §C.5.2 L155; H-4 L257; D-02 L198–201. | La tesis de que C5 gobierna los demás dominios procede de V2-03 L83. I5 §1.2 no establece esa jerarquía, e I6 §2.2 L152 define su propia tabla híbrida. R3 atribuye la tesis sin adoptarla y deja adendas pendientes. |
| A07 | Estado documental de I2 | **RESUELTO** | D-01 L188–194; §E.2 L280. | Índice L15 frente a I2 §8 L340, §8.1 L342–346 y cierre L364: se conservan los estados en conflicto sin decidir precedencia. La aprobación de la ficha C2 no resuelve el estado de la investigación. |
| A08 | Límites log-ratio/logit y K=0 | **RESUELTO** para el hallazgo original | D-03 L203–208; §C.5.5 L158. | I5 §1.2.6 L143–150 distingue el producto geométrico del logit; §6.3 L297, no §2.1, prevé suspensión K=0. R3 añade la condición de peso positivo y ausencia de piso efectivo, y cita §6.3 para I5. El encargo actual menciona K=0 de **I6**: véase la salvedad en D, H-R3-04. |
| A09 | Trazabilidad Git | **RESUELTO** | §A.2 L27 y §F L305–315. | R3 distingue la merge-base consultada, el padre de R1 y la auditoría en otra rama. Se confirmó la cadena real R1→R2→R3; los roles de los SHAs son distintos. |
| A10 | Historia del piloto I3 | **RESUELTO** | D-04 L210–220; §E.2 L287. | El JSON inicial registra 48 PASS, 1 FAIL y 1 NOT_EXECUTED; el complementario registra 8 PASS. El informe de adenda L16–20 conserva D06 como FAIL adicional de contenedor, sin convertir coincidencia de muestras en PASS. C7 permanece NOT_EXECUTED. |

## C. Auditoría de la corrección R3 §B.8

| Investigación | Fuente fijada | Resultado de contraste |
| --- | --- | --- |
| I1 | §6.1 L259–272 y §6.4 L313–317 | **CONFORME:** exige SHA-256 del Mix, cada entrada y configuración; `report.json` registra hashes, configuración y diagnóstico. |
| I2 | §6.1 L233–239 | **CONFORME:** reutiliza íntegramente las cinco validaciones de I1 y añade cardinalidad y `target_scope` homogéneo. |
| I3 | §6.1 L356–365 | **CONFORME con precisión:** hereda las cinco validaciones y añade acreditación del vínculo al Mix por SHA o sesión común y metadatos. La alternativa de sesión en ese vínculo no elimina por sí sola los hashes heredados de I1. |
| I4 | §2.3 L145–148 y §6.1 L376–382 | **CONFORME en hashes:** hereda explícitamente I1 y acreditación de I3. Su propia enumeración menciona `source_mix_sha256`; la aplicación de sesión alternativa requiere aclaración documental, no una sustitución por inferencia. |
| I5 | §2.3 L184–190 y §6.1 L278–279 | **CONFORME con precisión:** refiere la infraestructura I1–I4, SHA-256, `target_scope` y acreditación temporal/polaridad. Su §6.1 remite a infraestructura común, sin enumerar de nuevo cada uno de los tres hashes de I1; el alcance se apoya en esa remisión, no en una lista literal de I5. §2.3 menciona `source_mix_sha256`. |
| I6 | §6.1 L345–350, §6.3 L380–386 y §2.2 L160–162 | **CONFORME en la distinción de hashes:** exige `source_mix_sha256`, `target_scope` homogéneo y reporte por etapa; no prescribe hash individual ni de configuración ni manifiestos adicionales. La remisión de las rutas simples a sus propias investigaciones deja una cuestión de alcance distinta sobre admisión: H-R3-02. |

**Conclusión sobre B.8:** la corrección R3 elimina la atribución universal de hashes individuales y de configuración a I6. B.7 y C.5.7/C.6.7 distinguen los requisitos principales. Persiste una ambigüedad sobre *rutas simples* y sobre la alternativa SHA/sesión, que no modifica la conclusión sobre B.8 y requiere explicitarse.

## D. Consistencia global y hallazgos adicionales

### H-R3-01 — Fase de `median_wave` atribuida a la relación L/R

**Severidad: alta.** **Ubicación:** R3 §C.2.4 L112. **Fuente:** I2 §2.2 L89–94, §3.3 L150–153 y §6.2 L245.

R3 dice que `median_wave` requiere polaridad/fase coherentes «entre L y R». I2 exige que **todas las entradas WAV** compartan alineación y polaridad/fase coherentes **respecto al Mix Original**; la fórmula de mediana se calcula por canal. La redacción R3 puede exigir una relación entre canales que la fuente no exige, y no expresa la referencia al Mix. **Recomendación:** describir la condición de las estimaciones respecto al Mix, manteniendo L/R separados y sin imponer coherencia entre canales.

### H-R3-02 — Alcance de los perfiles de admisión de I3–I6

**Severidad: media.** **Ubicación:** R3 §B.7–8 L78–80, §C.4.7 L145, §C.5.7 L160, §C.6.4 L172 y §C.6.7 L175. **Fuentes:** I3 §6.1 L358–365; I4 §2.3 L145–148; I5 §2.3 L184–190 y §6.1 L279; I6 §2.2 L160–162 y §6.1 L345–348; CR-01.2 D-02.

I3 acepta SHA **o** sesión común para el vínculo al Mix. I4 e I5 declaran herencia del protocolo y enumeran `source_mix_sha256`, lo que mantiene abierta la aplicación de la alternativa de sesión. A su vez, I6 §6.1 no usa certificación externa ni esos metadatos como bloqueo, pero §2.2 remite las rutas simples a su propia investigación **y** a §6.1. R3 reproduce ambas ideas sin delimitar expresamente cómo se relacionan. **Impacto:** un lector podría extender la excepción I6 a una ruta simple con exigencias I3–I5, o transferirle aquellas exigencias automáticamente. **Recomendación:** citar ambos textos, registrar la tensión por ruta como abierta y remitir a CR-01.2 D-02. No resolver la precedencia ni crear una política nueva.

### H-R3-03 — Hipótesis de identificabilidad de 3CH

**Severidad: media.** **Ubicación:** R3 §C.4.5 L143. **Fuente:** I4 §3.3, método 4 L287–300; §2.1 L128–129.

R3 dice que 3CH requiere K≥3 «solo bajo errores no correlacionados». I4 §3.3 formula para K=3 la condición de **correlación neta nula** `σ_jm − σ_kj − σ_km = 0`, de la que la ausencia de todas las correlaciones es un caso típico, y también exige estacionariedad y muestreo suficiente. Describe 3CH como diagnóstico cuando no se identifican varianzas reales. **Impacto:** la síntesis presenta una condición suficiente más estricta como única y puede confundir uso diagnóstico con identificación. **Recomendación:** conservar ambas formulaciones de I4 y sus hipótesis; no atribuir a NNLS recuperación de varianzas reales bajo correlación desconocida.

### H-R3-04 — K=0 solicitado para I6: evidencia insuficiente

**Severidad: informativa.** **Ubicación:** encargo A08; R3 §C.5.5 L158 y §C.6.5 L173. **Fuentes:** I5 §6.3 L296–297; I6 §2.1 L129–145 y §6.1 L345–350.

**NO_VERIFICADO:** no se localizó una regla expresa K=0 en I6. La referencia K=0 corregida por A08 pertenecía a **I5**, cuya §6.3 dispone suspensión. La tabla de I6 comienza en K=1; no se debe atribuir a I6 la regla de I5. **Recomendación:** conservar la ausencia de definición como pendiente; no trasladar el requisito ni modificar la fuente por inferencia.

### H-R3-05 — Paridad y empate en voto ponderado de I5

**Severidad: media.** **Ubicación:** R3 §C.5.5 L158, §D.7 L240–250. **Fuentes:** I5 §1.2.4 L116–121 y §2.1 L170–172; CR-01.2 D-05 L94.

R3 reproduce la mención de I5 §2.1 sobre mayoría estricta sin empates con K impar sin la reserva de CR-01.2 D-05. Para el voto ponderado de §1.2, K=3 con pesos (1/2, 1/4, 1/4) y votos (1,0,0) alcanza exactamente 1/2; el operador `≥` acepta esa igualdad. La paridad por sí sola no elimina el empate ponderado. **Impacto:** se puede presentar una regla de desempate como innecesaria. **Recomendación:** conservar ambas citas y la discrepancia de dominio de pesos/igualdad abierta; no sustituir la fórmula ni aprobar una regla nueva.

### Cobertura global y reservas

La matriz conserva derivaciones SDV/SDI desde el Mix, independencia de ramas, ausencia de downmix y carácter diagnóstico del residual. Mantiene I6/H1–H3 como candidatos con ablación y no ganadores, y diferencia documentación, piloto sintético y evaluación perceptual. Las reservas de CR-01.2 D-01–D-12 permanecen referenciadas; el registro de R3 distingue su propia numeración D-01–D-06. D-01 conserva el conflicto del índice e I2; D-02 mantiene pendientes las adendas I5; D-03 distingue los operadores; D-04 conserva el FAIL D06; D-05 preserva restricciones por método y prior abierto; D-06 mantiene el carácter exploratorio de I6. Las referencias de R3 son suficientemente identificables para el cotejo realizado, con las precisiones anteriores.

No se verificó un acta de aprobación independiente de las declaraciones documentales de V2 sobre fichas C1–C3. R3 cita esas declaraciones y conserva C4 pendiente; ello no demuestra aprobación de modelos específicos, validación funcional ni aprobación de la matriz R3.

## E. Integridad Git

| Comprobación | Resultado |
| --- | --- |
| Identidad y padre | GitHub identifica `6a4143a3f429de4d7822877dce8ee9d0d59c2f44` con único padre `e95a02cdc41efbc312f402709e634e00b5a4ac23`; R2 tiene por padre R1 `dd8c715cfbde6fba19985eab5fa52b09bf753c65`. |
| [Diff R2→R3](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/compare/e95a02cdc41efbc312f402709e634e00b5a4ac23...6a4143a3f429de4d7822877dce8ee9d0d59c2f44) | Solo modifica la matriz: cabecera de revisión, B.8 y dos pasajes de alcance/estado en §F. El cambio de contenido técnico es B.8; las otras líneas actualizan identidad y contexto. No se observan otros archivos ni cambios ajenos al alcance declarado. |
| R1 y R2 | Se preservan como instantáneas históricas en sus commits, aunque las tres revisiones compartan la misma ruta y el árbol de R3 muestre la versión R3. Blobs respectivos: `59820f989074fd4b429a1c1e643e98395352db31` y `023444b67e850e59ecf3647c7d0c0eba9b531260`. |
| Auditoría R1 | Su blob `922aad73b37ff2d30e6a34ac157d3658c22600ee` permanece disponible en `1f849c5dd43aa47ecb43f76047a5ce57a0aaeda3`. Ese archivo está en la rama de CodeRabbit y no figura en el árbol de R3 de Arena; no se infiere pérdida ni se añade allí. |
| Fuentes | Las seis investigaciones y el índice se consultaron en el SHA fijo y sus blobs coinciden con los prefijos registrados en R3 §A.3. No se modificaron la matriz auditada, fuentes ni ramas de referencia. |

## F. Dictamen final

**NO APTO PARA APROBACIÓN DOCUMENTAL.** La corrección puntual B.8 cumple su objetivo y siete observaciones R1 quedan resueltas. A02–A04 requieren precisiones por H-R3-01–03, y H-R3-05 debe conservar la discrepancia del voto ponderado. H-R3-04 identifica evidencia insuficiente sobre K=0 en I6. Se recomienda corregir esas atribuciones y solicitar nueva revisión documental; la decisión corresponde a Cris y Will.

## G. Límites de la auditoría

Auditoría exclusivamente documental de revisiones fijadas. Sus conclusiones no constituyen aprobación de la matriz, implementación ni validación funcional o perceptual. No se modificaron R3, las investigaciones, CR-01.2, adendas, fichas ni código; no se ejecutaron pruebas, motores, MVSEP ni audio. **C7: NOT_EXECUTED.**
