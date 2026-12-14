# SDV-SDI_SGM — Diseño operativo del Consenso 2
## Investigación 2: Consensos robustos

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:131961a66cd67208ff8324150cef4c20c0cbf4f3e7e2995c89f5c99e40b87dc4 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:14455647101efef0abd599b2ad2ba8af440d4cef2052e11797ecbd6c0652c874 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:0bef1b3309bcaafbb1d7c2d89e2b856b243e4376279e580c330642868b1ef22d -->

**Versión:** 0.4 — consolidación documental de Core-5; pendiente de auditoría independiente de Cris y aprobación final del propietario.

**Base de esta revisión:** [ficha v0.3 íntegra](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/630e5b1ed4a423be69408e15c7f28f844000a2d1/auditorias/continuidad/DISE%C3%91O_OPERATIVO_CONSENSO_2_V0_3.md) y [matriz v0.3](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/630e5b1ed4a423be69408e15c7f28f844000a2d1/auditorias/continuidad/MATRIZ_CORRECCIONES_C2_V0_3.md) en `630e5b1ed4a423be69408e15c7f28f844000a2d1`; [CR-01.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3b11d63b35cde3fa33298c28a8673815e3eaa919/auditorias/continuidad/CR_01_MATRIZ_CONTRACTUAL_SEIS_CONSENSOS.md). Las decisiones Core-5 y sus reservas se trazan en la [matriz v0.4](MATRIZ_DECISION_ARQUITECTURA_C2_V0_4.md).

<!-- /coderabbit-ai-generated:v1 -->

**Base verificable:** adjunto v0.2 íntegro, SHA-256 `cab9d0eabd3684ea62332db6b21094db5d8d9434238c52f28cbebed5e13e3458`; [revisión independiente](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/fe4a4f5cfa460cd0fe18abb7474c04d10a94d133/auditorias/continuidad/REVISION_C2_V0_2.md). Investigación 2 se consulta en `9025a4e951763216c53e8af00cd30da59b5886ac`.

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->
**Fecha:** 13 de diciembre de 2026
**Estado:** PROPUESTA PARA REVISIÓN Y APROBACIÓN DEL PROPIETARIO
**Alcance:** Diseño documental. No autoriza implementación, pruebas sintéticas, separación MVSEP, procesamiento de audio real ni evaluación auditiva.

---

## 1. Propósito y criterio de cierre

Este documento convierte la Investigación 2 —Consensos robustos— en una propuesta operativa para el Consenso 2 (C2), preservando las dos líneas base heredadas de la Investigación 1:

- **Vía B:** media aritmética sobre máscaras proyectadas `M^(proj)`.
- **Vía A:** media aritmética `avg_wave` en waveform.

C2 busca limitar la influencia de estimaciones atípicas o discrepantes sin confundir robustez estadística con calidad perceptual.

Un detalle minoritario —consonantes, respiraciones, sibilancias suaves, transitorios, reverberación o información espacial— puede ser legítimo aunque se aparte de la mayoría.

El cierre de este diseño no equivale a implementación, validación sintética ni validación auditiva.

### 1.1 Fuentes y discrepancia documental de estado

**Fuente técnica primaria:**
`G-mini_v2/public/investigaciones/Investigacion_2_Consensos_Robustos.md`

**Fuente de continuidad:**
`SDV-SDI_SGM_DOCUMENTO_MAESTRO_CONTINUIDAD_2026-12-13.md`

Existe una discrepancia que C2 no resolverá unilateralmente:

- <!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a499776db427c3cafbd9d4bb35f589c36304c3c0174927f7aab42e83c5f3790d -->

El índice oficial registra la Investigación 2 como aprobada documentalmente. La afirmación equivalente de la v0.2 sobre el Documento Maestro de Continuidad no se ha verificado independientemente.

<!-- /coderabbit-ai-generated:v1 -->
- El encabezado, §8.1 y la nota final del archivo fuente de Investigación 2 todavía indican `en investigación` o aprobación pendiente.

Este documento conserva ambos registros como discrepancia de gobernanza. No declara ni revoca la aprobación de la investigación.

### 1.2 Categorías de decisión

Para evitar confundir requisitos con recomendaciones, cada decisión se clasificará de la siguiente manera:

- **REQUISITO DOCUMENTAL:** exigencia explícita de la Investigación 2 o de las invariantes del proyecto.
- **PROPUESTA DE CRIS:** recomendación para concretar el diseño; requiere aprobación del propietario.
- **DECISIÓN ABIERTA:** el documento fuente no fija un valor o la aplicación necesita definición posterior.
- **PENDIENTE DE VERIFICACIÓN:** requiere evidencia de compatibilidad o comprobación posterior.
- **NO AUTORIZADO:** actividad fuera del alcance actual.

### 1.3 Límite de autoridad

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a9c51db909f17814d2bd201e6734163dd3f652c6b297525926a9cf66112dfc07 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:2fd151747f522b845f71327816c5fac7651d776a5aa9996ee61e3178d0523834 -->

C2 v0.4 es una propuesta documental de diseño.

<!-- /coderabbit-ai-generated:v1 --> La aprobación documental no autoriza implementación ni ejecución.

<!-- /coderabbit-ai-generated:v1 -->

No autoriza:

- Modificar motores existentes.
- Crear o modificar módulos de producción.
- Ejecutar separaciones de audio.
- Enviar material a MVSEP.
- Ejecutar C7.
- Realizar pruebas con audio real.
- Declarar superioridad de un estimador.
- Seleccionar un ganador global.

Cualquier transición a esas actividades necesitará autorización expresa del propietario.

---

## 2. Objetivo acústico y flujo de señal

Las ramas son independientes y parten siempre del Mix Original.

**Rama SDV:**

`SDV = Mix Original − estimación instrumental consensuada`

**Rama SDI:**

`SDI = Mix Original − estimación vocal consensuada`

`branch_sdv` recibe exclusivamente estimaciones instrumentales con objetivo acústico homogéneo.

`branch_sdi` recibe exclusivamente estimaciones vocales con objetivo acústico homogéneo.

Cada rama puede tener distinto:

- Número de entradas K.
- Método robusto.
- Dominio.
- Modo de extracción.
- Configuración de parámetros.
- Conjunto de modelos.
- Configuración estéreo.

No se exige:

`SDV + SDI = Mix Original`

El residuo es diagnóstico, no una condición de optimización ni un criterio obligatorio de aceptación.

### 2.1 Objetivos semánticos

**SDV — Separación de voz:**

Evitar que la estimación instrumental consensuada sustraiga elementos vocales legítimos:

- Voz principal.
- Coros y armonías.
- Respiraciones.
- Consonantes.
- Sibilancias suaves.
- Colas vocales.
- Información espacial asociada a la interpretación.

**SDI — Separación instrumental:**

Evitar que la estimación vocal consensuada sustraiga elementos instrumentales legítimos:

- Ataques.
- Transitorios.
- Cuerpo instrumental.
- Armónicos.
- Texturas.
- Reverberación instrumental.
- Información espacial.

### 2.2 Homogeneidad semántica de las entradas

**REQUISITO DOCUMENTAL:** no mezclar en una misma votación robusta objetivos incompatibles.

Ejemplos de incompatibilidad:

- Vocal completo frente a `Lead-only` de Karaoke.
- Señal `wet` frente a señal `dry` de De-Reverb.
- Estimaciones instrumentales con objetivos semánticos diferentes.
- Estimaciones vocales que representen alcances distintos sin declararlo.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:289a5ff2785afd3ddefdb9f1173134409ae9f85b9b02f87a510f23bc3f27d82d -->

**REQUISITO DOCUMENTAL — C2-V02-08:** I2 §6.1 exige `target_scope` homogéneo por rama: `instrumental_full` para las estimaciones instrumentales y `full_vocal_with_reverb` para las vocales. La comprobación operativa del estado semántico y sus evidencias se concreta en esta propuesta sin alterar ese alcance.

<!-- /coderabbit-ai-generated:v1 -->

Si no puede demostrarse esa homogeneidad, se deberá rechazar la entrada o separar el conjunto en grupos compatibles.

No se permitirá corregir automáticamente una incompatibilidad semántica mediante transformaciones no documentadas.

---

## 3. Entradas, modelos y cardinalidad

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:661588018035f3efece94090d1f0a5e6f854fee3762447e0af9d77b6a1ed2780 -->

### 3.1 Contrato heredado de entradas

**I2 §6.1 / C2-V02-08.** Mix Original y estimaciones se identifican y registran con SHA-256. Cada guía declara ID, modelo/familia, rol, ruta, dominio y representación; se acredita su relación con el mismo Mix y se mantienen por rama los conjuntos de entradas y configuraciones. SR idéntico al Mix, dos canales L/R, longitud exacta N, finitud y ausencia de desplazamientos ocultos son controles heredados de I1. Se rechazan incompatibilidades; no hay remuestreo, recorte, desplazamiento, cambio de polaridad ni alineación oculta. La coincidencia de duración no prueba alineación ni coherencia de fase o polaridad. Para `median_wave` I2 §2.2 exige temporalidad y polaridad/fase coherentes respecto al Mix.

**Propuesta operativa derivada del antecedente C1, pendiente de adopción para C2:** registrar solicitud, trabajo, modelo/configuración, respuesta, etiqueta de salida, archivo descargado y su hash; conservar evidencia verificable de origen y temporalidad revisada independientemente. Los metadatos de cabecera no demuestran alineación acústica; una revisión documental no demuestra perfección temporal. No se asume que MVSEP suministre determinados campos o autenticación. Una guía sin evidencia suficiente no se admite. No sustituir la guía por otra rama ni corregirla automáticamente. No trasladar sin decisión el formato local de C1 como requisito literal de I2.

