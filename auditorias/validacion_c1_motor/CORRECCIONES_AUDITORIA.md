<!-- coderabbit-ai-generated:v1 -->

# C1 — Correcciones de la auditoría independiente

Base: [7f93b31844fd06a164204491505f0766da148ad8](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/7f93b31844fd06a164204491505f0766da148ad8), rama aislada `coderabbit/respond-spanish-greeting/a1252bd4`. Este informe complementa el [informe de la base](INFORME.md) y conserva su resultado de 17 pruebas.

## Admisión de Core-4

`core4_config_valid()` exige igualdad entre el conjunto de claves recibido y el aplicable al modelo. Los valores aprobados siguen siendo los de la base y de la [ficha C1 V2, §6.1](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/ac28b869d5073002f5844c9d750c41978658299b/auditorias/continuidad/FICHA_CONSOLIDADA_C1_V2.md#L77-L84):

| Modelo | `mvsep_sep_type` | `add_opt1` | `add_opt2` | `add_opt3` |
| --- | --- | --- | --- | --- |
| BS Roformer | 40 | 171 | 2 | 0 |
| MelBand Roformer | 48 | 11 o 4 | 2 | Ausente |
| BS PolarFormer | 123 | 163 | 2 | Ausente |
| Sub Roformer | 146 | 189 | Ausente | Ausente |

`mvsep_sep_type` sigue siendo un entero JSON. Las opciones conservan la compatibilidad de la base con enteros o cadenas decimales exactas; no se convierten en el manifiesto ni en el cotejo de procedencia. Se rechazan booleanos y números de coma flotante. La configuración debe ser completa: por ejemplo, `add_opt2` es válido en algunos modelos y causa bloqueo para Sub Roformer. El esquema local de procedencia no incluye parámetros de transporte como `output_format`; estos no se añaden al conjunto admitido. No se cambiaron los modelos, variantes, fórmulas o parámetros de transformación.

## Verificación sintética

La [salida completa](ejecucion_correcciones.log) registra **22 pruebas PASS**, incluidos los 17 métodos de la base y cinco métodos añadidos, con subcasos:

| Prueba añadida | Resultado |
| --- | --- |
| Conjunto completo por modelo | Los cuatro conjuntos válidos se admitieron; se rechazaron opciones sobrantes, opciones ausentes, valores incorrectos y tipos no admitidos. Los casos de flujo existentes siguieron admitiendo MelBand 11 y 4. |
| Opción ajena en el flujo | Un `add_opt2` no aplicable a Sub Roformer bloqueó la rama del manifiesto; la otra rama finalizó. |
| Vía B: WAV, bordes, canales e informe | La ejecución eligió `projected_real` con la configuración declarada. Comprobó COLA/NOLA, round-trip por canal, padding y recorte a 517 muestras con un último salto incompleto. El WAV PCM_16 conservó SR, estéreo y longitud, y su SHA-256 coincidió con el informe. Las muestras, incluidos los bordes, estuvieron dentro de dos pasos PCM del oráculo para este fixture de stems casi proporcionales. Al perturbar L, cambió L y R quedó idéntico muestra a muestra. |
| Vía B: STFT inválida | Un salto incompatible, NOLA fallida y COLA fallida bloquearon SDI y dejaron SDV aritmética intacta. No hubo WAV ni hash de SDI y el residuo conjunto quedó indefinido. |
| Vía B: fallo de round-trip | Con un límite RMS de prueba de cero, la reconstrucción real excedió el límite, bloqueó SDI y conservó sus métricas en el JSON. SDV conservó las muestras esperadas. El límite operativo no se cambió. |

Reproducción desde la raíz del repositorio, con Python 3.14.4 y el [archivo de dependencias fijadas](../validacion_c1/requirements-ejecucion.txt):

```bash
python3 -m venv .venv-c1
.venv-c1/bin/python -m pip install -r auditorias/validacion_c1/requirements-ejecucion.txt
PYTHONDONTWRITEBYTECODE=1 .venv-c1/bin/python -m unittest discover -s experimentos/consenso_1/tests -v
```

Entorno de la ejecución: Ubuntu 26.04.1, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. Las pruebas generan WAV y expedientes ficticios en directorios temporales; no necesitan red en tiempo de ejecución. Los 34 PASS históricos quedan intactos y corresponden únicamente al motor anterior. Estas verificaciones no demuestran calidad auditiva, alineación acústica de fuentes reales ni procedencia del proveedor.

**Pendiente:** auditoría independiente de Cris. Audio real, MVSEP, descarga de modelos, evaluación auditiva y C7: `NOT_EXECUTED`. Sin integración al repositorio principal ni cambios en C2–C6.
