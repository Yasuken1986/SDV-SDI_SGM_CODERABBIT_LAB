<!-- coderabbit-ai-generated:v1 -->

# Adenda C6-H3 v0.1.2 — restauración de la cardinalidad global

La v0.1.1 admitía K global de 1 o 2, en contradicción con [Investigación 6 §2.1](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_6_Consensos_Hibridos.md#L135). La corrección restaura K≥3 y rechaza K=0, 1 o 2 mediante ValueError. Para K=1, el modelo único directo es una alternativa conceptual y queda fuera de H3.

K es el número global de guías de una rama. El soporte efectivo es el número de pesos positivos tras la proyección DES en cada celda. Según [§3.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_6_Consensos_Hibridos.md#L255), con K válido los soportes de uno o dos siguen usando media ponderada incluso bajo `huber_within_des`. Huber se admite con soporte ≥3 cuando el modo y el dominio lo permiten; `linear_within_des` siempre usa la media. El núcleo es idéntico byte a byte al de v0.1: frente a v0.1.1 cambian solo el mínimo global y el mensaje asociado.

## Trazabilidad y pruebas

Base y padre directo: `10d85e28b2f7e857354098b4029baab6e4ee0267`. Rama: `coderabbit/c6-h3-v0-1-2/a1252bd4`.

- **Campaña v0.1.2:** 2 PASS focalizados (rechazo K=0/1/2 y admisión K=3/4) y 13 PASS de regresión en una ejecución separada. En ambos pases finales, 0 FAIL, 0 BLOCKED y 0 casos seleccionados sin ejecutar. La suite de regresión se restauró byte a byte desde v0.1 y comprueba, entre otros casos, la media con soporte uno o dos sin invocar Huber, y Huber con soporte tres.
- El primer pase focalizado, conservado en el [log correctivo](ejecucion_v0_1_2.log), falló para K=3 por un ULP entre la media calculada y la expectativa exacta de la fixture inicial. Se emplearon máscaras constantes en la fixture de admisión, conservando la comparación exacta, el núcleo y el orden numérico.
- **Historial:** [v0.1](INFORME.md) obtuvo 13 PASS en su pase final; [v0.1.1](ADENDA_V0_1_1.md), 4 PASS focalizados y 13 de regresión. Son campañas anteriores, no se contabilizan como ejecuciones de v0.1.2.

Los comandos exactos figuran en el log. Entorno: Ubuntu 26.04.1, Python 3.14.4 y NumPy 2.5.5. Desde la raíz, `sha256sum -c auditorias/validacion_c6_h3/SHA256SUMS` verifica los artefactos del [manifiesto](SHA256SUMS).

## Límites

Pruebas sintéticas sobre máscaras reales; sin ampliación de representaciones o topologías. No se ejecutaron audio real, modelos externos ni MVSEP. La integración y la evaluación perceptual siguen pendientes. **C7: NOT_EXECUTED.** Entrega para auditoría independiente de Cris.
