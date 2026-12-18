<!-- coderabbit-ai-generated:v1 -->

# C3 — Núcleo Mix-Driven Soft Gating · piloto sintético

**PASS_LIMITED · pendiente de auditoría de Cris.** Rama `coderabbit/c3-soft-gating/a1252bd4`, padre directo `68c472a0f9085676e2be7725e149c31a9ed3f1be`. El commit final se identifica con `git log -1 --format=%H -- auditorias/validacion_c3_soft_gating/INFORME.md`.

## Fuentes y decisiones

[C3 v0.2 §§10.1, 12–13](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/68c472a0f9085676e2be7725e149c31a9ed3f1be/auditorias/continuidad/DISENO_OPERATIVO_CONSENSO_3_V0_2.md), [Plan V3.1 I3-01/02/03/04/08/10](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/68c472a0f9085676e2be7725e149c31a9ed3f1be/auditorias/continuidad/PLAN_UNICO_CORRECCION_PILOTO_INVESTIGACION_3_V3_1.md) e [I3 §3.3 y §6](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L200). La implementación no importa módulos históricos. La lectura de antecedentes fijó la media frecuencial uniforme de radio explícito y bordes truncados, y el reemplazo directo de bins de una banda fallida por el prior interpolado.

- Perfil declarado: Φ es su producto convexo con descriptores del Mix; perfil omitido: Φ=0. Ψ agrega riesgos habilitados de la rama en orden lexicográfico; sin riesgos habilitados, Ψ=0. Un riesgo es un indicador, no evidencia de error acústico.
- Puntaje S = α_reg·Φ − α_pen·Ψ. El softmax computa el equivalente a log(π)+β·S centrando antes de exponenciar; la guarda del denominador original se comprueba en dominio logarítmico. β=0 o S constante recuperan el prior instantáneo si la celda es válida y pasa la guarda. Todos los modelos admitidos participan; con diferencias extremas puede haber pesos redondeados a cero por subdesbordamiento, sin ranking ni exclusión deliberada.
- Suavizado frecuencial, EMA causal con inicialización en la primera trama, e interpolación lineal entre centros con prolongación de extremos. El radio se trunca en los límites; el EMA no consulta el otro canal ni la otra rama. Las guardas permiten renormalizar únicamente **pesos**, nunca descriptores, riesgos o máscaras. No se aplican ajustes de nivel ni posprocesado.
- Un indicador del dominio inválido o una etapa de pesos inutilizable dispara fallback. Los bins que pertenecen a la banda fallida reciben exactamente el prior interpolado en esa rejilla. El prior de banda sustituido puede contribuir a suavizar una banda vecina como en el antecedente; no se atribuye un fallback directo a sus bins si no se reemplazaron. No se usa fallback para rescatar una configuración, geometría o máscara de entrada inválida.

## Contrato del núcleo

`soft_gating(config, descriptors, risks, masks, guide_modes)` procesa una rama por vez, sin estado compartido entre llamadas. No admite archivos ni espectros complejos. El llamador entrega guías ya admitidas, coordenadas compatibles y máscaras ya extraídas: `projected_real` es la representación primaria del diseño; `magnitude_ratio` se admite como alternativa independiente sin mezclar modos. El núcleo coteja los modos declarados en orden de modelos; no acredita que una extracción real se haya ejecutado según su etiqueta.

