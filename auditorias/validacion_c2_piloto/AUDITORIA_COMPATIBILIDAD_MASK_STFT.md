<!-- coderabbit-ai-generated:v1 -->

# C2 — Auditoría de compatibilidad del flujo mask_stft

**Dictamen documental:** el núcleo es compatible con las dos extracciones de máscara en su interfaz numérica. Falta una frontera de admisión que compruebe semántica, representación, rejilla y procedencia antes de apilar las máscaras. Una forma compatible por sí sola no acredita esos requisitos.

**Base del núcleo y padre directo:** `b329800ad204f88c74a9a9debab04dcd2df1b95a`. **Rama:** `coderabbit/c2-mask-flow-audit/a1252bd4`.

## Fuentes contrastadas

- [C2 v0.4 §§2.2, 3, 4, 5.1, 6, 8 y 11](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3d5b8847e55817c302f82bae2dbb89c3f7846b6c/auditorias/continuidad/DISE%C3%91O_OPERATIVO_CONSENSO_2_V0_4.md): alcance por rama, conjunto de referencia, dominios, selección abierta, validación y trazabilidad.
- [Investigación 2 §§3 y 6](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L106): mediana escalar, parámetros separados, requisitos heredados y derivación Vía B.
- [Investigación 1 §2.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L89) y [§6](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L257): fórmulas de extracción y controles del flujo común.
- [mediana_mascaras.py](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/b329800ad204f88c74a9a9debab04dcd2df1b95a/experimentos/consenso_2/mediana_mascaras.py): interfaz, validaciones y reducción por K verificadas por lectura.

## Flujo propuesto

```mermaid
flowchart LR
    O["Mix Original · identidad común"] --> I["Máscaras instrumentales en la rejilla SDV"]
    O --> V["Máscaras vocales en la rejilla SDI"]
    I --> A["Admisión SDV · apilado K × 2 × T × F"]
    V --> B["Admisión SDI · apilado K × 2 × T × F"]
    A --> M["Mediana instrumental · 2 × T × F"]
    B --> N["Mediana vocal · 2 × T × F"]
    M --> S["Aplicación posterior: (1 − M_inst) · X_SDV"]
    N --> T["Aplicación posterior: (1 − M_voc) · X_SDI"]
    O --> S
    O --> T
```

Cada rama usa la STFT del mismo Mix Original en su propia rejilla configurada. Si las rejillas coinciden puede reutilizarse X; no se presupone que coincidan. En una rama, Mix y guías deben compartir coordenadas de canal, tiempo y frecuencia. Para cada canal, la máscara estima la fracción del objetivo a retirar; el residual espectral es `(1 − M) · X`. SDV retira la estimación instrumental y SDI la vocal. La iSTFT corresponde a una etapa posterior bajo las condiciones de reconstrucción de I1/I2. No se resta una máscara de otra, no se usa SDV para obtener SDI y no se impone que las dos máscaras sumen uno. Aplicar la máscara sobre X usa la fase del Mix; no recupera la fase original de la guía.

## Contrato mínimo del adaptador — propuesta para aprobación

| Frontera | Datos y controles mínimos |
| --- | --- |
| Contexto de rama | Rama y `target_scope`: `branch_sdv / instrumental_full` o `branch_sdi / full_vocal_with_reverb`. Dominio `mask_stft`; un solo modo de extracción explícito por llamada. Identidad del Mix (SHA-256 en el flujo real), configuración exacta e identificador de rejilla con orden explícito L/R, coordenadas de tramas y bins, SR, N y referencia a los parámetros STFT y bordes usados. |
| Por guía | ID de estimación, modelo/familia, configuración efectiva, stem/rol, rama, alcance y representación; referencia e identidad verificable del archivo de origen, vínculo al mismo Mix, historial de procesamiento disponible y vínculo entre esos datos y su máscara. Conservar SHA-256 de entradas y configuración conforme al contrato común. Propuesto: referenciar el artefacto de máscara o su digest si se serializa; el formato y la canonicalización de ese digest no se fijan aquí. |
| Admisión | Verificar procedencia y controles heredados (SR, dos canales, N, finitud y ausencia de desplazamientos ocultos), alcance homogéneo y coincidencia de Mix, rejilla y modo de extracción. Igual T/F no acredita igual rejilla. Cada máscara debe ser un ndarray NumPy real, sin datos enmascarados, finito, en [0,1], con forma `(2,T,F)`, ejes no vacíos y orden L/R acreditado. No corregir mediante clipping, relleno, remuestreo, conversión de representación ni transposición implícita. Propuesto para el piloto: rechazar identidades ambiguas o registros duplicados antes de contar K; no imponer una política general de deduplicación por nombre de modelo. |
| Llamada | Una por rama: apilar únicamente guías aceptadas como `(K,2,T,F)`, con K efectivo ≥3 para mediana. Verificar tipos y valores individuales antes de apilar; si no hay representación numérica común sin pérdida, no convertir silenciosamente. Trazar la correspondencia entre índices e IDs. Core-5 es el conjunto acordado de referencia sujeto a elegibilidad; K≥3 es el mínimo matemático y no autoriza por sí solo a degradar un ensayo Core-5. |
| Salida | Máscara real `(2,T,F)`, finita y en [0,1], con el mismo orden L/R y rejilla, acompañada de rama, Mix, representación, configuración y lista de guías admitidas. El adaptador propuesto devuelve máscara o diagnóstico por rama, sin emitir audio ni fabricar una salida cuando no puede acreditar el lote. |