Tras rechazar una guía se vuelve a evaluar el K efectivo y la elegibilidad del método; si es insuficiente la rama queda sin resultado válido. Un error común del Mix puede afectar ambas ramas; el mecanismo concreto de publicación parcial es una decisión pendiente. No hay fallback automático a C1 por cardinalidad insuficiente. La trazabilidad de diagnóstico, incluida la causa, no constituye por sí sola una nueva guía de entrada. [I2 §§2.2 y 6.1](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L85-L96).

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:28791e2ea66177da9e9abbf9f32ed12e69a214437fc40791920f4f95c1accabe -->

### 3.2 Entradas por rama: arquitectura Core-5 acordada

Core-5 fija el perfil documental de **Core-4 + un especialista por rama**, por decisión del propietario. Son cinco guías previstas para `branch_sdv` (`instrumental_full`) y cinco para `branch_sdi` (`full_vocal_with_reverb`). El especialista `142` es instrumental y el `143` es vocal. No se intercambian ni se mezclan guías de polaridad contraria. Las dos ramas mantienen sus conjuntos y configuración independientes. La admisión efectiva sigue sujeta a §§3.1 y 8 y al contrato de I2.

**E1 (decisión del propietario):** encargo C2 v0.4 §§2–4, que especifica los IDs, opciones y stems esperados. **E2 (contrato):** [I2 §§6.1–6.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L233-L256), que exige homogeneidad semántica y configuración separada por rama; no acredita IDs del proveedor. **E3 (referencia de catálogo):** no se encontró `modelos MVSEP.md` en los adjuntos ni en el historial Git local consultado. Las asignaciones se registran tal como fueron comunicadas, sin confirmación independiente de catálogo, etiquetas, defaults ni de la ejecución. El comportamiento interno de canal queda `UNKNOWN`. Las opciones omitidas quedan sin especificar; los valores de `add_opt*` se conservan como cadenas.

| Rama | Pos. | Modelo | `sep_type` | Opciones comunicadas | Stem esperado |
|---|---|---|---|---|---|
| SDV | 01 | BS Roformer 124 bands | `40` | `add_opt1="171"`, `add_opt2="2"`, `add_opt3="0"` | Instrumental `other` |
| SDV | 02 | MelBand Roformer | `48` | A: `add_opt1="11"`; B: `add_opt1="4"`. Ambos: `add_opt2="2"` | Instrumental; etiqueta exacta pendiente |
| SDV | 03 | BS PolarFormer 124 bands | `123` | `add_opt1="163"` | Instrumental estándar; etiqueta exacta pendiente |
| SDV | 04 | Sub Roformer | `146` | `add_opt1="189"` | Instrumental `instrum` |
| SDV | 05 | BS Roformer HyperACE v2 instrumental | `40` | `add_opt1="142"` | Instrumental correspondiente; etiqueta exacta pendiente |
| SDI | 01 | BS Roformer 124 bands | `40` | `add_opt1="171"`, `add_opt2="2"`, `add_opt3="0"` | Vocal `vocals` |
| SDI | 02 | MelBand Roformer | `48` | A: `add_opt1="11"`; B: `add_opt1="4"`. Ambos: `add_opt2="2"` | Vocal `vocals` |
| SDI | 03 | BS PolarFormer 124 bands | `123` | `add_opt1="163"` | Vocal estándar; etiqueta exacta pendiente |
| SDI | 04 | Sub Roformer | `146` | `add_opt1="189"` | Vocal `vocals` |
| SDI | 05 | BS Roformer HyperACE v2 vocals | `40` | `add_opt1="143"` | Vocal `vocals` |

**Alternativas completas.** Se aplican las opciones de la tabla anterior. Cada rama contiene una única variante MelBand; el propietario todavía no ha elegido entre 11 y 4. Nunca se incorporan juntas ni se usa una como sexta guía.

| Perfil alternativo | SDV: cinco posiciones | SDI: cinco posiciones |
|---|---|---|
| A · MelBand 11 | BS Roformer 171 · MelBand 11 · BS PolarFormer 163 · Sub Roformer 189 · HyperACE instrumental 142 | BS Roformer 171 · MelBand 11 · BS PolarFormer 163 · Sub Roformer 189 · HyperACE vocal 143 |
| B · MelBand 4 | BS Roformer 171 · MelBand 4 · BS PolarFormer 163 · Sub Roformer 189 · HyperACE instrumental 142 | BS Roformer 171 · MelBand 4 · BS PolarFormer 163 · Sub Roformer 189 · HyperACE vocal 143 |

**Límites de la evidencia.** Los SDR 17.40 y 11.39 fueron mencionados por el propietario; no se atribuyen a `modelos MVSEP.md` ni a un modelo concreto sin fuente específica. SDR, Fullness y Bleedless son métricas distintas y sus benchmarks no acreditan calidad perceptual. Compartir familias o modos de fallo puede correlacionar errores; cinco guías no garantizan independencia estadística. `UNKNOWN` se refiere al procesamiento L/R interno de los modelos, no a las reglas de C2: se mantienen dos canales sin downmix, modificaciones silenciosas ni transformaciones no autorizadas. Las fórmulas originales de §2 se mantienen.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:85a5550173e691abaa573837352899815796080cb65224b3f2439e8826d4812f -->

### 3.3 Cardinalidad por estimador

**REQUISITO DOCUMENTAL — C2-R01:** el K efectivo se evalúa por rama y método. I2 rechaza K=2 como consenso robusto; el catálogo fija K≥3 para mediana, mediana geométrica y Huber, y §6.1 exige K≥3 para Tukey. Huber complejo sigue el régimen robusto de I2. Tukey recomienda K≥4, sin hacerlo mínimo universal.

| Método | Mínimo y condiciones de I2 | Referencia práctica |
|---|---|---|
| Mediana, geométrica, Huber y Huber complejo | K≥3; mediana par promedia los dos valores centrales | K=3 sensible a MAD=0; K=4 solo tolera un extremo en la mediana |
| Tukey escalar | K≥3 | K≥4 recomendado; no implica superioridad |
| Recortada y winsorizada | K≥3 y K−p_low−p_high≥2, con p enteros no negativos | K≥4 para p_low=p_high=1; I2 §8.2 recomienda K≥4 para variantes no degeneradas |

K=5 es una propuesta experimental condicionada a entradas compatibles, no una obligación. [I2 §§2.1 y 6.1–6.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L76-L83).

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:00cc9524f29a08e2863f008d6034f32bc4db9a2c50d7ab888a548cd0d798b654 -->

### 3.4 Aclaración C2-R01: cardinalidad y recorte

En I2 `p_low` y `p_high` cuentan observaciones, no proporciones; cualquier conversión desde proporciones requiere una decisión adicional. Para ambos métodos se impone además K−p_low−p_high≥2, referido al núcleo central que determina los límites. `trimmed_mean` divide la suma retenida por ese número; `winsorized_mean` reemplaza los extremos por los valores de frontera y divide por K. Con K=3 y p=1 bilateral queda un núcleo y se rechaza; con una sola cola p=1 quedan dos. Dos colas cero son una configuración sin protección por recorte. Una condición de retención aceptable no acredita robustez perceptual. [I2 §§3.2 y 6.1–6.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L124-L137).

<!-- /coderabbit-ai-generated:v1 -->

### 3.5 K de referencia para C2

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:378be9b2f76c6fbe38704a3119da43be70acf9ec8e2097dcf1211dc3c4fc1d3d -->

**DECISIÓN DEL PROPIETARIO:** Core-5 es el perfil de referencia acordado, sujeto a elegibilidad de las cinco guías; K=5 no es un mínimo contractual de I2.

<!-- /coderabbit-ai-generated:v1 -->

Esto no significa que:

- Todos los métodos requieran K=5.
- Todas las ramas deban utilizar el mismo K.
- K=5 garantice independencia entre modelos.
- K=5 garantice mejor calidad perceptual.
- K=5 deba convertirse en valor definitivo.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f68f8feb39a488586c97560f9e10e81a3084a6a6255026e4dd7b8427603cfe34 -->

Se conservarán K=3 y K=4 como casos comparativos cuando el método lo permita; los cambios de K usan subconjuntos documentados, y al comparar operadores sobre el mismo K se mantienen las mismas entradas.

<!-- /coderabbit-ai-generated:v1 -->

Para Tukey, se preferirá K≥4 conforme a la recomendación documental.

La selección definitiva dependerá de la compatibilidad de las entradas, la estabilidad del estimador y la evaluación posterior.

---
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ee32c386d8145e21956d4cbe8243d66f00467313e08dd66db1b2e0ad36c1a410 -->

## 4. Dominios de procesamiento y representaciones

<!-- /coderabbit-ai-generated:v1 -->

C2 deberá permitir estudiar consensos robustos en diferentes dominios,
sin asumir que todos los estimadores son intercambiables entre ellos.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:37b70c46d601f2f58d00516b364060a2fe243cb3d0c3cc42534eda64977b6908 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:eea3f23726ddb3571c5e7172ba05e23c51bf0ae0177f024852d8108304f59c80 -->

### 4.1 Dominios candidatos

<!-- /coderabbit-ai-generated:v1 -->

**I2 §§6.2–6.3.C / C2-V02-08.** Los dominios disponibles documentalmente no fijan cuál se seleccionará por rama:

| Dominio | Métodos en el esquema operativo I2 | Derivación por canal |
|---|---|---|
| `waveform` | `median` (`median_wave`) | `SDV_c=x_c−median_k(s_inst,k,c)`; análogo para SDI y guías vocales |
| `mask_stft` | mediana, recortada, winsorizada, Huber y Tukey escalar; extracción `projected_real` o `magnitude_ratio` | `SDV_c=iSTFT((1−M_inst,c)X_c)`; análogo para SDI |
| `complex_stft` | mediana geométrica o Huber complejo; Tukey complejo no confirmado | `SDV_c=x_c−iSTFT(S_inst,c)`; análogo para SDI |

