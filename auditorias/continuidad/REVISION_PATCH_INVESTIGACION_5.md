<!-- coderabbit-ai-generated:v1 -->

# Investigación 5: revisión del parche recuperado

## Dictamen

El adjunto contiene una **propuesta documental compatible con la base declarada**. Cubre H5-C01, H5-C02 y H5-C03 como especificación matemática. Las correcciones no están en las dos ramas publicadas examinadas. El parche no toca código, por lo que esta inspección no acredita implementación ni cierre experimental.

## Identificación y compatibilidad

- **Archivo inspeccionado:** `correccion_investigacion_5.txt` (27 843 bytes), SHA-256 `1035feaf0a995d3b35ce7af3322ee44cd63dd436637b4b7002bd3c6b5b0e2f33`. Es un parche de correo Git. Su cabecera atribuye el commit `6c9f2c2215fa08e4fc30b84efdf901f6d8be948e`, con asunto «Precisar estabilizadores, fase y votos extremos de Investigación 5». La cabecera identifica la copia; no autentica el commit ni demuestra que esté publicado.
- **Base declarada:** [`1024c6e369a5c6fb9c3d6bbc093b39778a0e2ce8`](https://github.com/Yasuken1986/G-mini_v2/commit/1024c6e369a5c6fb9c3d6bbc093b39778a0e2ce8). El blob del documento es `179cf91d83d28c7cbcc02b3ea4504a1853b585e9`, que coincide con el prefijo de entrada del diff.
- **Método:** cotejo byte a byte de las líneas de contexto y retirada de los nueve bloques contra la base, en sus posiciones declaradas. Se verificaron rangos y recuentos (16 inserciones, 13 eliminaciones). El cálculo incremental del hash Git de la salida teórica dio `d24cc8803d9629381f50bafdd34b64987876df3a`, consistente con el prefijo de salida `d24cc88`. No se escribió ese documento ni se ejecutó `git apply`.
- **Versión publicada:** [`main` en `9025a4e`](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_5_Fusiones_Especificas_para_Audio.md) y `New-ChatGpt` en `b8f5d62f8ba2de54a99f16566e4f0a4ea222fcb3` tienen el mismo blob, `e8b980876da75219483dbdcd64af3915a42046a5`. Respecto de la base cambian solo las líneas 6, 350 y 381, relativas al cierre documental. Los nueve bloques anteriores al cambio coinciden de forma única incluso en el documento publicado. Por tanto, las correcciones se pueden recuperar preservando las declaraciones de aprobación. Esto amplía el [informe anterior](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/97280b43171c1e4611bedd0003499a388f244a74/auditorias/continuidad/INFORME_INVESTIGACIONES_3_Y_5.md): ahora hay evidencia directa del diff, no del objeto commit.

## Alcance del cambio

Único archivo: `public/investigaciones/Investigacion_5_Fusiones_Especificas_para_Audio.md`. No hay funciones, configuraciones ejecutables ni pruebas modificadas. El diff altera las definiciones de fase, voto binario y ratios (§1.2), la cardinalidad (§2.1), las consideraciones numéricas (§4), el esquema conceptual de parámetros y diagnóstico (§6.2–6.3), y el inventario de pisos sin calibrar (§8.2).

| Hallazgo | Evidencia en el adjunto | Evaluación documental |
|---|---|---|
| **H5-C01. Estabilizador del ratio complejo** | Líneas 47–53, 77, 86, 102 y 121. Separa `den_eps_amp` para denominadores en amplitud y `den_eps_power` para `R = S·conj(X)/(|X|² + den_eps_power)`. Comprueba la energía antes del cociente. | **Corrección recuperable.** Con S y X en la misma escala STFT, el numerador y el denominador complejo tienen unidades de amplitud al cuadrado; el ratio es adimensional. Se mantiene la distinción respecto al piso de energía que decide si se evalúa el cociente. |
| **H5-C02. Fase del Mix con baja energía** | Líneas 23, 93, 103 y 112. Sobre el piso se usa `angle(X)`; en el piso o por debajo se elige, según configuración, coeficiente de retirada cero o suma compleja ponderada sin reescalar. Se registra la decisión por rama y canal. | **Corrección recuperable para la condición definida.** El umbral incluye la igualdad y el modo fija la salida sin extraer fase. Coeficiente cero deja el Mix intacto en la resta; el otro modo retira el fasor combinado. Un umbral de energía no garantiza que la fase del Mix aproxime la de la fuente. |
| **H5-C03. Votación binaria** | Líneas 32–37 y 62. Define el conjunto activo con pesos positivos y total unitario, ignora pesos nulos y mantiene la comparación inclusiva. | **Corrección recuperable en aritmética exacta.** Para `τ=1`, cualquier cero activo reduce la suma por debajo de 1; para `0 < τ ≤ mínimo peso activo`, basta un solo 1 activo. Para `τ=0.5`, con pesos `[0.5,0.25,0.25]` y votos `[1,0,0]` la suma es 0.5 y devuelve 1, aun con tres modelos activos. |

## Riesgos y cuestiones pendientes

1. **Comparación en coma flotante.** Las equivalencias del voto son exactas bajo las hipótesis escritas. Con pesos normalizados en punto flotante, un AND unánime puede quedar por debajo de 1 por redondeo; un peso positivo muy pequeño también puede desaparecer de la suma. Definir cómo detectar AND/OR por lógica sobre votos activos y qué política numérica rige la comparación general, sin convertir silenciosamente `≥` en `>`.
2. **Contrato de los parámetros.** La separación reemplaza la clave única anterior; no hay migración especificada. Si existe un consumidor posterior del esquema, comprobar compatibilidad y pedir valores independientes en sus unidades. No inferir automáticamente el piso de potencia a partir de un valor de amplitud.
3. **Entradas no finitas y diagnóstico.** El nuevo fallback define qué hacer con energía finita en el piso o por debajo, pero no una política explícita para NaN o infinito. Definir rechazo o tratamiento diferenciado y precisar si `mix_phase_unreliable_fallback_bins` es un contador, un mapa por modo y motivo, o un registro de celdas. Revisar también la tabla de §4.1: conserva una descripción de fase tendiendo a cero como condición crítica; el ángulo cero es válido y lo que se degrada es la referencia cuando el módulo tiende a cero.
4. **Inconsistencias preexistentes de ratios.** §1.2 conserva la igualdad entre la exponencial del promedio logarítmico con pisos `max` y el producto de ratios, aunque el ratio de magnitud anterior usa denominador aditivo. La igualdad vale para ratios definidos con los mismos pisos. §7.1 aún habla genéricamente de divergencia al tender el Mix a cero: con el estabilizador complejo fijo y positivo y S acotada, R tiende a cero; pueden existir ganancias altas en celdas cercanas. §2.1 sigue englobando ratios y log-ratios entre familias lineales. Son cuestiones separadas de la coherencia dimensional corregida.

## Recuperación propuesta

Conservar las tres correcciones como candidata documental; aclarar las reglas numéricas de voto, el tratamiento de entradas no finitas y el esquema de trazabilidad antes de usar el texto como contrato de implementación. En una integración autorizada, preservar el cierre documental publicado y resolver las inconsistencias textuales indicadas. Quedan pendientes la implementación, la validación con código real y la calibración. No se ejecutó audio ni se hicieron commits o escrituras en GitHub.
