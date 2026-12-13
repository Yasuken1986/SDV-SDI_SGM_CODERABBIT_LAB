# Auditoría independiente CR-01.1 — Matriz contractual de los seis consensos

**Auditor:** sesión Arena.ai · **Fecha:** 2026-12-13 (UTC)
**Alcance:** verificación documental estática. Sin ejecución de código, audio ni pruebas sintéticas.
**Dictamen:** **APTO CON OBSERVACIONES** (3 hallazgos MAYORES, 8 MENORES, 4 INFORMATIVOS; 0 CRÍTICOS)

---

## 1. SHA auditados

| Objeto | Repositorio | SHA | Blob verificado |
|---|---|---|---|
| Documento bajo auditoría (CR-01.1) | `SDV-SDI_SGM_CODERABBIT_LAB` @ `17f9906686970f0b47df3161fa9a2edc7e6f8522` | — | `ea4f8fd9008b17397caa77ac05899325252a7728` (56 300 B) |
| Índice de investigaciones | `G-mini_v2` @ `9025a4e951763216c53e8af00cd30da59b5886ac` | — | `881a9b330efdb18e53881441e65e1ea6f4be3e09` |
| I1 Promedios y ponderaciones | idem | — | `c51543c7faa269f2784952dd474139fba21345dd` |
| I2 Consensos robustos | idem | — | `7776f8fd3e37e90cdc2e89f83940d640e88f1ac9` |
| I3 Adaptativos y selección | idem | — | `c760a36ec36f3146f2494a3aa225e01bc060fda9` |
| I4 Estadísticos y probabilísticos | idem | — | `710dbc8fce2c3c3fc534beb0488c5e89aad633bc` |
| I5 Fusiones específicas para audio | idem | — | `e8b980876da75219483dbdcd64af3915a42046a5` |
| I6 Consensos híbridos | idem | — | `c4873d36a0956ea7e409fe00158325750a4d0663` |
| Adenda numérica I5 — propuesta | LAB @17f9906 | — | `53e7f0a29da64bda14f250924f5a03b5c99bfe4c` |
| Adenda numérica I5 — 2.ª revisión | LAB @17f9906 | — | `19db80017153ed51a63f49837a799103c975e4a7` |
| Adenda numérica I5 — 3.ª revisión | LAB @17f9906 | — | `8648beade554aaf2b69b46114c63eb0268ada22a` |

Los blobs se recalcularon localmente (`git hash-object`) y se contrastaron contra la API. Coinciden exactamente: los documentos auditados son los declarados, sin sustitución silenciosa por revisiones posteriores.

**Nota de ubicación:** CR-01.1 no está en `main`; vive en la rama `coderabbit/respond-spanish-greeting/a1252bd4`, sin PR asociado (ver auditoría de acceso previa).

---

## 2. Metodología y documentos efectivamente consultados

**Método**
1. Descarga por SHA exacto (no por rama) de los 11 documentos. Verificación de blob SHA contra la API.
2. Extracción y resolución de las **184 referencias de línea** `[IDX|I1…I6 Lx–Ly]` de CR-01.1 contra los ficheros fijados.
3. Lectura directa de las cláusulas citadas, sin aceptar la paráfrasis de la matriz como evidencia.
4. Búsqueda dirigida de los 11 puntos D-01…D-11 y de las 8 comprobaciones adicionales del encargo.
5. Búsqueda de omisiones: enumeración completa de las familias/métodos de cada investigación y contraste 1:1 contra las filas de la matriz.

**Resultado de la verificación de citas**

| Métrica | Valor |
|---|---|
| Citas de línea encontradas | 184 (IDX 8 · I1 24 · I2 29 · I3 35 · I4 27 · I5 32 · I6 29) |
| Fuera de rango del documento | **0** |
| Rango vacío / sin contenido | **0** |

No se detectó ninguna cita fabricada, fuera de rango ni apuntando a líneas en blanco. Se verificó semánticamente una muestra de las citas estructurales críticas (§6.1/§6.2 de cada investigación, §3.2/§2.2 de I6, tabla de §1.3 de I1, tabla de §1.3 de I2, §1.4 de I4): todas apuntan al bloque que la matriz afirma.

**Documentos consultados además de los exigidos:** las tres revisiones de la adenda numérica de I5 en el LAB (para el punto §5 del encargo sobre estado independiente de aprobación).

---

## 3. Resultado de los once puntos D-01 a D-11