La selección de dominio es independiente para cada rama. Las máscaras se recortan a [0,1] y usan la fase del Mix como referencia, con pérdida de cuadratura, truncamiento y posible inconsistencia STFT. La ruta compleja conserva la orientación compleja obtenida, no impone fase del Mix ni aplica medianas marginales Re/Im. I5 no establece equivalencia general entre estas representaciones.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:20b9e7a1dc3586a4bdcee69fadda665be50fb571f4e46f2ecccb7b91db80cf47 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f7d100464c7bef6209ca8873941eb9c7b1008ee84975991fbc75295877d8b158 -->

### 4.2 Extracción de la estimación consensuada

<!-- /coderabbit-ai-generated:v1 -->

Las dos referencias obligatorias de C1 son la media aritmética temporal `avg_wave` y la media aritmética de máscaras `projected_real`. `magnitude_ratio` es una extracción de máscara documentada por I1/I2, no una tercera referencia ni una vía implementada en ese C1. En C2 cada guía solo aporta a su rama y una configuración documenta el estimador y representación usados. [I2 §§0 y 6.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L14-L17).

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:e41419682edce803d0d373145213c64962edd663d4d1c9d31d21ba63c68f4ca7 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f9206cf9d67b174a9fa7dbd0e4c7ded6bf115237ce33ed09785109e4bb4ba5cd -->

### 4.3 Fase y señal original

<!-- /coderabbit-ai-generated:v1 -->

**C2-V02-10.** I2 remite a COLA/NOLA y bordes de I1 para ambas rutas STFT. Para el análisis/síntesis de la STFT sin modificar del Mix, C1 usa por canal RMS relativo ≤1e-6 y máximo normalizado por pico ≤1e-5, N exacto y salida exactamente nula para original nulo; son decisiones C1, no tolerancias universalmente heredadas. D-08 es una discrepancia, no una tolerancia. Su aplicabilidad a C2, ventanas, padding, normalización y gestión de bloqueo permanecen pendientes de decisión justificada. Para síntesis normalizada no se impone COLA universalmente: se verifica la condición pertinente del esquema. El round-trip del Mix, la consistencia de una STFT modificada y la evaluación auditiva son cuestiones distintas.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:3967fffd75acdc3ee63e346dc0d07b94611bec32f76ebd66cce92fc33aa452e9 -->

## 5. Familias de estimadores robustos

<!-- /coderabbit-ai-generated:v1 -->

Las siguientes familias constituyen el conjunto candidato de estudio.
Su inclusión en esta ficha no significa que todas estén aprobadas
como métodos operativos.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:d9ddc39d454ac0e1a208832c6c0a33017488d609efe47443cdb7df69bcfdd911 -->

### 5.1 Mediana

<!-- /coderabbit-ai-generated:v1 -->

La mediana busca reducir la influencia de observaciones extremas.

Debe estudiarse:
- Definición de la mediana para cada representación.
- Tratamiento de valores pares de K.
- Comportamiento ante estimaciones discrepantes.
- Conservación de detalles musicales minoritarios.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:1c0b6c817f9c5ff18111b7bc95816794d959c5c3f093cc7964b2444656cd1439 -->

Estado: variante documentada en I2; su selección para C2 queda pendiente.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:e24a8d7c4972b649038a143ab1239424535117bcc4e18daa79667fc72271d96a -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:c9452bcd23531190c56f1c7da5f843b646bf637e44b861143a2af95dc2eae699 -->

### 5.2 Mediana geométrica

<!-- /coderabbit-ai-generated:v1 -->

**C2-R02.** El objetivo conceptual no ponderado de I2 §1.2 es `argmin_z Σ_k ||z−Z_k||₂`. En §6.3.A.4 se usa Weiszfeld regularizado con `d_k^(r)=sqrt(||Z_k−θ^(r)||₂²+ε_w²)`, `ε_w>0` fijo en unidades de amplitud, y fallback `Σ π_k Z_k` si `Σ π_k/d_k ≤ den_eps`. Con θ igual a una observación, d=ε_w, sin división por cero.

**Deducción operativa para revisión:** la actualización ponderada normalizada `θ^(r+1)=(Σ π_k Z_k/d_k)/(Σ π_k/d_k)` tiene puntos estacionarios del objetivo ponderado suavizado `Σ π_k sqrt(||Z_k−θ||²+ε_w²)`. No es automáticamente el minimizador del objetivo original no ponderado. Los π del fallback se explicitan en I2 §6.3.A.4; su papel en todas las iteraciones, su aplicación a la definición conceptual, inicialización, tolerancia de parada y comportamiento ante no convergencia/no finitos quedan pendientes de decisión. El denominador tiene unidades de amplitud inversa; no reutilizar automáticamente el valor adimensional de IRLS. No confundir este fallback con la inicialización robusta de IRLS. No se ha validado una variante ponderada ni su convergencia.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:64b048926f7da26fca0d42ac3e2d9500e899db97536517c76f967e8c4292671e -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:0e3bb27f8869646f815243a2e23838caa29eaad4b820c0a8c266c531a0763176 -->

### 5.3 Media recortada (trimmed mean)

<!-- /coderabbit-ai-generated:v1 -->

I2 §3.2 ordena las máscaras y promedia los elementos `p_low+1` a `K−p_high`; su denominador es `K−p_low−p_high`. Ambos recortes son enteros no negativos; véanse las condiciones de §3.4. La asimetría es configurable, introduce sesgo direccional y no protege la cola sin recorte. Empates y parámetros elegidos requieren especificación y evaluación posterior.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ff6f6f0c44c4f04b5198b1e35757275ab90231f9c188ec611899e120b93c847b -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:c2c61d70c6d62c300494af0330f2579e54598f2015e5a307d0a888aa3667f0a2 -->

### 5.4 Media winsorizada

<!-- /coderabbit-ai-generated:v1 -->

I2 §3.2 reemplaza los `p_low` menores por la frontera inferior y los `p_high` mayores por la frontera superior, conserva K términos y divide por K. Rigen las mismas condiciones de §3.4; dos colas cero son no-op. La selección de parámetros, empates y desempeño perceptual siguen pendientes.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:2c11a925960d61f1005cd0988d47c1032e9dd5c5da281471690b1899c63bf04a -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:7ceaafa7af72dc863a4934439f45ad6a4bb17d760fe69751e167bd2df5094c23 -->

### 5.5 Huber IRLS

<!-- /coderabbit-ai-generated:v1 -->

I2 §§3.2 y 6.3 define `u=(y−θ)/σ̂` y `w_H=1` si `|u|≤δ`, o `δ/|u|` si `|u|>δ`, con δ>0. Con escala positiva y entradas válidas sus factores matemáticos son positivos. La actualización pondera por `π_k w_k`; la convexidad del objetivo no asegura unicidad ni convergencia finita. La escala y los fallbacks se precisan más adelante; la finitud numérica en una implementación requiere futura validación.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:37d685ce861d34c4ed4609b0250e0213ca8378a528c6419fc0a80ec3be41082d -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:2e8e5065d7620727f0ed020b307cd7c0abdaff82f629e3cdd8723d85ff04ae0c -->

### 5.6 Tukey biweight IRLS

<!-- /coderabbit-ai-generated:v1 -->

I2 §3.2 define `w_T=(1−(u/c_T)^2)^2` si `|u|<c_T`, y cero cuando `|u|≥c_T`, con c_T>0. El objetivo no convexo depende de escala e inicialización. El denominador insuficiente retorna la inicialización según I2 §6.3.A; el desempate de objetivos Tukey no está fijado. El peso nulo no implica que el detalle eliminado sea un error acústico.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4052a53d66a060c8c3875ddbaf074dc6fe968fafab7585cde16a60ae6dc59e8a -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a77965c84d5eceb7ba30190fd0a6c73a65cfa0c1939cfa13d89ab337b8a0c915 -->

### 5.7 Huber complejo

<!-- /coderabbit-ai-generated:v1 -->

I2 §6.3 usa la norma euclídea compleja del residuo y un factor real que pondera conjuntamente Re e Im de cada coeficiente; no hay votaciones marginales. La escala se expresa en amplitud espectral, no en potencia. Los valores concretos y la compatibilidad de cada etapa de análisis/síntesis quedan pendientes de validación autorizada.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a6f0197dda798d47aa2f378cee4bb5f35f00d765f997bbbd1a92440510227bc7 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:1eabbd2dda31cb087fa51504ff07008e4471217fd96dcccffeaea83e86571909 -->

### 5.8 Tukey complejo

<!-- /coderabbit-ai-generated:v1 -->

**C2-R05 / D-03 abierta:** I2 §§2.2 y 3.3 lo menciona conceptualmente, mientras §§6.2 y 6.3.C solo incluyen `geometric_median` y `huber_complex` en el esquema operativo complejo. No se confirma como método implementable ni se determina fallback por analogía. La resolución formal corresponde a la dirección técnica.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:46ec51abfe66bdff653003fb2729f02baa376335cd0a28443a6aad2f57dab546 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:5e2de3aa42784fc799f39ac35f1bad42aed53c9a10dcba1f7eedf2febbd68b17 -->

## 6. Tratamiento estéreo

<!-- /coderabbit-ai-generated:v1 -->

Las señales y salidas L/R se conservan separadas y no se mezclan ni se convierten a mono. La independencia de decisión depende del modo IRLS; `joint_lr_distance` acopla pesos, no señales. La configuración se declara por rama. [I2 §6.3.B](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L276-L286).

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:45569fe8055874a21abac8573e4fa2f4934bea563ca03de33a78962f9036a5e0 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4fe8d60e24495d486e887796b77c4aa792d6c2145bf50c93f07e3ed307901a5d -->

### 6.1 Modo independiente

<!-- /coderabbit-ai-generated:v1 -->

`independent_lr` está documentado en I2 §6.2. Cada canal calcula distancias, escala, pesos, actualización y fallback independientemente; no utiliza la información del otro para su decisión estadística. Cris propone usarlo inicialmente, sujeto a decisión y comparación futuras.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:32fbdb1f471a5ff07617244257e4092f20f060470e457c39c092ce42d577cb0f -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:0d14470a6cec2e597fe0287438cb8a2c72278eabf07f799b4611e12d27cefbfa -->

