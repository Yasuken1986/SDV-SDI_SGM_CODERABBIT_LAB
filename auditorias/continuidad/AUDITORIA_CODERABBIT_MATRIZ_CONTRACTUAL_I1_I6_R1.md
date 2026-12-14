<!-- coderabbit-ai-generated:v1 -->

# Auditoría independiente de la matriz contractual I1–I6 — R1

## A. Identificación

| Elemento | Evidencia |
| --- | --- |
| Repositorio y rama de referencia | `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`, `arena/60e5f1f0-sdv-sdi-sgm-coderabbit-lab` |
| Objeto auditado | [MATRIZ_CONTRACTUAL_SEIS_INVESTIGACIONES_I1_I6_V0_1.md](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/dd8c715cfbde6fba19985eab5fa52b09bf753c65/auditorias/continuidad/MATRIZ_CONTRACTUAL_SEIS_INVESTIGACIONES_I1_I6_V0_1.md), en `auditorias/continuidad/`, versión V0.1, revisión R1 |
| Commit y padre inmediato | [`dd8c715cfbde6fba19985eab5fa52b09bf753c65`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/dd8c715cfbde6fba19985eab5fa52b09bf753c65) y `65857d39d487067b43cb86bb1363ec3f9327b111`, respectivamente |
| Identidad del archivo | Blob `59820f989074fd4b429a1c1e643e98395352db31`; SHA-256 `e963cb8d39095eb353e87c78af427afe886d333ff9439834ed78384548b91550` |
| Publicación de esta auditoría | Rama asignada `coderabbit/respond-spanish-greeting/a1252bd4`; la rama de referencia solo se consultó |

**Fuentes fijadas:** las líneas del informe remiten a las versiones de esta tabla, no a ramas móviles.