Criterio: **E** = la matriz reproduce lo explícito de la fuente; **D** = deduce sin contradecir; **P** = deja abierto lo que la fuente no resuelve. Se marca ✗ cuando la matriz afirma algo no sostenido por la fuente o resuelve unilateralmente.

| ID | Fuente (apartado) | Afirma la fuente | Refleja CR-01.1 | Diferencia | Clase | Sevé-ridad |
|---|---|---|---|---|---|---|
| **D-01** | IDX L15; I2 L7, L340–348; I3 L8 | Índice e I3/I4/I6 marcan I2 aprobada; I2 se declara «en investigación» y con I3 «no iniciada» | Recoge ambas y no cambia estados | **Alcance incompleto.** No registra que I3 (L8), I4 (L7–9) e I6 (L8–13) ya presuponen I2 cerrada mientras I2 afirma que I3 «no iniciada; bloqueada». No es solo desfase editorial: es contradicción lógica dentro de la misma revisión y afecta al cumplimiento de la secuencia Opción C | E + omisión | **MAYOR** |
| **D-02** | I3 L356–369; I4 L378; I5 L190; I6 L345–350 | I3–I5 exigen acreditación por procedencia; I6 la excluye expresamente como condición de bloqueo | Registra ambos regímenes y prohíbe trasladar una política a la otra | Ninguna | E | — |
| **D-03** | I2 L60–83, L85–94, L241–256 | §2.2 admite Tukey IRLS complejo; §6.2 sólo enumera `geometric_median`/`huber_complex` | Reproduce la asimetría sin añadir la opción | Ninguna | E | — |
| **D-04** | IDX L23–30; I1 L280–287; I2 L253–256; I3 L271–279; I4 L307–314; I5 L291–299; I6 L376–389 | Independencia de señal en todas; I1 iguala pesos L/R; I2 permite peso IRLS compartido; I3 `shared_read_only_regime` experimental; I4–I6 autonomía estricta | Distingue «sin downmix» de «pesos independientes» y separa configuración fija de decisión calculada | Ninguna | E + D | — |
| **D-05** | I5 L116–124, L170–172, L175–182 | Voto inclusivo `I[Σw·M ≥ τ]`; AND si τ=1; OR si τ ≤ minₖ wₖ; §2.2 cita unanimidad entre wₖ>0 | Distingue unanimidad-positiva, equivalencia AND sólo si todo wₖ>0, y OR inalcanzable si min wₖ=0. Ejemplo (1,0)/(1,0) correcto. K impar no descarta empate con pesos desiguales | Ninguna en lo verificado. **No resuelve** la ambigüedad de τ y dominio de pesos: correcto según el encargo | E + D + P | — |
| **D-06** | I5 L135–143, L284–289 | `den_eps` en unidades de amplitud (§6.2) pero el ratio complejo lo suma a \|X\|² (potencia) | Registra la incoherencia, no sustituye fórmulas | Ninguna | E | — |
| **D-07** | I5 L106–114, L291–310 | Cascada de fase sólo para `magnitude_with_cpx_phase`; fallback de baja energía declarado para «modos de máscara/ratio respecto a X» | Afirma que no localiza regla equivalente para magnitud con fase del Mix | Formulación correctamente cauta («no se encuentra»). Ver A-06 | E + P | — |
| **D-08** | I1 L276–281; I2 L241–247; I3 L398–404; I5 L284–286; I6 L345–350 | I5 exige NOLA en WOLA y reserva COLA para síntesis lineal directa; I6 exige NOLA + roundtrip + retardo diferencial | Separa roundtrip de consistencia de STFT modificada y no impone COLA universalmente | Ninguna | E | — |
| **D-09** | I4 L307–312, L376–396 | §6.1 lista `cov_anti_redundancy` en ciego; §6.2 define `cov_gls_simplex`. Piso `w_min>0` (§3.4) vs. dominio `w_min ∈ [0,1/K]` (§6.2) | Reproduce ambas inconsistencias | Cita dos de las tres formulaciones; omite L322 (`w_k ≥ w_min ≥ 0`). Ver A-07 | E + omisión menor | — |
| **D-10** | I1 L313–319; I3 L356–369, L406–409; I4 L376–382; I5 L296–310 | I4 ciego exige K≥3; con K<3 permite **suspender** o **degradar determinísticamente a `prior_weights` de Inv. 1**. I3 suspende si <2 acreditadas. I5 suspende si K=0 o incompatibilidad | Recoge ambas alternativas de I4 y advierte que los criterios son propios de cada investigación | Ninguna en la formulación. **Pero el referente `prior_weights` no existe en I1** (ver A-01) | E + P | — |
| **D-11** | I3 L121–128, L236–240, L383–386 | §2.1: M<K; §6.2: `des_top_m` con 1 ≤ M_top ≤ K | Expone ambas condiciones sin elegir y abre la decisión | Ninguna | E + D + P | — |