### 6.2 Modo conjunto de pesos

<!-- /coderabbit-ai-generated:v1 -->

**C2-R03 / I2 §6.3.B.** Calcular separadamente `σ̂_c` y `u_k,c=(y_k,c−θ_c)/σ̂_c`. Con `E_c=|X_c|²`, `0<τ_sil=silent_channel_ratio<1`, si `E_c < τ_sil·max(E_L,E_R)` y el otro canal está activo, `γ_c=0` y `γ_otro=1`; la desigualdad es estricta. Si ambos están activos o ambos por debajo del piso absoluto de silencio, `γ_L=γ_R=1`. El valor del piso absoluto, la igualdad con ese piso y la regla completa para otras fronteras requieren decisión sin inventar umbrales. Con silencio absoluto de ambos y piso positivo se utiliza el caso de ambos por debajo; el audio de ambos canales sigue separado.

`u_joint,k = sqrt((γ_L |u_k,L|² + γ_R |u_k,R|²)/(γ_L+γ_R))`. El factor `w_k(u_joint,k)` es común, y `θ_c' = Σ π_k w_k y_k,c / Σ π_k w_k` usa la señal propia de cada canal. Por tanto un cambio en L puede cambiar el peso aplicado a R y viceversa. Ante denominador insuficiente se retorna el par inicial; si el último iterado es inválido se retorna el par inicial válido, y ante no convergencia finita se compara el objetivo acoplado del par con escalas y activación constantes. La regla de parada conjunta precisa y el tratamiento cuando el par inicial no es válido permanecen pendientes de especificación segura; si no hay resultado válido, bloquear. El acoplamiento es una alternativa documentada de contraste, no garantía de calidad.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:c3bd3751a91b9a70ade065339c83a51d51ec843b42ff1bd2463f6219fb6d03d1 -->

### 6.3 Regla de evaluación

<!-- /coderabbit-ai-generated:v1 -->

Ambos modos deberán compararse sin modificar el material original.

La evaluación deberá identificar si el acoplamiento de pesos:
- Conserva diferencias espaciales legítimas.
- Reduce o aumenta artefactos.
- Elimina detalles presentes en un solo canal.
- Introduce dependencia estadística perjudicial.

No se declarará superior un modo por métricas agregadas
sin inspeccionar el comportamiento individual de L y R.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:6069dc47dc29030677b7763ad8778f72c0aa5ae28ce726847b1bc788460ef894 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:41a5d4b8045892dbb376867e4edf81486edc2d2a2fea1c8a736da96dbaa55c25 -->

## 7. Parámetros y clasificación

<!-- /coderabbit-ai-generated:v1 -->

**C2-V02-09.** I2 §6.2 declara configuración independiente por rama; <!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:c9afda31c49cd9a84e7a510e0d37539c31dfcb44d4d5450ccdd8b15c00839ab9 -->

los dominios y métodos se detallan en §4 de esta versión

<!-- /coderabbit-ai-generated:v1 -->. Las siguientes son condiciones de ese contrato y no fijan valores empíricos:

| Campo público I2 / ámbito | Regla documentada | Ejemplo o pendiente |
|---|---|---|
| `fusion_domain`, `robust_method` | Opciones y compatibilidad de I2 §6.2 | Dominio y método por rama pendientes |
| `mask_extraction_mode` | `projected_real` o `magnitude_ratio` en máscara | Selección pendiente |
| `stft_params` | En ambos dominios STFT, condiciones I1 COLA/NOLA y bordes | Ventana, NFFT, hop y aplicación de D-08 pendientes |
| `trim_params.p_low`, `.p_high` | Enteros ≥0 y núcleo ≥2 para recortada/winsorizada | Cantidades por rama pendientes; no son proporciones |
| `m_estimator_params.threshold` | δ>0 Huber o c_T>0 Tukey | 1.345 y 4.685 son valores iniciales de estudio I2, sin calibrar |
| `m_estimator_params.scale_floor` | σ_min>0 en máscara; factor α_min>0 relativo en complejo | Valores pendientes |
| `max_iters`, `tol`, `den_eps` en `m_estimator_params` | `max_iters` entero ≥1; tolerancia de parada y guarda de denominador | 5–10, 1e-5 y 1e-12 son ejemplos I2, no calibración; perfiles y unidades pendientes |
| `prior_weights` en `m_estimator_params` | π_k>0, suma 1; uniforme 1/K por defecto para Huber/Tukey | Priors concretos por rama pendientes; no son automáticamente clave de I1 |
| `stereo_weight_coupling` | `independent_lr` o `joint_lr_distance` para IRLS | Inicial independiente propuesto por Cris |
| `silent_channel_ratio` | En modo conjunto, τ_sil en (0,1) | 1e-3 es ejemplo de I2; piso absoluto pendiente |

`epsilon_w` es regularizador interno positivo en la fórmula de I2 §6.3.A.4, en amplitud; `epsilon_amp` es símbolo de piso de amplitud en §6.3.B.1, sin clave pública definida en §6.2. Sus valores y exposición de interfaz están abiertos. `irls_fallback_zero_weight` y `irls_non_converged` son diagnósticos, no parámetros. El umbral de Weiszfeld tiene unidades inversas de amplitud mientras el IRLS suma pesos adimensionales; no extrapolar un valor entre usos.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:3f8d5f2702823e974bcf5c4c307ca678ae5e097b6fe9cc9bab5a0e6fc834afab -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:5566e1321494cfcc3b8bf0a84f0ad71864dfd6455905928ba3a51ae3a1946869 -->

### 7.1 Pesos iniciales

<!-- /coderabbit-ai-generated:v1 -->

En Huber/Tukey I2 §6.2 establece `prior_weights` positivos normalizados con valor uniforme por defecto `1/K`. Es una regla documental de I2, no un valor inventado por Cris. El uso de π en Weiszfeld tiene el alcance abierto indicado en la mediana geométrica. I4 remite a `prior_weights` de I1, pero I1 no define esa clave: D-12 sigue abierta y la suspensión de I4 es una alternativa explícita.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:713a625bdd334d713edb132f9d84bec827ce18f11fa104f264ab361010725adb -->

### 7.2 Parámetros no congelados

<!-- /coderabbit-ai-generated:v1 -->

Ninguno de los valores propuestos en esta sección deberá
convertirse en valor contractual por el solo hecho de aparecer
en esta ficha.

Cada parámetro deberá clasificarse como:

- Requisito explícito de la investigación.
- Decisión de diseño pendiente.
- Propuesta de Cris.
- Valor que requiere calibración experimental.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:cf95146983739235b78bfd25ea0ed8aa75b201e55966b28cc25562a3c283016f -->

La calibración con audio real queda fuera del alcance actual. Las condiciones normativas y los valores de estudio de I2 siguen siendo distintos de los valores efectivos por decidir.

<!-- /coderabbit-ai-generated:v1 -->
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:689d51fc7d05f99ac53b434e20152b93a5f6a0f25578d6bc5fd7b547ed00e1b2 -->

## 8. Validación de entradas y condiciones de rechazo

<!-- /coderabbit-ai-generated:v1 -->

Antes de ejecutar cualquier estimador, cada rama deberá validar
sus entradas de forma independiente.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:368c11b674b3366d8b8706d383f4bc8ec229e035aad937243fc74ed0a1e9729f -->

### 8.1 Validaciones estructurales

<!-- /coderabbit-ai-generated:v1 -->

Se deberá comprobar:

- Existencia de las estimaciones declaradas.
- Identidad y correspondencia de cada entrada.
- Cardinalidad compatible con el estimador.
- Dimensiones y representación esperadas.
- Frecuencia de muestreo y longitud compatibles.
- Número de canales correcto.
- Ausencia de valores NaN e Inf.
- Compatibilidad temporal entre las estimaciones.
- Metadatos y procedencia suficientes para identificar las entradas.

Una entrada inválida no deberá transformarse silenciosamente
en una entrada válida mediante recortes, desplazamientos,
rellenos o conversiones no declaradas.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4643a3610acf98c666ff7e813e9d97993cb51674fca3d8a1281cf5bf662635af -->

### 8.2 Rechazo de entradas inválidas

<!-- /coderabbit-ai-generated:v1 -->

Se propone distinguir los siguientes estados:

| Situación | Comportamiento |
|---|---|
| Entrada inexistente | Rechazar |
| Cardinalidad insuficiente | Rechazar |
| Dimensiones incompatibles | Rechazar |
| Representación incompatible | Rechazar |
| NaN o Inf en entradas | Rechazar |
| Desalineación temporal no autorizada | Rechazar |
| Metadatos obligatorios ausentes | Rechazar |

El rechazo deberá identificar la causa y la rama afectada.

No se permitirá que una rama válida oculte el fallo de la
otra rama.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ae6f2958a059a141506c948ef099e8447a7cf4de64774f60e9411b4966c5af22 -->

### 8.3 Independencia de ramas

<!-- /coderabbit-ai-generated:v1 -->

SDV y SDI deberán validar sus entradas de forma independiente.

Un fallo exclusivo de SDV no deberá provocar que SDI sea
recalculada con entradas de SDV.

Un fallo exclusivo de SDI no deberá modificar el resultado
de SDV.

Los errores comunes que afecten a la identidad del Mix Original
o a la integridad global del manifiesto podrán bloquear ambas.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:45f15ad967fe8a717b5d705e1128382ec8e759f6a310103830df745f64a807f3 -->

## 9. Estabilidad numérica y fallbacks

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:60a8adfb411e59a5899f803d4aad7d4dd2e031096d68dfc54f94b52383ea7544 -->

Los fallbacks deberán ser explícitos, deterministas y auditables. Las reglas ya definidas por I2 se conservan; las restantes permanecen abiertas.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:945aebc11141f9fc30ef938112adacb16fd56ede48959958b7e766c9e4c796b1 -->

