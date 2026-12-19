<!-- coderabbit-ai-generated:v1 -->

# Corrección controlada F-02 / F-03 / F-04

Base y padre directo: `e90a6815d6eb7fc316b9dbca496fdab6aaba4ce3`. Rama: `coderabbit/c456-f02-f04/a1252bd4`. La base incorpora la [auditoría Arena de F-01](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/e90a6815d6eb7fc316b9dbca496fdab6aaba4ce3/auditorias/integracion_c1_c6/AUDITORIA_ARENA_F01_C456.md); los tres pendientes proceden de la [auditoría del candidato](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/1fc5b344592cdb0df141b4549c49fabc7d78f06d/auditorias/integracion_c1_c6/AUDITORIA_ARENA_CANDIDATO_C456_4F6B69D7.md).

| Hallazgo | Cambio | Evidencia |
| --- | --- | --- |
| F-02 | C5 recibe el descriptor verificado del directorio. Las aperturas y los nombres temporales se anclan al descriptor; los escritores existentes usan una vista del staging mediante `/proc/self/fd`. La promoción usa `renameat2(RENAME_NOREPLACE)`, relativa al descriptor, para los WAV y para el JSON de fallo. Se verifica la identidad del directorio y del staging antes de la promoción. La limpieza solo elimina el staging propio sobre el descriptor original. | Publicación normal, destino ocupado intacto, cambio del padre durante la escritura, mecanismo requerido no disponible, aborto sin WAV parciales, limpieza e identidad binaria nominal. |
| F-03 | Antes de crear staging se valida el manifiesto, la estructura de configuración común, el registro externo y el Mix. El registro leído se reutiliza en la admisión. Un error inicial devuelve `BLOCKED` con etapa, causa, motivo y `processing=NOT_EXECUTED`. Si es seguro, se publica solo `<destino>.failure.json` completo y sin reemplazo. Si el intento de guardar el diagnóstico falla, se añade `diagnostic_write_error` al resultado en memoria. Un destino rechazado de entrada conserva su excepción y explica que no se escribió el diagnóstico. Los errores por rama conservan sus estados nativos, incluida la diferencia entre un rechazo previo y un fallo de procesamiento o exportación. | Manifiesto o registro inexistente, configuración inválida, fallos de lectura en configuración y registro, colisión del diagnóstico y preservación del archivo anterior. Ninguno entra en DSP ni crea staging para WAV. |
| F-04 | El renderizador C4 comprueba rama, configuración, IDs únicos y no vacíos, cantidad de guías, frecuencia de muestreo, Mix y guías flotantes estéreo de geometría idéntica y finita. El prior sigue validándose antes de STFT. La acreditación documental permanece en los llamadores. | Render directo válido sobre un expediente artificial, muestras verificadas en WAV, y entradas inválidas rechazadas sin llamadas a STFT ni exportación. |

No se alteraron el argumento ni la decisión de F-01, la admisión sintética de C5, los motores C1–C3, H3, las fórmulas o el certificador. La validación local por rama se conserva para no impedir una salida independiente que sí sea válida. La llamada C5 directa aplica también el requisito de destino privado y separado de las entradas. Si faltan descriptores, procfs o garantías de no reemplazo, la ruta no recurre a publicación por rutas absolutas. La visibilidad del resultado es atómica bajo la syscall verificada; no se afirma durabilidad frente a pérdida de energía, limpieza tras SIGKILL ni aislamiento frente a procesos hostiles del mismo UID.

## Reproducción y resultados

Ubuntu 26.04.1, Linux x86_64, CPython 3.14.4, NumPy 2.5.5, SoundFile 0.14.0/libsndfile 1.2.2 y gmpy2 2.2.2. Se usaron exclusivamente expedientes artificiales.

```sh
python3 -m venv /tmp/f02-f04
/tmp/f02-f04/bin/pip install -r experimentos/consenso_4/requirements.txt -r experimentos/consenso_5/requirements-pruebas-certificacion.txt
PYTHON=/tmp/f02-f04/bin/python bash auditorias/integracion_c1_c6/c456_f02_f04/validar.sh
sha256sum -c auditorias/integracion_c1_c6/c456_f02_f04/SHA256SUMS
```

- [Primer pase](ejecucion-inicial.log): 5 PASS y 1 FAIL; las regresiones no se iniciaron. El fixture positivo C4 usaba una señal constante que no cumplía la guarda existente de proyección. Se sustituyó solo el fixture, sin cambiar la guarda ni la expectativa.
- [Pase definitivo](ejecucion.log): 6 pruebas nuevas y 11 regresiones focalizadas PASS; 0 FAIL y 0 pruebas bloqueadas en la selección. Los `BLOCKED` de producto y los resultados `PASS_LIMITED` sintéticos son estados esperados, distintos del resultado de la prueba.
- **NOT_EXECUTED:** campañas completas, Android/Termux, audio real, MVSEP y C7.

El [manifiesto SHA-256](SHA256SUMS) inventaría el código de publicación y sus llamadores, las pruebas, el comando y las evidencias. Los tres hallazgos quedan pendientes de auditoría independiente de Arena y aceptación de Cris. Esta selección no representa una validación completa de C1–C6.