**Conclusión del bloque:** los 11 puntos están correctamente identificados y ninguno resuelve unilateralmente una ambigüedad de la fuente. Los defectos no están en la lectura de las D-xx, sino en el **alcance** de D-01 y en supuestos referenciales que la matriz hereda sin marcar (A-01).

---

## 4. Hallazgos adicionales

### A-01 · `prior_weights de Inv. 1` — referente inexistente · **MAYOR**
- **Origen:** I4 L382. También I3 L401 («fallback a los pesos base πₖ(b), equivalente a promedio ponderado estático de Inv. 1»).
- **Afirma la fuente:** en modo ciego con K<3, «se suspende o degrada determinísticamente a `prior_weights` de Inv. 1».
- **Qué hace CR-01.1:** §3 fila I4 y D-10 reproducen «degradación determinista al prior de I1» sin observación.
- **Diferencia comprobable:** **I1 no define ninguna clave `prior_weights`.** Su §6.2 usa `weights` con esquemas `arithmetic | static | frequency_bands | time_smooth | time_frequency` e invariante wₖ ≥ 0, Σwₖ = 1 (I1 L281–287). `prior_weights` aparece como clave formal sólo en **I2** L254 (πₖ > 0) y **I3** L383 (πₖ(b) > 0, uniforme 1/K por defecto). La equivalencia con I1 sólo es exacta cuando πₖ = 1/K (media aritmética) o cuando se declara un vector estático.
- **Consecuencia contractual:** un implementador no puede materializar la ruta de degradación de I4 desde el contrato de I1. La alternativa «suspender» sí es ejecutable; la de degradación queda indefinida en su referente.
- **Corrección propuesta:** añadir una discrepancia D-12 que registre (i) que `prior_weights` no es clave de I1, (ii) que la equivalencia I1 sólo se sostiene con `weights: "arithmetic"` (πₖ=1/K) o `"static"` declarado, y (iii) qué clave se adopta. No es decisión de esta auditoría.

### A-02 · La adenda numérica de I5 no aparece en la matriz · **MAYOR**
- **Origen:** `PROPUESTA_ESPECIFICACION_NUMERICA_INVESTIGACION_5.md`, `SEGUNDA_REVISION_…`, `TERCERA_REVISION_…` (LAB @17f9906).
- **Afirma la fuente (LAB):** las tres revisiones se declaran **«propuesta documental pendiente de aprobación»**; la 3.ª dice «las políticas propuestas **aún requieren aprobación humana**». Sustituyen reglas numéricas de I5: ratio de magnitud estabilizado único (H5-C01), presupuesto de suma compleja exacta (H5-N01), rango de ratio (H5-N02) y **voto ponderado exacto (H5-C03)**.
- **Qué hace CR-01.1:** **no las menciona en ningún punto**. Búsqueda de «adenda», «numérica», «PROPUESTA», «SEGUNDA», «TERCERA»: 0 coincidencias.
- **Consecuencia contractual:** (i) D-05 y D-06 quedan como preguntas abiertas cuando existe ya una regla numérica propuesta que las aborda —pero **no aprobada**—; (ii) nada en la matriz advierte que I5 tiene un anexo normativo en estado distinto al de I5 (que sí está `aprobado documentalmente`). Un lector de CR-01.1 concluiría que el contrato numérico de I5 es el de la revisión `9025a4e`, sin saber que hay propuestas que lo reemplazarían y que aún no tienen aprobación humana.
- **Corrección propuesta:** fila propia «Anexos numéricos» con estado `pendiente de aprobación`, indicando qué reglas de I5 sustituirían y que **no** son fuente primaria de esta matriz.

### A-03 · I3 Variante 5 (predictores entrenados / `argmax` bin a bin) no figura · **MENOR**
- **Origen:** I3 L114–115. La fuente la enumera como familia 5 y la califica «**Baja / Desaconsejada** en SDV-SDI sin reentrenamiento musical ni regularización».
- **Qué hace CR-01.1:** §3 fila I3 enumera las variantes 1, 2, 3 y 4. La variante 5 desaparece sin registro de exclusión.
- **Consecuencia:** no se crea contrato falso (la fuente la desaconseja), pero la matriz se presenta como «Matriz de métodos» y omite una familia enumerada. Debería constar como **ruta excluida**, no como ausencia.
- **Corrección:** agregar «Variante 5: excluida (I3 L115)» en la fila I3 o en §6.