No se permitirá sustituir silenciosamente un estimador; la media compleja prevista por I2 para el fallback de Weiszfeld y la inicialización robusta prevista para IRLS se identifican y registran explícitamente.

<!-- /coderabbit-ai-generated:v1 -->

Cada fallback deberá registrar:
- Método original solicitado.
- Condición que provocó el fallback.
- Rama afectada.
- Parámetros originales.
- Método alternativo utilizado.
- Resultado de la alternativa.
- Estado final de la operación.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:d9e2d61d688d41bc94419654257fcf67b6047c16e94e2e15517004761aac6bf8 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:5c949b0b69efb5927149ef42253a6b5122cb85a334d4025bd0e9f4c9e64a07a9 -->

### 9.1 MAD igual a cero

<!-- /coderabbit-ai-generated:v1 -->

**C2-R04 / I2 §6.3.A.1:** `σ_0,c=1.4826·median_k ||y_k,c−θ_0,c||`; `σ̂_c=max(σ_0,c,σ_min,c)` con piso positivo. Usar valor absoluto en máscara y norma euclídea compleja en STFT; el piso opera también cuando la MAD positiva es menor que el piso. En complejo §6.3.B.1 define `σ_min,c=α_min·max(median_k ||Z_k,c||₂,ε_amp)`, en amplitud. §6.2 llama «energía» a la referencia mientras la fórmula usa magnitud; la interpretación dimensional y su alcance fuera del modo conjunto siguen abiertos. Ningún valor se calibra aquí. La inicialización en complejo menciona mediana geométrica o «componente inicial»; elección y unicidad quedan pendientes sin habilitar mediana marginal como método complejo.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:792abdb60a23df050191436ad388036b99a46bb77a65f34256fa9b06edefa778 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:97a2132c2c52c946c3c53b784ac1a43ff3e464fa03d2a25d159a86eaacc2e520 -->

### 9.2 Denominadores inválidos

<!-- /coderabbit-ai-generated:v1 -->

**C2-R06.** Para IRLS `W=Σπ_k w_k`: si `W≤den_eps`, incluido cero, retornar la inicialización robusta válida y registrar `irls_fallback_zero_weight`. Si faltan valores finitos para una inicialización válida, no publicar un resultado; bloquear la rama afectada. Los no finitos de entrada se rechazan antes de iterar. Un denominador no finito o una operación intermedia inválida no se etiqueta como bajo umbral: se diagnostica la invalidez y solo se retorna la inicialización cuando corresponde a la regla de iterado inválido de I2; ante ambigüedad o fallo sin inicial válido, bloquear. No introducir un método alternativo silencioso.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f6c270d5f3180287060ab2c2580abf3a0f26498ce1d507bde120133aa12d4bb9 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:7849de832c40e378720a5e2041d05068dc25f3d5fdacaf5d3a57b9d0c22b5c0b -->

### 9.3 Weiszfeld y mediana geométrica

<!-- /coderabbit-ai-generated:v1 -->

Se aplican las expresiones y reservas de la sección de mediana geométrica: `ε_w>0`, coincidencia regularizada y fallback a `Σπ_k Z_k` para `Σπ_k/d_k≤den_eps`. La regla no es el fallback IRLS. Escala del umbral, inicialización, comprobación de no finitos, convergencia y diagnóstico específico permanecen pendientes. Si no existe fallback admisible y finito, bloquear; no afirmar que la regularización obtiene exactamente el mínimo no suavizado.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:49270a2b64ebf644ab54365c337a91315c632f7ec0b10a57bc345aac7397cb08 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:0a1d2f7634659015e05c2cacea7dfbd49405ad4a288bdca13e794df48c0d3017 -->

### 9.4 Huber IRLS

<!-- /coderabbit-ai-generated:v1 -->

I2 §6.3.A.3: al alcanzar `max_iters` con diferencia entre iterados ≥`tol`, registrar `irls_non_converged`. Un último iterado no finito también registra no convergencia y retorna la inicialización válida sin evaluar ese iterado. Si el candidato es finito, recortarlo a [0,1] para máscara y comparar su objetivo Huber con el de la inicialización, usando mismos datos, escala fija, priors y umbral. Retornar la inicialización si el candidato no mejora. El respaldo no equivale a convergencia. El denominador insuficiente sigue la regla de la sección precedente.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:d782cf7c6ae89ae6c2f8b41d31646f1c6eea4c5c66913955874f062bace4bde4 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:c0c472ba3f7d1a676891d3f759bf02a54a37e49869eef75d23770cfd32354300 -->

### 9.5 Tukey biweight IRLS

<!-- /coderabbit-ai-generated:v1 -->

Los pesos nulos totales se incluyen en `W≤den_eps`: retorno a inicialización válida y contador de fallback. Ante iterado final no finito, registrar no convergencia y retornar inicial válido. Ante no convergencia con candidato finito, acotar la máscara a [0,1] y comparar ambos con el mismo objetivo Tukey, escala, priors y umbral, seleccionando menor objetivo. La igualdad de objetivos no tiene regla fijada por I2 y permanece pendiente; no implementar ni declarar un desempate aprobado. La no convexidad no garantiza un óptimo global.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:467f176b72f9d2c7626e579a39c99b5e2a96e2a175bac874c0efedad37401ed9 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:df24919d0ae548d76e7047a32c66117733e004d5f99d6fa1b1fb40834913ebb1 -->

### 9.6 No convergencia

<!-- /coderabbit-ai-generated:v1 -->

| Situación | Tratamiento documentado o propuesto |
|---|---|
| Entrada inválida o no finita | Rechazar antes de iterar; no usar fallback para legitimarla |
| Iteración intermedia inválida | Diagnosticar; si es el último iterado IRLS, usar inicial válido según I2; casos intermedios y precedencia pendientes |
| Denominador IRLS finito `≤den_eps` o todos pesos Tukey cero | Inicial robusto válido; contador de fallback |
| Candidato final finito sin converger | Comparación del mismo objetivo; registrar no convergencia y elección |
| Fallback finito y admisible | Continuar con estado explícito de fallback, no como convergencia |
| Sin inicial o fallback válido / empate Tukey sin regla | No presentar salida válida; bloquear hasta resolver |

Las etiquetas de estado definitivas son una propuesta de implementación pendiente. El criterio de parada del modo conjunto requiere precisión para el par.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:c8e264be4eb55df8f12b11dfdb528e1de0d0fb558e10cb906775d321995ee74c -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4b0fe442e2c35dde58e8c9383eb17dac7540e0dbf4a073ac42b5a79a57ec1f40 -->

### 9.7 Comparación de objetivos y desempates

<!-- /coderabbit-ai-generated:v1 -->

Mantener constantes datos, escala, priors, umbral y pérdida al comparar. En conjunto evaluar el objetivo del par con γ y escalas fijos. Huber devuelve el inicial en igualdad o si no mejora; Tukey no prescribe empate. No comparar pérdidas Huber y Tukey como si fueran el mismo objetivo ni describir fallback como convergencia. Se conserva el estado abierto de la selección en empate.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a0a4eb0dddf6d9601f89d80c11f91fc026cc7762ae5debdbb3eb9c3970e45deb -->

### 9.8 Fallos de una rama

<!-- /coderabbit-ai-generated:v1 -->

Se propone la siguiente regla:

- Fallo de SDV: SDV queda bloqueada; SDI conserva su evaluación
  independiente si sus entradas son válidas.
- Fallo de SDI: SDI queda bloqueada; SDV conserva su evaluación
  independiente si sus entradas son válidas.
- Fallo de identidad o integridad global: ambas ramas quedan
  bloqueadas.

La política final deberá ser compatible con el contrato
heredado de CR-01.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:c2d667490d962dd589f9a76341387de105c4440d822350ae814f985e1bca32c6 -->

## 10. Selección y evaluación de estimadores

<!-- /coderabbit-ai-generated:v1 -->

La selección no deberá basarse exclusivamente en una métrica
estadística o en la reducción de valores extremos.

La evaluación deberá separar:

1. Robustez estadística.
2. Estabilidad numérica.
3. Conservación de información musical.
4. Integridad temporal.
5. Conservación estéreo.
6. Calidad perceptual.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:c195b4769b68b0be8bc4d5af7cc9ff817341f594cb71278ea9b1c92e73a2ad11 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:8847664990059a1198bb2062f2ebf9fbd8881f17a4bca64c68b4bacc2d97ae6d -->

### 10.1 Protección de detalles minoritarios

<!-- /coderabbit-ai-generated:v1 -->

I2 §4.1 exige evaluación auditiva eliminatoria frente a C1 de pasajes con detalle legítimo minoritario: respiraciones, consonantes, reverberación, transitorios e información espacial. El comparador, pasajes, protocolo y decisión humana deben definirse antes de una futura ejecución autorizada; I2 no fija un umbral acústico numérico. Estadística y audición se reportan separadamente; ningún desacuerdo es automáticamente ruido.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:06bc6db1ef1ce6b132ff7ce21f29b918425538dce19b056db86bb2ff1a165ffd -->

### 10.2 Prohibición de umbrales inventados

<!-- /coderabbit-ai-generated:v1 -->

No se introducirán umbrales de correlación, calidad acústica
o superioridad perceptual que no estén respaldados por
la investigación o por un protocolo experimental aprobado.

Los umbrales que necesiten calibración deberán quedar abiertos.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:819cc0e6e4dfa12406a882ed651f44319ceb3e1a3e43b2c94087b9676d95866d -->

### 10.3 Comparaciones necesarias

<!-- /coderabbit-ai-generated:v1 -->

Se propone estudiar:

- Media de referencia frente a estimadores robustos.
- Estimadores robustos entre sí.
- K=3, K=4 y K=5, cuando sean compatibles con cada método.
- Modo estéreo independiente frente a modo conjunto de pesos.
- Waveform frente a representaciones espectrales compatibles.
- Comportamiento individual de SDV y SDI.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:0278aa0f1f6393d20b5cb7d3eb7e240a0cdba3f00370687acf18a2a3f7c1c56c -->

Core-5 es la arquitectura acordada para referencia; K=5 no es una cardinalidad contractual.

<!-- /coderabbit-ai-generated:v1 -->

No se declarará un ganador global a partir de una prueba parcial.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:8b4727eca94b6b4fe693ffbfea709aba0f9b4d4fdac572dd50fe938d67c7bf95 -->

## 11. Informes y trazabilidad

<!-- /coderabbit-ai-generated:v1 -->

Cada ejecución deberá generar evidencia suficiente para
reconstruir qué se intentó ejecutar y qué resultado se obtuvo.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:8f2326338e7c1f7b7b7619b1e8b9d7963970817500021d81d4377cd299d957e7 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:bf21c4f3aa7bd25c23b52f8a856cd3e0b583b20459660b50c1dd9d82deab3fef -->

### 11.1 Salidas estándar y su alcance

<!-- /coderabbit-ai-generated:v1 -->

I2 §6.4 conserva `SDV.wav`, `SDI.wav` y `report.json` para procesamiento válido, con el contrato común de I1. El residual es diagnóstico, sin exigir un WAV adicional ni reconstrucción de Mix. La forma física del manifiesto, trazas detalladas y política de publicación parcial de ramas permanecen propuestas pendientes; no presentar artefactos ausentes o incompletos como válidos.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f229baa7f627b52e7f48dfd248b79fa2858b49d926f3427fa0b9115f463bcbc4 -->

### 11.2 Identidad de las entradas

<!-- /coderabbit-ai-generated:v1 -->

El informe deberá registrar por cada estimación:

- Identificador.
- Modelo de origen.
- Stem o rol.
- Rama de destino.
- Dominio y representación.
- Archivo de origen.
- SHA-256.
- Frecuencia de muestreo.
- Número de canales.
- Número de frames.
- Duración.
- Historial de procesamiento disponible.

No se inferirá que dos archivos son equivalentes solo porque
tengan el mismo nombre.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:d4f282a79f8e4c3e618d1042863daaa5963f9480897967007a0dd6d9da80310d -->

### 11.3 Parámetros por rama

<!-- /coderabbit-ai-generated:v1 -->

El informe deberá conservar de forma separada:

- Estimador SDV.
- Estimador SDI.
- K de SDV.
- K de SDI.
- Dominio SDV.
- Dominio SDI.
- Representación SDV.
- Representación SDI.
- Parámetros SDV.
- Parámetros SDI.
- Modo estéreo.
- Inicialización.
- Iteraciones.
- Estado de convergencia.
- Fallbacks aplicados.

No se impondrá que ambas ramas utilicen el mismo estimador,
K o dominio.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:22b60321e5eaf0e178e7996bfa6c597b88be8193b1f4cc3b1e4bcf1dcc7a0573 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ace47078cdadb52bb65cf45d7f26f9abc2b279e43f18057ea8827c08f85f5191 -->

### 11.4 Métricas y diagnósticos

<!-- /coderabbit-ai-generated:v1 -->

**C2-V02-11 / I2 §6.4.** `report.json` registra desacuerdo: porcentaje de bins donde al menos un modelo recibe peso reducido o nulo (bandas y ataque/decaimiento cuando aplique), MAD promedio, distribución del residual diagnóstico y contadores `irls_fallback_zero_weight` e `irls_non_converged`. Conservar identificación de rama, canal, método, parámetros y universo de medida. La representación exacta de denominadores, ausencia de bins elegibles, métodos sin pesos y valores indefinidos debe especificarse antes de implementar; no convertirlos silenciosamente en 0%. I2 no exige una matriz masiva por bin.

Separar: validación de entradas y procedencia; estabilidad numérica y fallbacks; convergencia; desacuerdo estadístico; y evaluación perceptual futura por rama y canal. Ninguna estadística certifica calidad auditiva; no fijar umbrales acústicos sin protocolo aprobado.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:e7b9bd491e3d3fc94560728afa0c806bc0d520d4a16488c7db1b1f09ae6f0d88 -->

### 11.5 Estados de ejecución

<!-- /coderabbit-ai-generated:v1 -->

Se propone que el informe diferencie claramente:

- Completado.
- Completado con fallback.
- Rechazado por entradas.
- Fallido por inestabilidad numérica.
- Bloqueado por dependencia.
- No ejecutado.

La ausencia de un resultado no podrá interpretarse como PASS.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:5e527e9c6bbdf4648e49d9ea7e78a94c0a552b8210b30790eed747dc882b4e6c -->

## 12. Reproducibilidad

<!-- /coderabbit-ai-generated:v1 -->

La ejecución deberá poder auditarse mediante:

- Identidad de la versión del motor.
- Identidad de las entradas.
- Parámetros exactos.
- Semilla aleatoria, cuando corresponda.
- Entorno y dependencias.
- Comando de ejecución.
- Fecha y hora.
- Logs.
- Archivos de salida.
- SHA-256.

La reproducibilidad deberá distinguir entre:

1. Reproducibilidad del procedimiento.
2. Reproducibilidad numérica.
3. Equivalencia perceptual.

No se afirmará equivalencia perceptual solo porque dos ejecuciones
produzcan métricas similares.

La ausencia de aleatoriedad no deberá suponerse: se documentará
si el procedimiento utiliza operaciones o componentes no deterministas.
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:a720964393a5bbdda23c951a6a7743942effb3affad3bb4732311f85e87c2214 -->

## 13. Plan de validación sintética

<!-- /coderabbit-ai-generated:v1 -->

La validación sintética tendrá como objetivo comprobar la
corrección estructural, matemática y numérica del consenso.

No demostrará por sí sola calidad perceptual ni superioridad
sobre otros consensos.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:c429e460e2fc0d7c798315474e3001db09df1651365f04a888ca617f190e84ed -->

### 13.1 Alcance

<!-- /coderabbit-ai-generated:v1 -->

La futura validación deberá cubrir:

- Cada estimador que haya sido aprobado para implementación.
- Cada dominio y representación autorizados.
- Cardinalidades compatibles.
- Las dos ramas independientes.
- Los dos canales estéreo.
- Condiciones normales y casos límite.
- Rechazos de entradas inválidas.
- Fallbacks.
- Convergencia y no convergencia.
- Integridad de informes y procedencia.

No se ejecutarán pruebas de métodos que todavía estén
documentalmente en estado NO CONFIRMADO.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4033b4d667d0494769590712ef79a0ea002e8483beca10ed36b5a22e3427109d -->

### 13.2 Casos sintéticos mínimos

<!-- /coderabbit-ai-generated:v1 -->

Se propone organizar las pruebas en los siguientes bloques:

**Bloque A — Cardinalidad y entradas**
- K mínimo válido por estimador.
- K inferior al mínimo.
- K impar y par.
- Configuración de recorte degenerada.
- Dimensiones incompatibles.
- Entrada ausente.
- NaN e Inf.
- Identidad duplicada de entradas.

**Bloque B — Comportamiento robusto**
- Observaciones coincidentes.
- Una observación extrema.
- Varias observaciones discrepantes.
- Distribuciones simétricas.
- Distribuciones asimétricas.
- Diferencias de escala entre observaciones.
- Casos donde la mayoría no representa necesariamente
  el detalle musical legítimo.

**Bloque C — Estabilidad numérica**
- MAD igual a cero.
- Escala próxima a cero.
- Denominador nulo.
- Distancias nulas.
- Iterados no finitos.
- Pesos todos nulos.
- Convergencia rápida.
- Convergencia lenta.
- Límite de iteraciones alcanzado.

**Bloque D — Fallbacks**
- Fallback permitido.
- Fallback no permitido.
- Fallback con candidato inválido.
- Desempate.
- Registro correcto de la causa.
- Rechazo cuando no existe alternativa válida.

**Bloque E — Integridad estéreo**
- L y R diferentes.
- Información exclusiva de L.
- Información exclusiva de R.
- Un canal silencioso.
- Un canal de amplitud muy baja.
- Diferencias estadísticas entre canales.
- Comparación de independent_lr y joint_lr_distance.

**Bloque F — Integridad de salidas**
- Informe completo.
- Manifiesto completo.
- SHA-256 de entradas y salidas.
- Parámetros por rama.
- Registro de iteraciones.
- Registro de fallbacks.
- Rechazos correctamente documentados.
- Reproducibilidad de la ejecución.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:45d12f9e9a565ae7d1d8896a9b2534d8db2e6822a0d4b4100e0da42c19f243e5 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:065b729b1b2002d0de7c6bb4b635fab902e0b9dd8e46fa8300f2ed86f42057ce -->

### 13.3 Oráculos de validación

<!-- /coderabbit-ai-generated:v1 -->

**C2-V02-12.** Cada futura prueba necesita entrada sintética, configuración, expectativa fijada antes de ejecutar, criterio y tolerancia justificados, resultado y evidencia de alcanzar la condición. Ejemplos razonados, no ejecutados:

| Caso | Expectativa para una futura prueba |
|---|---|
| (0; 0,2; 0,6; 1), K=4 | Mediana 0,4; recorte inferior unitario 0,6; winsorización inferior unitaria 0,5 |
| K=3 con dos recortes unitarios | Rechazar núcleo de uno; K=3 con un recorte unilateral deja dos |
| MAD cero o inferior al piso; Weiszfeld coincidente | Aplicar escala positiva; distancia Weiszfeld ε_w; igualdad con guarda activa su fallback particular |
| IRLS no convergente finito, final NaN, entrada NaN | Comparar objetivos solo para candidato finito; inicial válido para último NaN; rechazar entrada NaN |
| Perturbar solo L | En modo independiente y perfil determinista fijado, R idéntico y L realmente cambia; en modo conjunto comprobar fórmula de pesos y ausencia de mezcla sin exigir invariancia de R |
| Casi silencio de un canal y silencio de ambos | Comprobar activación γ por las condiciones y piso aprobado en el perfil futuro; no inventar umbral |
| Procedencia insuficiente o fallo del Mix común | Distinguir la rama afectada del fallo común; no presentar salida inválida |
| Round-trip del Mix y STFT modificada | Evaluar por separado N y reconstrucción frente al diagnóstico de consistencia, con criterios aprobados |

