<!-- coderabbit-ai-generated:v1 -->

# C2 — Revisión acotada del piso de escala y la parada IRLS

**Recomendación:** cerrar ambos asuntos para el **uso experimental actual** de Huber y Tukey con máscaras proyectadas Core-5. Mantener los parámetros y no añadir regresiones ahora. No se encontró un defecto material que justifique cambiar los motores. Quedan dos diferencias de borde con I2 por ratificar antes de declarar conformidad literal.

Base revisada: `13b713ab2e8f45ac3688b5d1437e9ff5b221b2c3`. Fuentes: [I2 §§6.2–6.3.A](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md#L250-L272), [Huber](../../experimentos/consenso_2/huber.py), [Tukey](../../experimentos/consenso_2/tukey.py), [integración](../../experimentos/consenso_2/consenso.py) y auditorías sintéticas de [Huber](../validacion_c2_huber/INFORME.md) y [Tukey](../validacion_c2_tukey/INFORME.md).

## Piso de escala

- **Cinco máscaras cero:** mediana y MAD cero; la escala toma `sigma_min`, los residuos son cero y los pesos robustos son uno. La suma ponderada vale 1, el estimador devuelve 0 y el espectro residual conserva ese bin del Mix porque se aplica `1 − máscara`. Si el propio Mix es cero en ese bin, la salida también es cero. `sigma_min` es un piso de dispersión adimensional en unidades de máscara; no detecta ni silencia audio. Tampoco es el `epsilon` de potencia usado en la proyección.
- **Coincidencia total o casi total:** la escala fija es `max(1.4826 × MAD, sigma_min)`. MAD cero también puede darse con tres valores iguales y dos discrepantes; no indica ausencia de señal ni acuerdo completo. Un piso mayor reduce el residuo normalizado y permite que guías discrepantes influyan más; un piso menor puede reforzar la atenuación de Huber o producir pesos cero en Tukey. Con escala efectiva ≥1 ambos métodos se acercan a la media: Huber coincide con ella en máscaras acotadas; Tukey aún puede ponderar de forma distinta.
- **Validación y valor inicial:** cada rama debe declarar un número finito estrictamente positivo; el motor lo valida antes del cálculo. Los agregadores internos presuponen esa validación. No hay valor por defecto. `0.025`, utilizado en las pruebas de integración, puede conservarse como valor experimental explícito; no se ha calibrado ni se recomienda congelarlo para todos los datos.

## Parada, guardas y estabilidad

| Control | Resultado de la revisión |
| --- | --- |
| `MAX_ITERS=10` | Acota el costo. Agotar el presupuesto no certifica convergencia: el candidato finito y acotado solo sustituye a la mediana si mejora estrictamente el objetivo calculado a la misma escala y con los mismos priors; empate o falta de mejora conserva la mediana. |
| `TOL=1e-5` | La parada usa cambio absoluto estrictamente menor al umbral en unidades de máscara. El contador `converged` acredita este criterio, no una solución exacta ni un óptimo global de Tukey. En bins con dispersión menor que la tolerancia puede detenerse tras un paso. No se verificó un error material ni se justifica endurecer la tolerancia. |
| `DEN_EPS=1e-12` | Se puede conservar. Un denominador no finito o inferior al umbral retorna la mediana; un candidato no finito también retorna la mediana. Ninguno cuenta como convergencia. En la primera iteración al menos una de las cinco guías coincide con la mediana y aporta un peso efectivo de 0.2, muy por encima del umbral. |
| Bordes documentales | I2 §6.3.A.2 incluye la igualdad en el fallback (`≤`); los encargos v0.1 y ambos prototipos usan `<`. I2 §6.3.A.3 también incluye el último iterado inválido en `irls_non_converged`; los prototipos clasifican cualquier candidato no finito en su contador específico excluyente. No cambian la salida ante un candidato inválido, pero la diferencia de contabilidad afecta cómo se interpretan los informes. No armonizar estos bordes sin decisión técnica. |

**Comprobación puntual en memoria:** ambos estimadores devolvieron cero exacto en el bin nulo con piso `0.025`. Para `[0, 0.1, 0.2, 0.8, 1] × 1e-5` y piso `2.5e-7`, la MAD es positiva y la escala efectiva es `2.9652e-6`. Ambos detuvieron por tolerancia después del primer paso; un paso de comprobación aún cambió las máscaras en aproximadamente `3.15e-7` (Huber) y `3.98e-7` (Tukey). La parada es correcta bajo el criterio vigente; usar ese contador como certificado de estacionariedad sería una interpretación incorrecta.

## Pruebas estrictamente necesarias

Ninguna prueba nueva para el perfil actual. Las suites existentes cubren MAD cero, sensibilidad al piso, rechazo de valores inválidos, fallbacks, comparación de objetivos y empate. No se repitieron las suites completas. Si se adopta la igualdad de I2 o cambia la semántica de los contadores, añadir solo un caso de denominador exactamente igual al umbral y, si cambia el diagnóstico, un caso de candidato no finito en la última iteración.

No se modificaron motores ni arquitectura. L/R, SDV y SDI conservan su independencia. Audio real, modelos, MVSEP y C7: `NOT_EXECUTED`. La revisión no calibra parámetros ni demuestra calidad acústica.