### A-04 · Subvariante α-Wiener de I5 §6a omitida · **MENOR**
- **Origen:** I5 L140. La familia 6a tiene tres subvariantes: ratio de magnitud no acotado, ratio complejo (cIRM), y **ratio relativo entre stems (α-Wiener interno)**.
- **Qué hace CR-01.1:** `unbounded_ratio_clipped` cubre la familia, pero la tercera subvariante y su restricción explícita —«si se acoplara un denominador común entre `branch_sdv` y `branch_sdi`, introduciría complementariedad forzada; **por ello no debe acoplar ambas ramas**»— no se atribuye.
- **Atenuante:** la prohibición está recogida en sustancia en §2 («no usar una rama para normalizar la otra») y vía AP-5 de I6. El defecto es de atribución, no de contrato.
- **Corrección:** nombrar la subvariante y anclar la prohibición a I5 L140.

### A-05 · I6 AP-2, AP-3 y AP-4 no se declaran como anti-patrones · **MENOR**
- **Origen:** I6 L119–123.
- **Qué hace CR-01.1:** §5 dice sólo «anti-patrones excluidos». AP-1 se recoge parcialmente en §3 («excluye `log_ratio_geom` tras DES») y AP-4/AP-5 de forma dispersa (§3 I4 «sin Wiener ni conmutación abrupta»; §2 «no usar una rama para normalizar la otra»). **AP-2** (reutilizar el acuerdo del propio conjunto como prior bayesiano «independiente») y **AP-3** (I2 con K=2, y la diferencia de comportamiento entre `median` y `Huber` con K=3 heterogéneo) no aparecen.
- **Consecuencia:** el diseñador no tiene prohibición trazable para el doble conteo de evidencia ni para el K=3 heterogéneo, que es precisamente el régimen donde `median` descarta y `Huber` atenúa.
- **Corrección:** lista explícita AP-1…AP-5 con la cláusula de origen.