Estas expectativas no son resultados ni autorizan ejecutar pruebas. Deben incluir escenarios para desempate Tukey solo cuando se resuelva la regla.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:52ab512254ee56ef9cc4c787708402b4771280d750c3be3bb52ce6024c8a5f07 -->

### 13.4 Evidencia obligatoria

<!-- /coderabbit-ai-generated:v1 -->

CodeRabbit deberá entregar:

- SHA del código probado.
- SHA de su commit padre.
- Lista de archivos modificados.
- Comandos exactos de ejecución.
- Dependencias y versiones.
- Logs completos.
- Resultados por caso.
- Informe agregado.
- Artefactos sintéticos.
- SHA-256 de los artefactos.
- Casos omitidos y motivos.
- Fallos y bloqueos.
- Diferencias entre ejecuciones.

Una prueba sin evidencia reproducible no podrá considerarse
validación cerrada.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ffa46345f6f617c59c9dd061652bdf94c8524a3b03f884dc391b52b28afcd0c8 -->

### 13.5 Revisión posterior

<!-- /coderabbit-ai-generated:v1 -->

La secuencia será:

1. Cris audita estáticamente la implementación.
2. Se comprueba que corresponde a la ficha aprobada.
3. CodeRabbit ejecuta únicamente las pruebas sintéticas
   expresamente autorizadas.
4. Cris audita código, logs y resultados.
5. Arena.ai realiza pruebas extensivas de estrés y regresión
   cuando exista una versión candidata suficientemente estable.
6. Cris emite un dictamen limitado al alcance realmente probado.

No se permitirá que una prueba sintética autorice por sí sola
una ejecución con audio real.

Estado: NOT_EXECUTED.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4f0fcc32d7f29c035da596d28dc0cf7f2232c35f3a06a5a0c2bf3c4eba734495 -->

## 14. Criterios para futuras pruebas con audio real

<!-- /coderabbit-ai-generated:v1 -->

Las pruebas con audio real constituyen una etapa posterior
y separada.

No forman parte de la autorización documental de C2.

Antes de iniciarlas deberán existir:

- Ficha técnica aprobada.
- Implementación auditada.
- Validación sintética cerrada.
- Pruebas de estrés y regresión suficientes.
- Manifiestos y procedencia verificables.
- Criterios de evaluación perceptual aprobados.
- Autorización expresa del usuario.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:197a388dc6fa5aa4c7f0c7e6f10231a526eb5b27c3274ff7c91e5e296c2d8f13 -->

### 14.1 Evaluación perceptual

<!-- /coderabbit-ai-generated:v1 -->

La evaluación posterior deberá distinguir:

**Rama SDV**
- Naturalidad vocal.
- Timbre.
- Respiraciones.
- Consonantes.
- Sibilancias.
- Coros y dobles voces.
- Reverberación.
- Colas espaciales.
- Intimidad vocal.
- Conservación de la imagen estéreo.

**Rama SDI**
- Separación instrumental.
- Reducción de contaminación vocal.
- Conservación de transitorios.
- Integridad de instrumentos.
- Ausencia de artefactos.
- Conservación espacial L/R.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ca0aab69a59257e66ed6cdccf3985c5f41f4186397c78316d5e323796750167f -->

### 14.2 Condiciones de evaluación

<!-- /coderabbit-ai-generated:v1 -->

Se conservará el Mix Original como referencia.

No se introducirán silenciosamente:
- Normalización.
- Cambios de ganancia.
- Ecualización.
- Limitación.
- Dither.
- Remuestreo.
- Downmix mono.
- Alineación automática.
- Desplazamientos temporales.

Cualquier modificación de esta naturaleza requerirá
un experimento separado y autorización expresa.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:4dffd8554e4873e2afe0db16666f882852a635d613ef5410fa2c278723f6a2a9 -->

### 14.3 Evaluación independiente de las ramas

<!-- /coderabbit-ai-generated:v1 -->

SDV y SDI deberán evaluarse por separado.

No se exigirá que su suma reconstruya exactamente el Mix Original.

El residual podrá estudiarse como diagnóstico, pero no se
convertirá en una medida única de calidad ni en un objetivo
obligatorio de reconstrucción.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:3279d9f3f51d69c1533eb0cb38659ebab712401531704a0391d97cb085149362 -->

### 14.4 Estado de pruebas reales

<!-- /coderabbit-ai-generated:v1 -->

- Audio real: NOT_EXECUTED.
- Evaluación perceptual: NOT_EXECUTED.
- Comparación de calidad entre métodos: NOT_EXECUTED.
- Selección de ganador: NOT_EXECUTED.
- Integración definitiva: NOT_EXECUTED.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:56977425cb16212e8d38efcd0817562114993dca4243cdb90d7bd23ad2fa644c -->

## 15. Riesgos y limitaciones

<!-- /coderabbit-ai-generated:v1 -->

Se identifican los siguientes riesgos:

| ID | Riesgo | Tratamiento |
|---|---|---|
| C2-R01 | Cardinalidad insuficiente o configuración degenerada | Separar mínimos formales y recomendaciones |
| C2-R02 | Weiszfeld inestable o mal interpretado | Especificar regularización y fallback |
| C2-R03 | Acoplamiento estéreo perjudicial | Evaluar modos independientes y conjuntos |
| C2-R04 | Escala compleja insuficiente | Definir escala y suelo numérico |
| C2-R05 | Formulación ambigua de Tukey complejo | Mantener NO CONFIRMADO |
| C2-R06 | No convergencia o fallback incorrecto | Separar rechazo, fallo y candidato finito |
| C2-R07 | Selección basada en umbrales inventados | No introducir umbrales sin fundamento |
| C2-R08 | Eliminación de detalles musicales minoritarios | Criterio eliminatorio de evaluación |
| C2-R09 | Dependencia de parámetros no definidos en I1 | Resolver en matriz maestra |
| C2-R10 | Confundir robustez estadística con calidad perceptual | Evaluaciones independientes |

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:2e514115551409c3a0e4f98a49a1d7ad9c23d678c0d69c33505029b66320904d -->

### 15.1 Limitaciones del diseño actual

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:219208e554f4ae524592f26beca85d6bb3f8abceb4600ddca65ee80843c55783 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:8b5631828cbd5e2ec94c392d8f637a90387120dccd8afeddaae81b012986873a -->

La ficha identifica los modelos y stems esperados de Core-5. Quedan por decidir MelBand, la admisión y el K efectivo, los dominios y métodos por rama, los parámetros calibrados, el modo estéreo y las políticas de fallback no especificadas por I2. La calidad con audio real no se ha evaluado.

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

Estas decisiones requieren contrastar la investigación,
consolidar dependencias y completar las etapas posteriores.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:1034e4f0474b1b343d07025ea155ba57e88a6950da287514480c87567cbede30 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:01efb3fa5f9cb75ae08cc1fa303e53e9b625b7ae664e657ef86872c5affc997e -->

### 15.2 Dependencias documentales

<!-- /coderabbit-ai-generated:v1 -->

**C2-V02-13 / CR-01.2:** D-01 conserva la discrepancia entre el índice (I2 aprobada) y el propio texto I2 (cierre pendiente y bloqueo de I3); no se decide qué prevalece. La fuente secundaria «Documento Maestro de Continuidad» citada al inicio no fue verificada independientemente en la revisión v0.2. I3 distingue confianza local y selección adaptativa de la dispersión intermodelo de I2; no se importan automáticamente DES o suavizado. I4/D-12 remite a `prior_weights` de I1 que no define esa clave; suspender la rama sigue siendo alternativa. I5 distingue máscara real, fase del Mix y STFT complejo; no se asume equivalencia ni se importan sus fallbacks. I6 H3 requiere soporte efectivo ≥3 antes de aplicar Huber; la positividad de factores Huber dentro de ese soporte es distinta. I6 AP-3 mantiene la cautela con K pequeño y heterogéneo. D-08 y tolerancias C1 quedan pendientes para C2. [CR-01.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3b11d63b35cde3fa33298c28a8673815e3eaa919/auditorias/continuidad/CR_01_MATRIZ_CONTRACTUAL_SEIS_CONSENSOS.md).

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f1f1a9355a5934ef57e9399d7ac9bf9b79d767327806f822f6f7af8e634677f6 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:eaa37a7dc79e050e382a2c549cc1ad0abe03f94d5dee422a02a0711cafdd8320 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ebe372b525ba9940b9cb6bf229e43db894c454af85308b77059c90c2e58918e6 -->

### 15.3 Reservas matemáticas conservadas