## Correspondencia y brechas

| Requisito documental | Estado en el núcleo |
| --- | --- |
| I2 §§3 y 6.1: mediana escalar, centro impar y promedio central par, K≥3 | Coincide. El código ordena por K y conserva los ejes L/R, T, F. Preserva el dtype para K impar; para K par usa float64 o el dtype de entrada si es más ancho. |
| I2 §§6.2–6.3 e I1 §2.2: máscaras reales acotadas | Ambos modos encajan tras la extracción: `projected_real` proyecta sobre la fase del Mix usando potencia en el denominador; `magnitude_ratio` usa razón de magnitudes. Las fórmulas documentadas acotan la máscara individual. Sus valores pueden diferir para las mismas guías, por ejemplo una guía en cuadratura. Compatibilidad de forma y rango no implica equivalencia ni autoriza mezclarlas. |
| C2 v0.4 §§2.2, 6.1, 8 y 11: independencia y trazabilidad | El cálculo es independiente por celda y canal, sin estado entre llamadas. El núcleo no recibe rama, Mix, rejilla, etiquetas de canal ni procedencia. Admitiría mezclas semánticas o ejes mal etiquetados si los números y la forma fueran válidos. Es la brecha que debe cerrar el adaptador. |
| I2 §6.3.C: aplicar el complemento al Mix Original | El núcleo entrega M; no recibe X ni hace STFT, multiplicación, síntesis o validación del residual. Se mantiene fuera del adaptador sintético inicial. |

## Decisiones abiertas y siguiente paso

**Para aprobación:** aceptar el contrato anterior y fijar el esquema físico de metadatos; definir la evidencia suficiente de origen, alineación y vínculo máscara–rejilla; decidir cómo se comunica y gestiona la admisión parcial, incluida la pérdida de elegibilidad de Core-5. En ensayos futuros quedan por decidir la representación por rama, los parámetros STFT y de extracción aplicables (incluidos bordes y manejo de entradas sin una máscara válida), y el método robusto definitivo. No se propone aquí un valor, un default ni una regla de fallback. MelBand 11/4 sigue abierto.

**Siguiente componente propuesto:** un adaptador sintético que reciba máscaras ya calculadas y metadatos de prueba, valide un lote por rama y llame al núcleo intacto. Para aislar el primer ensayo, una inconsistencia de admisión en el lote devolvería un diagnóstico de esa rama, sin reorientar ejes, sustituir guías ni elegir un subconjunto automáticamente. Esta es una propuesta de ensayo, no una política aprobada del motor.

**Pruebas a autorizar después de la revisión:**

1. Dos lotes homogéneos, uno por modo de extracción, con máscaras artificiales distintas y oráculo de mediana por celda. Comprobar salida y trazabilidad de la representación.
2. Lotes de igual forma con modo mixto, Mix distinto, rejilla distinta, canales invertidos, rol incorrecto, alcance distinto o procedencia ausente: rechazar antes de llamar al núcleo. Probar también ID duplicado, máscara inválida, ejes vacíos y K efectivo menor de tres.
3. Alterar solo L y comprobar R; variar SDV sin alterar SDI y viceversa. Verificar que la rama válida conserva su resultado y su identidad cuando la otra falla. Comprobar correspondencia de IDs y K con la pila real.
4. Como prueba separada de la etapa posterior, usar únicamente coeficientes complejos sintéticos etiquetados: `M=0` conserva X y `M=1` lo anula; un valor intermedio conserva la fase en los coeficientes no nulos. Rechazar una rejilla distinta aun con igual forma. Sin iSTFT.

Auditoría estática; no se creó código funcional ni se ejecutó el núcleo, WAV, canciones, audio real, MVSEP, modelos ni C7. **C7: NOT_EXECUTED.** Pendiente de dictamen de Cris.