### A-06 · D-07 podría ser más preciso sobre I5 §6.3 · **MENOR**
- **Origen:** I5 L292 vs. L301.
- **Diferencia:** `low_energy_fallback_mode` se declara para «modos de máscara/**ratio** respecto a Xₖ»; `magnitude_with_mix_phase` no es un cociente por X en §6.3 (paso 2, que sí enuncia el fallback «en todo cociente por Xₖ»). La conclusión de la matriz es por tanto defendible, pero conviene registrar el texto exacto en lugar de «no se encuentra», para que la revisión independiente juzgue sobre la cita y no sobre la búsqueda.
- **Corrección:** añadir las dos citas y explicitar por qué no se consideran aplicables a esa representación.

### A-07 · D-09 cita dos de las tres formulaciones de `w_min` · **MENOR**
- **Origen:** I4 L310 (`w_min > 0`), L395 (`w_min ∈ [0, 1/K]`), **L322** (`w_k ≥ w_min ≥ 0`).
- **Diferencia:** la matriz omite L322, que es la formulación más permisiva y la que fija el contexto de mitigación de riesgo. Con sólo dos textos la contradicción parece binaria; con tres aparece un gradiente.
- **Corrección:** añadir L322.

### A-08 · I1 no define `stft_params` para la rama de I3 · **MENOR**
- **Origen:** I3 §6.2 no declara `stft_params`; delega en las condiciones COLA/NOLA «de Inv. 1» (I3 L400) sin reenunciar `n_fft`/`hop_length`/ventanas.
- **Qué hace CR-01.1:** la fila I3 (§3) menciona los dominios pero no registra que el juego de parámetros STFT es una **delegación** a I1 y no un contrato propio.
- **Consecuencia:** al implementar la rama I3 hay que saber que los parámetros vienen de I1, no de I3.
- **Corrección:** nota de herencia en la fila I3.

### A-09 · «tres pesos finales positivos por bin» (I6/H3) es ambiguo · **MENOR**
- **Origen:** I6 L265 (Caso B exige \|𝒜_c(t,f)\| ≥ 3) y L269 (pesos IRLS estrictamente positivos, no redescendentes).
- **Diferencia:** CR-01.1 escribe «Huber en H3 requiere al menos tres pesos finales positivos por bin», lo que mezcla **tamaño de soporte efectivo** y **signo del peso IRLS**. Son condiciones distintas: el soporte se decide antes del IRLS; los pesos IRLS son positivos por construcción.
- **Corrección:** reformular como «\|𝒜_c(t,f)\| ≥ 3 (soporte efectivo) con pesos IRLS estrictamente positivos».

### A-10 · I2 con K=3 heterogéneo: comportamiento diferenciado no recogido · **MENOR**
- **Origen:** I6 L121 (AP-3) e I2 L81.
- **Diferencia:** la matriz fija «Tukey admitido técnicamente desde K=3, recomendado desde K≥4» pero no registra que, con K=3 y una entrada claramente inferior, `median` la descarta mientras `Huber` sólo la atenúa. Es una propiedad de selección de estimador, no una cifra de calibración.
- **Corrección:** nota en la fila I2.

### A-11 · La matriz no declara su propio régimen de verdad · **INFORMATIVA**
CR-01.1 usa E/D/P de forma consistente (verificado en las 11 filas D-xx y en §2–§5), pero no define el convenio al inicio del documento. Se deduce de §1. Recomendación: elevarlo a §0.

### A-12 · Trazabilidad de la propia matriz · **INFORMATIVA**
CR-01.1 no registra el SHA de su propio commit ni el estado de sus fuentes (que `main` del LAB no las contiene). Ya documentado en la auditoría de acceso; conviene que el documento lo declare.

### A-13 · I1 «máscara proyectada» como línea base · **INFORMATIVA**
CR §5 dice que I1 «fija líneas base comparativas en onda y **máscara proyectada**». I1 L385 dice «Media aritmética en Vía B (máscaras sobre STFT común)», sin calificar `projected_real` frente a `magnitude_ratio`. Imprecisión menor de paráfrasis.

### A-14 · Cobertura de cardinalidades por línea: verificada · **INFORMATIVA**
Se contrastó 1:1: I1 (K≥1 manifiesto / K≥2 consenso / K≥3 diverso) · I2 (K=2 inválido; mediana y Huber K≥3; Tukey K≥3 téc./K≥4 rec.; recorte K−p_low−p_high ≥ 2) · I3 (K≥2 acreditado, K=2 hipotético; M<K vs. 1≤M_top≤K) · I4 (K=1 sin consenso; calibrado K≥2; ciego K≥3, rec. K≥4; 3CH mínimo algebraico 3, NNLS K≥4) · I5 (K=0 suspende; K=1 passthrough; K≥2 lineal; mayoría estricta K≥3 impar) · I6 (K=1 ninguna; K=2 sólo H1; K=3 H1+H3; K≥4 H1/H2/H3; H2 K≥4). **Todas correctas y sin contaminación cruzada entre líneas.**

---

## 5. Tabla de severidad

| Severidad | Nº | IDs |
|---|---|---|
| **CRÍTICA** | 0 | — |
| **MAYOR** | 3 | D-01 (alcance), A-01 (`prior_weights` I1), A-02 (adenda numérica I5) |
| **MENOR** | 8 | A-03, A-04, A-05, A-06, A-07, A-08, A-09, A-10 |
| **INFORMATIVA** | 4 | A-11, A-12, A-13, A-14 |
| **Total** | **15** | |

**Clasificación por naturaleza**
| Naturaleza | IDs |
|---|---|
| Error comprobable | A-01 (referente inexistente), A-09 (conflación de dos condiciones) |
| Omisión | A-02, A-03, A-04, A-05, A-07, A-08, D-01 (alcance) |
| Ambigüedad heredada de la fuente, correctamente no resuelta | D-05, D-06, D-07, D-09, D-10, D-11 |
| Deducción razonable | D-04, D-11 (parte D), A-14 |
| Mejora opcional | A-06, A-10, A-11, A-12, A-13 |

---

## 6. Omisiones y contradicciones no resueltas

**Contradicciones de la fuente que la matriz deja abiertas (correcto)**
1. I2: índice/cabeceras la dan por aprobada; su propio texto y §8.1 la dan por pendiente y con I3 no iniciada (D-01 ampliado).
2. I4: `cov_anti_redundancy` (§6.1) vs. `cov_gls_simplex` (§6.2) — nombre de modo inconsistente.
3. I4: `w_min > 0` (§3.4/L310) vs. `w_min ∈ [0,1/K]` (§6.2/L395) vs. `w_k ≥ w_min ≥ 0` (§4.1/L322).
4. I5: unidades de `den_eps` (amplitud) vs. su uso en denominador de potencia (D-06).
5. I3: M < K (§2.1) vs. 1 ≤ M_top ≤ K (§6.2) (D-11).
6. I2: Tukey complejo en §2.2 vs. ausencia en el enumerado de §6.2 (D-03).
7. I4: 3CH en K≥3 como mínimo algebraico (L129) vs. NNLS con K≥4 (L113) y vs. su inclusión en Submodo Ciego con K≥3 (L382).

**Contradicciones y vacíos que la matriz NO registra (deben incorporarse)**
8. `prior_weights` atribuido a I1 sin existir en I1 (A-01).
9. Estado de la adenda numérica de I5 ausente por completo (A-02).
10. I6 AP-2 y AP-3 sin prohibición explícita (A-05).
11. `stft_params` de I3 como delegación a I1, no como contrato propio (A-08).

**Lo que esta auditoría NO encontró**
- Ninguna cita fabricada, fuera de rango ni vacía (184/184).
- Ningún requisito impuesto a una investigación desde otra: verificado en las 6 filas de §3, 5 filas de §4 y 6 filas de §5. Las condiciones de suspensión, cardinalidad y dominio se mantienen separadas por línea.
- Ninguna declaración de validación experimental. La matriz respeta el estado `no ejecutado` / `no evaluado` / `no implementado`.
- Ninguna regla de downmix: la independencia L/R se conserva como invariable en las seis líneas.

---

## 7. Dictamen final

# APTO CON OBSERVACIONES

---

## 8. Justificación del dictamen

**Por qué no es NO APTO**
- El documento hace lo que declara: separa lo explícito por ruta, lo deducido y lo abierto, y **no resuelve unilateralmente** ninguna de las 11 discrepancias.
- Las 184 citas son verificables y correctas en rango. No hay paráfrasis que invente contenido.
- La cobertura de métodos es prácticamente completa: I1 (6 variantes), I2 (7 variantes), I4 (6 métodos), I5 (7 familias, 11 representaciones), I6 (3 topologías + matriz normativa §2.2). Sólo falta una familia desaconsejada de I3 (A-03) y una subvariante de I5 (A-04).
- La disciplina entre líneas es correcta: no traslada la política de admisión de I6 a I3–I5, no impone COLA universalmente, no mezcla las condiciones de suspensión de I3, I4 e I5.

**Por qué no es APTO sin más**
- **D-01 subestima el problema.** No es «qué texto requiere actualización editorial»: I2 declara a I3 «no iniciada y bloqueada» mientras I3, I4 e I6 la citan como predecesora cerrada. Eso toca la validez de la secuencia Opción C, no la redacción.
- **A-01 es un error comprobable**: la ruta de degradación de I4 apunta a una clave inexistente en I1.
- **A-02 deja fuera un anexo normativo entero**: el contrato numérico de I5 tiene tres revisiones en el LAB en estado «pendiente de aprobación humana», y la matriz presenta I5 como aprobado sin advertirlo.

Los tres son corregibles **sin reescribir la matriz**: dos notas de discrepancia y una fila de anexos.

---

## 9. Límites de lo que esta auditoría permite concluir

**Permitido concluir**
- CR-01.1 representa de forma fiel y verificable el contenido de las seis investigaciones en la revisión `9025a4e`, con las salvedades A-01…A-10.
- Las once discrepancias D-01…D-11 están correctamente identificadas y ninguna ha sido cerrada por decisión del auditor.
- El documento es utilizable como base de trabajo para el dictamen de Cris, una vez incorporadas las observaciones MAYORES.

**Prohibido concluir**
- Que los seis consensos estén implementados, probados sintéticamente o validados con audio real. **No lo están** y esta auditoría no lo evaluó.
- Que algún método sea superior. No se ejecutó ningún motor, ninguna prueba ni ningún procesamiento de audio.
- Que la arquitectura de implementación esté aprobada o sea viable. No se diseñó ni se evaluó.
- Que la adenda numérica de I5 esté aprobada. Sigue pendiente de aprobación humana.
- Que la ubicación de CR-01.1 en una rama sin PR sea adecuada para su gobernanza. Es un problema de proceso, ajeno al contenido auditado.

**No realizado, por restricción expresa:** modificación de CR-01.1 o de los documentos originales, implementación de código, pruebas sintéticas, procesamiento de audio, pruebas WAV, merges, pull requests, cherry-picks, resets, force-push y cualquier alteración de `main` o de la rama de CodeRabbit.
