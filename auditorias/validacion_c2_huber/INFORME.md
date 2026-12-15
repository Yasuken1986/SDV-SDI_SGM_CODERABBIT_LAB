<!-- coderabbit-ai-generated:v1 -->

# C2 — Huber IRLS v0.1

Base C2: `40812c98f4d8c80811e1b70055df55ce34211424`. Infraestructura C1: `79f34b493458bf3ec9ab15f7e421a5b66add867c`. Se conserva el perfil Core-5, la mediana anterior y el contrato de admisión, reconstrucción y exportación. Referencias: [Investigación 2, §§3 y 6](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_2_Consensos_Robustos.md), Documento Maestro v2.0 y parámetros del encargo. No se modificaron C1, Core-5 ni la ficha v0.4.

## Activación y diagnóstico

En la configuración de cada rama, conservar `fusion_domain: "mask_stft"`, `mask_extraction_mode: "projected_real"`, `epsilon` y `stft_params` del [motor base](../validacion_c2_motor/INFORME.md). Elegir `robust_method: "huber_irls"` y declarar `sigma_min` numérico, finito y estrictamente positivo, en unidades de máscara. No hay valor por defecto ni acoplamiento L/R. La CLI de C2 y el formato de manifiestos siguen siendo los mismos.

Por bin y canal, se extraen y recortan las cinco máscaras proyectadas, se inicia en la mediana y se fija la escala a \(\max(1.4826\,\mathrm{MAD},\sigma_{\min})\). IRLS usa prior uniforme 1/5, delta 1.345, hasta 10 actualizaciones, tolerancia estricta < 1e-5 y denominador mínimo 1e-12. La máscara final se limita a [0,1] y se aplica su complemento a la STFT del Mix Original. Para comparar objetivos se usa un reescalado positivo que preserva el orden. Cuando sigma ≥ 1, las distancias máximas son 1 y ambas pérdidas quedan en el régimen cuadrático; se puede comparar el error cuadrático sin dividir por una escala grande. El piso es paramétrico: atenuar un valor extremo no lo convierte en error acústico.

`report.json` registra parámetros y contadores por canal. `bins` incluye todos los bins procesados de las tramas con padding. `mad_zero` y `sigma_floor_applied` son diagnósticos de escala, no estados de salida. Los cuatro estados disjuntos por bin son `converged`, `irls_fallback_zero_weight` (denominador no finito o inferior al mínimo), `irls_fallback_non_finite` (candidato no finito) e `irls_non_converged` (se agotó el presupuesto). Los dos primeros fallbacks vuelven a la mediana; en no convergencia se conserva el candidato solo si mejora estrictamente el objetivo, y se cuenta en `non_converged_kept_candidate`. Ningún fallback cuenta como convergencia.

## Ejecución sintética

Con el archivo de [dependencias fijadas de C1](../validacion_c1/requirements-ejecucion.txt), desde la raíz:

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s experimentos/consenso_2/tests -v
```

Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. [Log completo de la ejecución final](ejecucion.log): **17 PASS, 0 FAIL, 0 BLOCKED y 0 NOT_EXECUTED entre los métodos de prueba seleccionados**, con subcasos. Incluye 10 regresiones de mediana y 7 pruebas nuevas de Huber.

- El oráculo unitario resuelve por bisección la raíz de la derivada de Huber; se comprobó el peso positivo del extremo, MAD cero, sensibilidad a dos pisos, límites de máscara y rechazo de pisos inválidos.
- Se inyectaron denominadores y candidatos inválidos para comprobar las defensas deterministas. Un presupuesto de una iteración en la prueba comprueba candidato mejor, candidato peor y empate; las constantes del motor no cambian.
- La integración construye máscaras espectralmente distintas con señales generadas, calcula una DFT completa independiente y aplica un oráculo IRLS escalar por bin. Se cotejaron el complemento, la reconstrucción y las muestras WAV exportadas, la geometría, los diagnósticos de round-trip y la separación de ramas y canales. Un fallo NOLA dejó SDV bloqueada y SDI intacta.
- Una comprobación intermedia falló al exigir igual SHA de contenedor FLOAT entre dos corridas. Se ajustó la prueba a verificar cada hash contra su propio WAV y exigir igualdad exacta de muestras y del resto del informe: la marca temporal del contenedor puede diferir.

Los `BLOCKED` esperados son resultados del motor verificados por pruebas que pasan. `PASS_LIMITED` significa que concluyó el flujo local, no acreditación perceptual. Audio real, evaluación auditiva, descarga o ejecución de modelos, MVSEP y C7: **NOT_EXECUTED**. Sin integración al repositorio principal; pendiente de auditoría independiente.