| Entrada | Forma/validación |
| --- | --- |
| `config` | Diccionario explícito. `branch`: `branch_sdv` o `branch_sdi`; `channels`: `["L","R"]`; `fusion_domain`: `mask_stft`; `mask_extraction_mode`: modo de la llamada; `smoothing_causality`: `causal_ema`. Claves ajenas se rechazan. |
| Ejes | `declared_ids`, `admitted_ids` y `descriptor_ids`: listas de strings únicos en orden. Los admitidos son un subconjunto declarado. `band_edges_hz` y `bin_hz`: listas finitas estrictamente crecientes; bins dentro de bordes. Centros en puntos medios; bandas semiabiertas, último borde incluido. Un bin en un borde interno pertenece a la banda de la derecha. |
| Parámetros | `softmax_temperature`, `alpha_reg`, `alpha_pen`: finitos ≥0; `band_smooth_radius`: entero ≥0; `temporal_ema`: [0,1); `den_eps` y `sum_tol`: (0,1). No hay valores de calibración implícitos. `τ_config=1e-12` aprobado para este piloto, con borde inclusivo y ajuste por masa solo después de validar perfiles y penalizaciones. |
| Mapas opcionales | `model_profiles`: por ID declarado, B filas de D pesos en [0,1], convexos. `penalty_convex_weights`: mapa convexo no negativo sobre `e_proj`, `e_quad`, y según rama `e_decay` (SDV) o `e_sil` (SDI). `prior_weights`: mapa exacto de IDs declarados, B elementos positivos por modelo, masa 1 por banda dentro de `min(sum_tol,1e-12)` antes de seleccionar por ID y renormalizar sobre los admitidos; omitido = uniforme. `complementary_pair`: declaración de los IDs del par, solo para comprobar la salvaguarda cuando hay exactamente dos admitidos; no autentica la evidencia. |
| Tensores NumPy float64 | `descriptors (2,T,B,D)` en [0,1]; `risks` con claves habilitadas y tensores `(K,2,T,B)` en [0,1); `masks (K,2,T,F)` finitas en [0,1]. No se convierte o repara la entrada. Descriptores/riesgos fuera de dominio se diagnostican por celda; forma/dtype incompatibles son errores. `guide_modes`: lista K con el modo de cada guía. |

Devuelve `(resultado, informe)`. En `PASS_LIMITED`, `resultado.mask (2,T,F)` es la suma convexa de máscaras sintéticas; se devuelven `instant` y `smoothed (2,T,B,K)`, `interpolated` y `applied (2,T,F,K)` para inspección en memoria. NaN en las etapas de candidatos indica vector no disponible, no un peso efectivo. Un candidato interpolado puede incluir el prior de banda usado como insumo temporal/frecuencial y diferir del vector aplicado. El informe JSON deduplica vectores referenciados por fallback y registra rama, canal, trama, banda, bin, etapa, motivo y SHA-256 de la serialización JSON ordenada de la **configuración**, no de manifiestos ni de audio. Si una banda fallida no posee bins, la traza referencia su prior de banda usado para suavizado. Registra masas declarativas ajustadas y orden de modelos.

Con K<2 o par no acreditado se devuelve `BLOCKED` sin pesos. Configuración, formas o metadatos inválidos lanzan `ValueError`. Una combinación numéricamente fuera de rango da `FAIL` sin clipping ni salida. Las entradas no se modifican. El coordinador real de procedencia, acreditación de guías, extracción de indicadores, máscaras y síntesis quedan fuera del alcance.

## Evidencia de ejecución

**9 PASS / 0 FAIL / 0 BLOCKED / 0 NOT_EXECUTED** entre las pruebas seleccionadas. El [log íntegro](ejecucion.log) y los [resultados JSON](resultados.json) muestran casos individuales. Repetición sintética con fallback: igualdad de bytes de tensores y del informe; el JSON incluye hashes y traza de ese caso. Se ejecutaron oráculos de prior/softmax, rango de pesos, estabilidad, suavizado, respuesta al riesgo, independencia, suspensión, rechazos, no mutación y fallbacks de banda/bin. La comparación documental y la separación respecto al motor histórico se comprobaron estáticamente; no se validaron los indicadores acústicos, rendimiento de producción, precisión perceptual ni calibración de parámetros.

Ubuntu 26.04.1, Python 3.14.4, NumPy 2.5.5. Comando de prueba:

```bash
set -o pipefail
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=experimentos/consenso_3 OPENBLAS_NUM_THREADS=1 \
  /tmp/c3-operativo-venv/bin/python -m unittest discover -s experimentos/consenso_3/tests -v \
  2>&1 | tee auditorias/validacion_c3_soft_gating/ejecucion.log
```

No se repitieron las 56 pruebas históricas ni C3-K5. EMA bidireccional, DES, Top-M, Viterbi, modelos, MVSEP, WAV, audio real, evaluación perceptual, integración y C7 quedan **NOT_EXECUTED**. Las sumas de los cinco artefactos se comprueban con `sha256sum -c auditorias/validacion_c3_soft_gating/SHA256SUMS`.