| Reserva abierta | I2 / CR-01.2 | Ficha íntegra v0.3 y alcance en v0.4 |
|---|---|---|
| Mediana geométrica / Weiszfeld | [I2 §1.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L55-L56) y [§6.3.A.4](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L273-L274) | [§§5.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/630e5b1ed4a423be69408e15c7f28f844000a2d1/auditorias/continuidad/DISE%C3%91O_OPERATIVO_CONSENSO_2_V0_3.md#52-mediana-geométrica) y [9.3](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/630e5b1ed4a423be69408e15c7f28f844000a2d1/auditorias/continuidad/DISE%C3%91O_OPERATIVO_CONSENSO_2_V0_3.md#93-weiszfeld-y-mediana-geométrica): alcance de π, inicialización, parada y vínculo entre objetivo conceptual no ponderado y actualización ponderada regularizada. |
| Huber complejo | [I2 §§6.2 y 6.3.A–B](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L250-L280) | [§§5.7](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/630e5b1ed4a423be69408e15c7f28f844000a2d1/auditorias/continuidad/DISE%C3%91O_OPERATIVO_CONSENSO_2_V0_3.md#57-huber-complejo), 7 y [9.1](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/630e5b1ed4a423be69408e15c7f28f844000a2d1/auditorias/continuidad/DISE%C3%91O_OPERATIVO_CONSENSO_2_V0_3.md#91-mad-igual-a-cero): escala en amplitud, no potencia; unidades, valor y alcance de `epsilon_amp` sin fijar. |
| Tukey complejo | [I2 §2.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L85-L94) frente a [§6.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L245-L248); CR-01.2 D-03 | [§5.8](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/630e5b1ed4a423be69408e15c7f28f844000a2d1/auditorias/continuidad/DISE%C3%91O_OPERATIVO_CONSENSO_2_V0_3.md#58-tukey-complejo): ruta operativa no confirmada; no confundir con el desempate de Tukey escalar, también abierto. |
| Estéreo conjunto | [I2 §§6.2–6.3.B](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L255-L286); CR-01.2 D-04 | [§§6.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/630e5b1ed4a423be69408e15c7f28f844000a2d1/auditorias/continuidad/DISE%C3%91O_OPERATIVO_CONSENSO_2_V0_3.md#62-modo-conjunto-de-pesos) y [9.7](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/630e5b1ed4a423be69408e15c7f28f844000a2d1/auditorias/continuidad/DISE%C3%91O_OPERATIVO_CONSENSO_2_V0_3.md#97-comparación-de-objetivos-y-desempates): acopla decisiones y pesos L/R sin mezclar señales; piso absoluto de silencio y parada conjunta abiertos. |
| Reconstrucción | [I2 §6.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L245-L247); CR-01.2 D-08 | [§4.3](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/630e5b1ed4a423be69408e15c7f28f844000a2d1/auditorias/continuidad/DISE%C3%91O_OPERATIVO_CONSENSO_2_V0_3.md#43-fase-y-señal-original): mantener COLA/NOLA y bordes según el esquema aplicable; los límites C1 quedan como referencia, sin adopción automática. |

## 16. Clasificación final de decisiones

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

**Heredado de I2:** dominios y métodos listados en I2 §6.2, cardinalidad, metadato `target_scope`, escala positiva, priors y fallback IRLS descritos en esta ficha. <!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:0fa39cc13cef1daaa802c0e840066ec132661ff25d012aa02ad41cf22c267b20 -->

**Decisión del propietario:** Core-5 como referencia condicionada. **Propuesta de Cris:** uso inicial

<!-- /coderabbit-ai-generated:v1 --> `independent_lr`, selección de familias y organización de casos futuros. <!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:82f049fca53fed823150eb4452cce638cd5e3221176aca72e0bcf444b8eb70e0 -->

**Decisión ya registrada:** arquitectura Core-5, modelos, identificadores y funciones instrumentales o vocales esperadas, conforme a lo comunicado y acordado por el propietario; la elección entre MelBand 11 y 4 permanece pendiente.

**Pendiente de verificación:** compatibilidad efectiva de cada configuración, identificadores y etiquetas reales del catálogo MVSEP, defaults del proveedor, correspondencia con el Mix y admisión de cada guía.

**Decisiones abiertas:** valores calibrados, relación entre objetivo geométrico y priors de Weiszfeld, política de empate Tukey, parada conjunta, piso absoluto de silencio, alcance de `epsilon_amp`, aplicabilidad de tolerancias C1, soporte Tukey complejo y formato operativo de informes.

<!-- /coderabbit-ai-generated:v1 --> Las reglas concretas ya fijadas por I2 no se vuelven a abrir bajo la etiqueta genérica «fallbacks pendientes».

<!-- /coderabbit-ai-generated:v1 -->

### A. Requisitos heredados

- Independencia de las ramas SDV y SDI.
- Uso del Mix Original como referencia.
- Conservación del procesamiento estéreo L/R.
- Trazabilidad de entradas y resultados.
- Ausencia de modificaciones silenciosas de señal.
- Rechazo de entradas incompatibles.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:63c7f3ca07f9d7fa3f0f467cfcce379a8f2728117e36afa3943aa651d8d313d4 -->

### B. Alcance de las verificaciones

La cardinalidad, escala, reglas de IRLS, familias y dominios han sido cotejados con I2 en esta propuesta. Permanecen abiertas las precisiones indicadas para Weiszfeld, convergencia conjunta y representación numérica; véanse las secciones correspondientes.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:5c8016dcf24c489908c12a293f387b35ed8876fbb692b16d28cc61df7cf536db -->

### C. Propuestas de Cris

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:d588e87d50045ac74bdc2ae578a8fdabcbcd712b9b63f1be320d10b65f16f91d -->

- K=5 fue propuesto como referencia y el propietario acordó Core-5, condicionado a entradas adecuadas. MelBand sigue pendiente.

<!-- /coderabbit-ai-generated:v1 -->
- Contrastes K=3 y K=4 cuando sean válidos e `independent_lr` como opción inicial.
- Organización de casos de pruebas futuras y detalles adicionales de informe.

Los ejemplos numéricos ya citados en I2 siguen siendo valores de estudio no calibrados.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:2d523d0011bdfdf1299e524101900d5d2631e03f098d0175ace1de0d794a3d2b -->

### D. Decisiones abiertas

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:cdc7bb1d0a4edb9d13aa9a2b442e36dc79caf36cbd6e679700f1e5e5bd8c83ec -->

Selección MelBand, compatibilidad efectiva de modelos y stems, K efectivo y dominio por rama; valores calibrados;

<!-- /coderabbit-ai-generated:v1 --> alcance de priors y parada de Weiszfeld; criterios para no finitos no especificados; desempate Tukey; parada conjunta y piso absoluto; `epsilon_amp`; tolerancias C1/D-08; Tukey complejo; formato operativo y selección de métodos. No se reabren por ello las reglas explícitas de fallback IRLS de I2.

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:46d2e8b5128d01559ae2bb8e98efd6273321eaa08d8113e6ac0f3f71c98b7587 -->

## 17. Estado documental y autorización

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:573d9483ad4b2a379525c5ade2c2a1651ee287af8a10750a30b3567e0960854d -->

### 17.1 Estado de esta ficha

<!-- /coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:5561086e9d91b69a373885ba1fdbfa8add56ebed572e399147ae73921f60afda -->

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:21251bfa315392b68d376439f19e4eba124a00bad45691080a765743ef52cc98 -->

C2 v0.4:

<!-- /coderabbit-ai-generated:v1 -->

<!-- /coderabbit-ai-generated:v1 -->

**BORRADOR OPERATIVO — PENDIENTE DE REVISIÓN INDEPENDIENTE.**

La ficha reúne una propuesta de diseño para organizar
el Consenso 2, pero no constituye todavía una especificación
técnica aprobada.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:dd2cea7a42c4ec9be4cd40c853bf02a4f0a9a7f35afc1ea5b015214aba9ec2ad -->

### 17.2 Revisiones requeridas

<!-- /coderabbit-ai-generated:v1 -->

**CodeRabbit**
- Contrastar la ficha con Investigación 2.
- Verificar las siete observaciones de su revisión anterior.
- Identificar requisitos mal interpretados.
- Detectar contradicciones matemáticas.
- Señalar parámetros sin fundamento documental.
- Comprobar dependencias con C1 y CR-01.
- Entregar un informe independiente, con evidencias y referencias.

**Cris**
- Auditar la revisión de CodeRabbit.
- Contrastar los cambios propuestos.
- Verificar que no se hayan introducido requisitos inventados.
- Revisar coherencia entre ramas y dominios.
- Emitir un dictamen documental.

**Usuario**
- Conservar la autoridad final sobre la aprobación.
- Autorizar o rechazar la versión consolidada.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:9bc52566d5e2216725874a83ac7c865ade3abfe7d0fe872f5c891207e014d945 -->

### 17.3 Restricciones vigentes

<!-- /coderabbit-ai-generated:v1 -->

La aprobación documental, cuando ocurra, no autorizará
automáticamente:

- Implementación.
- Modificación del motor principal.
- Ejecución de pruebas sintéticas.
- Ejecución de pruebas de estrés.
- Procesamiento de audio real.
- Ejecución de MVSEP.
- Ejecución de C7.
- Integración definitiva.
- Publicación en la rama principal.

Cada etapa requerirá su autorización correspondiente.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:ef034bd9e8a742f6d8c4c5c2a054aeb3df3a8e737a7b542c898a2957975acb2b -->

### 17.4 Dictamen pendiente

<!-- /coderabbit-ai-generated:v1 -->

Estado de diseño: PENDIENTE DE REVISIÓN.

Estado de implementación: NOT_EXECUTED.

Estado de pruebas sintéticas: NOT_EXECUTED.

Estado de pruebas de estrés: NOT_EXECUTED.

Estado de pruebas con audio real: NOT_EXECUTED.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:f1d2d4e98487e8d25a4653e6bbd26d46d73fe510036783599139cb10bcb6d55f -->

Estado de evaluación perceptual: NOT_EXECUTED.

Descarga de modelos o archivos, MVSEP, C7 y ejecución de código del proyecto: NOT_EXECUTED.

<!-- /coderabbit-ai-generated:v1 -->

Estado de aprobación del usuario: PENDIENTE.

---

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:6402b5b644ae4daff92bf523f1f6ffc8103e3c1048e58cb5332f77faadd899ab -->

**<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:79186aa34744ac3662de67391a625a4c17a7241b1b4bdae3cafd51042fac638f -->

Fin de C2 v0.4

<!-- /coderabbit-ai-generated:v1 --> — Ficha Operativa del Consenso 2.**

<!-- /coderabbit-ai-generated:v1 -->

Documento de trabajo. No constituye autorización de
implementación ni de ejecución.