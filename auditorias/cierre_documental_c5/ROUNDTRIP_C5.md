<!-- coderabbit-ai-generated:v1 -->

# C5 · Roundtrip ratificado para log_ratio_geom

Complemento de [§1 y §4 del perfil](ADENDA_PERFIL_SINTESIS_C5_LOG_RATIO_GEOM.md) sobre la base `195663f0e88352b46967ed071c8c537cdf6123e4`. Sustituye exclusivamente la reserva sobre la regla de reconstrucción del Mix. Autorización de Cris comunicada por el propietario para síntesis sintética.

Antes de certificar la primera celda, para cada rama y cada canal L/R de su rejilla, verificar NOLA en todas las muestras conservadas, cobertura completa y compatibilidad de análisis y síntesis. Calcular X = STFT(x) y x_rt = iSTFT(X) sin modificar X. Exigir exactamente N muestras finitas. Para x no nulo:

**ε_rt = ‖x − x_rt‖₂ / ‖x‖₂ ≤ 10⁻¹⁰**, adimensional, temporal, binary64, inclusivo.

Si x consta exclusivamente de ceros, exigir ceros exactos en x_rt; error relativo nulo en JSON (`null`, sin cociente). No corregir amplitud, fase, desplazamiento ni alineación. Las normas se escalan internamente por potencias de dos y se combinan mediante mantisas y exponentes; esto no altera las señales. El contrato no exige COLA a WOLA normalizada.

En este piloto: `roundtrip_check=relative_l2_1e-10`, rFFT unilateral sin escala de ida, inversa con 1/N_FFT, misma ventana periódica Hann o raíz de Hann en ambos sentidos, relleno de ceros ⌊N_FFT/2⌋ por lado y extensión derecha hasta completar el último salto. Sumar solapamientos, dividir por la suma local de cuadrados y conservar el intervalo original. Fallo: `stft_roundtrip_failed`, rama, canal, parámetros, error si medible, tolerancia, submotivo y aborto conjunto sin WAV.

Para la retirada modificada Ŝ, medir aparte ‖STFT(iSTFT(Ŝ))−Ŝ‖F/‖Ŝ‖F si su norma supera estrictamente `stft_global_norm_floor`: `delta_stft_status=evaluated`. Si no, `delta_stft=null` y `below_norm_floor`. No asignar umbral ni usar esta métrica para rechazar por inconsistencia. La salida es Mix original menos la retirada reconstruida en tiempo. Se mantienen los límites y el certificador previos. C7: `NOT_EXECUTED`.