| Fuente | Repositorio, revisión y documentos consultados |
| --- | --- |
| I1–I6 y README | [G-mini_v2, `9025a4e951763216c53e8af00cd30da59b5886ac`](https://github.com/Yasuken1986/G-mini_v2/tree/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones): índice y los seis Markdown oficiales en `public/investigaciones/`. |
| CR-01.2 | [LAB, `3b11d63b35cde3fa33298c28a8673815e3eaa919`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3b11d63b35cde3fa33298c28a8673815e3eaa919/auditorias/continuidad/CR_01_MATRIZ_CONTRACTUAL_SEIS_CONSENSOS.md): matriz maestra y registro de discrepancias. |
| Antigravity V2 | [Antigravity-G-mini, `d2cf9bb720850d5f75c0c72647aa78d0da0dbc38`](https://github.com/Yasuken1986/Antigravity-G-mini/tree/d2cf9bb720850d5f75c0c72647aa78d0da0dbc38/informes): V2-01…04 y matriz de cambios. El [encargo conservado en ese mismo SHA](https://github.com/Yasuken1986/Antigravity-G-mini/blob/d2cf9bb720850d5f75c0c72647aa78d0da0dbc38/public/assets/aistudio/ENCARGO_ANTIGRAVITY_ARQUITECTURA_SEIS_CONSENSOS_d9b2765c.md#L285) permite distinguir estados de fichas de estados de arquitectura. |
| Adendas numéricas I5 | LAB, `17f9906686970f0b47df3161fa9a2edc7e6f8522`: propuesta, segunda y tercera revisión en `auditorias/continuidad/`. Son antecedentes pendientes de aprobación. |
| Ficha C3 | [LAB, `60b967e28b6e42237c09b274943320843c0d13e4`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/60b967e28b6e42237c09b274943320843c0d13e4/auditorias/continuidad/DISENO_OPERATIVO_CONSENSO_3_V0_2.md): C3 v0.2. |
| Evidencia histórica I3 | LAB, [resultados iniciales](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/d765452978bd56c08667f7c1bda1b5e7d25b6cd6/auditorias/validacion_inv3/resultados.json) (`d765452978bd56c08667f7c1bda1b5e7d25b6cd6`) y [resultados complementarios](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/e1aab67e68b0b54d3c3ada84632ef315d4be87bf/auditorias/adenda_validacion_inv3/resultados.json) e informe asociado (`e1aab67e68b0b54d3c3ada84632ef315d4be87bf`). |

## B. Dictamen ejecutivo

**NO APTO PARA APROBACIÓN DOCUMENTAL**

R1 conserva la separación entre investigación, diseño y validación, y corrige tres de las seis observaciones sin reservas. Las otras tres quedan parciales. Los defectos materiales son: describir como independiente una decisión estéreo acoplada de I2, omitir condiciones de admisión y mínimos verificables de I4, y resumir el contrato de admisión sin preservar la diferencia entre I5 e I6. Una ficha derivada podría excluir entradas admisibles, admitir entradas sin las guardas exigidas o implementar un estimador diferente. No se identificaron hallazgos críticos.

## C. Verificación de las seis correcciones

| ID | Corrección | Resultado | Evidencia | Observación |
| --- | --- | --- | --- | --- |
| C1 | Independencia L/R y simetría específica de I1 | PARCIAL | R1 §B.4 L70 y §C.1.6 L97; I1 §3.2 L155, §6.2 L279–287; I2 §6.3.B L276–286. | R1 ya evita extrapolar la simetría de I1, pero su lista omite los pesos tiempo–frecuencia y su ficha I2 califica el modo conjunto como selección independiente. Véase R1-A01. |
| C2 | K general, mínimos particulares y diseño | PARCIAL | R1 §B.3 L68, §C.1.5 L96, §C.2.5 L111, §C.4.5 L141 y D-05 L220; I1 §6.1 L264–265, I2 §6.2 L249, I4 §6.1 L380–382. | Se elimina el mínimo universal y se distingue modelo único de consenso en I1. Faltan la guarda de recorte de I2 y los mínimos calibrado/ciego de I4; véanse R1-A02 y A04. |
| C3 | Complementariedad hipotética y par acreditado | CONFIRMADA | R1 §C.3.5 L126; I3 §2.1 L123–126 y §6.1 L356–370; ficha C3 v0.2 L173, L431–433. | Distingue K=2 como mínimo hipotético de I3 de la salvaguarda del piloto para el par efectivo. Deja abierta la tensión DES con `M=K`. |
| C4 | D06 histórico y segundo JSON | CONFIRMADA | R1 §D-04 L210–215; ficha C3 v0.2 L612–622; dos JSON fijados en A; informe de la adenda L19. | El JSON inicial registra 48 PASS, 1 FAIL D06 y 1 NOT_EXECUTED; el complementario, 8 PASS y C7 NOT_EXECUTED. D06 registra diferencia de contenedor RIFF/PEAK con muestras y hash de muestras coincidentes. No se convierte en incumplimiento ni en PASS. «Segunda ejecución» debería decir «campaña complementaria»; el caso opcional no ejecutado debe quedar visible. |
| C5 | Errata «se gieren» | CONFIRMADA | R1 §C.6.4 L170 frente al mismo punto en el padre inmediato; I6 §2.2 L152–162. | El cambio a «se rigen» conserva el alcance: las rutas simples se rigen por su propia investigación. |
| C6 | Separar punto de divergencia y padre | PARCIAL | R1 cabecera L3 y §A.2 L16–25; API GitHub del commit y comparación `main...dd8c715cfbde6fba19985eab5fa52b09bf753c65`. | GitHub confirma `ec10758c6e31a559250b4280205c94877f0f9f0b` como merge-base respecto de `main` consultado y `65857d39d487067b43cb86bb1363ec3f9327b111` como único padre directo. R1 solo cita `65857d3` como antecedente de auditoría: no identifica ambos roles ni menciona `ec10758`. |

## D. Hallazgos de la auditoría completa

| ID | Severidad | Ubicación en R1 | Contraste fijado | Descripción e impacto | Recomendación |
| --- | --- | --- | --- | --- | --- |
| R1-A01 | Alta | §B.4 L70, §C.1.6 L97, §C.2.6 L112, §C.3.6 L127 | I1 §6.2 L279–287; I2 §6.2 L255 y §6.3.B L276–286; I3 §3.4 L271–277. | Error material en I2: `joint_lr_distance` combina residuos normalizados en una distancia y genera un peso compartido. Las actualizaciones de señal se hacen por canal. Decir «selección marginal independiente» cambia la decisión estadística. I1 impone igualdad incluso para el esquema tiempo–frecuencia; I3 denomina su modo compartido expresamente experimental. | Separar operaciones sobre señal de dependencia de la decisión. Citar la simetría completa de I1 y delimitar los dos modos de I2 y el alcance experimental de I3. |
| R1-A02 | Alta | §C.4.5 L141 y D-05 L218–224 | I4 §2.1 L120–131, §3.3 método 3A L265 y §6.1 L376–382; CR-01.2 §6 D-12. | La heterogeneidad por método es correcta, pero se omiten `K≥2` acreditado en calibrado y `K≥3` en ciego, con `K≥4` recomendado. 3A tiene mínimo propio. El documento no expresa la suspensión o degradación ciega con K insuficiente ni la dependencia de un prior cuya remisión no está resuelta. Podría admitirse K=2 ciego como ejecución estadística normal. | Enumerar los mínimos por submodo y 3A/3CH; mantener K≥4 como recomendación general del ciego, distinta de la condición para NNLS. Registrar suspensión o degradación prevista sin inventar un prior ni presentar la degradación como consenso ciego válido. |
| R1-A03 | Alta | §B.7–8 L76–78, §C.4.7 L143, §C.5.7 L158 y §C.6.7 L173 | I3 §6.1 L356–370; I4 §2.3 L145–151 y §6.1 L376–382; I5 §6.1 L278–280; I6 §6.1 L345–350. | R1 solo atribuye acreditación adicional a I3–I4 y se limita a validaciones físicas en I5–I6. I5 exige entradas acreditadas temporalmente y en polaridad. I6 exige `source_mix_sha256` y homogeneidad de `target_scope`, pero no certificación externa ni bloqueo por NCC, offsets, trims, lag o polaridad. No se puede deducir equivalencia de los contratos de admisión. | Separar integridad, vínculo de procedencia y acreditación temporal/polaridad por investigación. Incorporar la exclusión explícita de bloqueos en I6 y no extrapolar políticas del piloto I3. Corregir la cita I4 L147 a §2.3. |
| R1-A04 | Media | §C.2.4–5 y §C.2.9 L110–115 | I2 §2.1 L76–83, §2.2 L85–95, §6.2 L245–249 y §8.2 L350–355; CR-01.2 §6 D-03. | La descripción de Vía B omite `magnitude_ratio`. Además, K≥4 como resumen del recorte oculta la guarda general `K-p_low-p_high≥2`: para recorte bilateral p=1 exige cuatro; con K=3 y (1,0) la guarda aritmética se cumple, lo que no autoriza ese caso por sí mismo frente al criterio de §8.2 para medias no degeneradas. | Restituir los dos modos de máscara; distinguir la guarda del caso bilateral y de la decisión documentada sobre configuraciones no degeneradas. Conservar la discrepancia entre formulaciones conceptual y operativa de Tukey complejo. |
| R1-A05 | Media | §C.4.7 y §C.4.9 L143–145; D-05 L220–222 | I1 §6.2 L279–287; I4 §3.3 métodos 1–3, §3.4 L307–314, §6.1 L382 y §6.2 L395–398; CR-01.2 §6 D-09 y D-12. | Se menciona la remisión del prior sin explicar que I1 define `weighting_scheme`/`weights` y no un campo general equivalente a `prior_weights`. La ficha resume todas las salvaguardas como «piso convexo obligatorio» y pasa por alto que I4 permite `w_min=0` en su parametrización, y distingue techo de varianza en 3A y mezcla con piso en 3B. | Hacer visibles las dos discrepancias; distinguir las guardas propias de cada método y no presumir equivalencias, valores aprobados o fallback disponible. |
| R1-A06 | Media | §C.5.2 L153 frente a §A.2 L25 y §C.6.4 L170 | I5 §1.2 L70–167; Antigravity V2-03 L83; I6 §2.2 L152–162. | «Marco normativo […] gobierna el dominio de C1–C4 y C6» eleva una síntesis de arquitectura complementaria a regla general. El encabezado de I5 citado no establece esa jerarquía; I6 delimita su propia tabla normativa para H1–H3. Riesgo de reemplazar restricciones específicas de cada investigación. | Presentar I5 como referencia transversal de representaciones y exigir fuente y alcance exactos para cada restricción de compatibilidad. |
| R1-A07 | Baja | §D-01 L188–192 y §E.2 L274 | README L15; I2 §8, §8.1 L340–348 y cierre L364; CR-01.2 §6 D-01. | Se conserva la discrepancia, pero falta el estado interno explícito de §8.1. «Referencias antiguas» presupone precedencia y no está demostrado por las dos fuentes fijadas. | Citar los tres pasajes y describirlos como estados coexistentes. La ficha C2 aprobada no arbitra el estado de I2. |
| R1-A08 | Baja | §D-03 L203–204; §C.5.5 L156 | I5 §1.2.6 L143–150, §5.3.2 L270 y §6.3 L296–297; I6 §2.2 L152–162. | Se identifica bien que el veto y la saturación son fenómenos distintos. El veto por un ratio que tiende a cero presupone peso positivo y ausencia de un piso efectivo; con clamp fijo dentro de su dominio, el logit permanece acotado. La suspensión K=0 se cita bajo §2.1, pero se establece en §6.3. | Precisar los límites matemáticos y corregir la referencia de suspensión; mantener separadas la advertencia y la prohibición de la tabla híbrida. |
| R1-A09 | Baja | Cabecera L3, §A.2 L16–25 y §F L309 | Commit R1, padre y comparación GitHub identificados en A y C6. | El lector no obtiene de la matriz el punto de divergencia y el padre como datos distintos. La nota de §F conserva una secuencia previa a la revisión de Cris descrita en cabecera. No afecta fórmulas, sí reproducibilidad y estado. | Incluir ambos SHAs con su rol y fecha de consulta para el merge-base; actualizar el estado narrativo de revisión. |
| R1-A10 | Editorial | §D-04 L210–215 y §E.2 L281 | Ambos JSON fijados y ficha C3 v0.2 L612–622. | «Segunda ejecución» es impreciso para un registro de campaña que no duplica el total al repetirla. El resumen omite el caso opcional NOT_EXECUTED. | Designar «campaña complementaria» e incluir el caso opcional aparte del FAIL y de los 56 PASS. |

**Cobertura por investigación:** I1 conserva las vías base, K variable y la resta por rama; la simetría se precisa en A01. I2 conserva el alcance de la robustez y sus límites perceptuales; A01 y A04 corrigen el modo conjunto y las opciones de recorte y máscaras. I3 mantiene el carácter hipotético de K=2, distingue el piloto y deja DES abierto; A01 y A10 delimitan el modo estéreo y la evidencia. I4 distingue calibración y modo ciego, pero A02, A03 y A05 reclaman sus guardas explícitas. I5 separa operadores, diagnósticos y adendas; A03, A06 y A08 precisan acreditación, autoridad y límites. I6 mantiene las restricciones específicas de la tabla H1–H3 y el estado exploratorio; A03 precisa sus entradas. Las fórmulas SDV/SDI, ausencia de downmix y ausencia de exigencia de reconstrucción del Mix por suma quedan respaldadas por README L25–28 y las secciones §0 pertinentes.

**Diseños y estados:** §E.2 distingue las fichas de las investigaciones. El encargo conservado en Antigravity V2, L285–337, respalda los estados que el informe V2 recoge para C1–C3 y mantiene C4 pendiente. El estado operativo atribuido a C2 o C3 no cierra discrepancias de su investigación ni confirma todos sus modelos. Las pruebas históricas no acreditan producción, calidad perceptual ni autorización para ejecutar C7.

## E. Discrepancias preservadas

| ID de R1 | Resultado |
| --- | --- |
| D-01 | Preservada: índice aprobado frente a indicaciones internas pendientes en I2. Incorporar §8.1 L342–348 sin decidir precedencia. |
| D-02 | Preservada: I5 está cerrado documentalmente; las tres adendas de `17f9906` conservan estados de propuesta o pendientes de aprobación. No modifican el alcance oficial. |
| D-03 | Preservada: I5 distingue el riesgo multiplicativo del log-ratio del efecto del clamp en logit. V2-03 L118 los agrupa; V2-04 L136 e I5 §1.2.6 sostienen la distinción. I5 admite exploración acotada; la exclusión de I6 es de su matriz híbrida. Véase A08. |
| D-04 | Preservada: 48 + 8 PASS del piloto, FAIL adicional D06 y evidencia complementaria sin duplicar resultados; no hay inferencia de integración ni escucha. El caso opcional NOT_EXECUTED debe figurar en el resumen. |
| D-05 | Preservada como principio, incompleta como especificación: faltan mínimos de I4 y condiciones de degradación de §6.1. Sin resolución de CR-01.2 D-09/D-12. |
| D-06 | Preservada: H1–H3 bajo evaluación y ablación; `none_single_family` por defecto. No equivale al D06 del piloto I3 ni al D-06 de CR-01.2. |

**Discrepancias adicionales que deben quedar visibles en R1:** A01 registra una contradicción entre la descripción de R1 y la fórmula de pesos conjuntos de I2. A03 registra una diferencia contractual entre investigaciones que la síntesis oculta. A06 identifica una atribución normativa que no se sigue de la referencia arquitectónica V2. Las tensiones de I4 sobre prior y piso ya estaban registradas en CR-01.2: A05 pide hacerlas visibles, sin crearles resolución o numeración nueva.

## F. Integridad y trazabilidad

- SHA auditado, padre y merge-base verificados en GitHub. Se comparó el archivo de los dos commits exactos; la rama de referencia se usó solo para corroborar identidad.
- Se consultaron las seis investigaciones y el índice, CR-01.2, las cinco piezas de V2, las tres adendas, la ficha C3 y los dos JSON de resultados en los commits de A. Se contrastaron las referencias internas y sus afirmaciones; las citas insuficientes y las diferencias se enumeran en D.
- `NO_VERIFICADO`: la existencia de un acta de aprobación con identidad separada de los documentos de encargo e informes V2. Los estados de las fichas se contrastaron con esas fuentes documentales; no se atribuye a esa evidencia alcance adicional ni se depende de un acta para el dictamen.
- R1, las fuentes fijadas y sus ramas no se modificaron. Este informe es el único cambio de la auditoría. No se ejecutaron código del proyecto, pruebas, motores, MVSEP, C7, evaluaciones auditivas ni procesamiento de audio.

## G. Conclusión

R1 requiere corregir A01–A03 y completar A04–A06 antes de elevar la matriz a Will. A07–A10 son precisiones de trazabilidad y lectura. La corrección debe conservar los registros de discrepancias y los límites de las evidencias históricas. La auditoría no autoriza cambios a las fuentes, implementación ni ejecución.

**NO APTO PARA APROBACIÓN DOCUMENTAL**
