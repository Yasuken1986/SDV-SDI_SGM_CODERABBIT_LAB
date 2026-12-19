<!-- coderabbit-ai-generated:v1 -->

# C456 · Cierre documental del preflight F-02 en Termux

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:9e888aac47f4fd9b0374a3f741e9d2f261394a59069117785cdc87a77ca506ff -->

**Resultado: PASS — preflight específico F-02 en Termux.** Will lo ejecutó en su Poco X6 Pro y compartió la salida JSON completa en la conversación, junto con el código de salida.

## Evidencia e identidad

| Campo | Resultado de la ejecución aportado por Will |
| --- | --- |
| Dispositivo y entorno | Poco X6 Pro; Termux; Android 16 según Will; arquitectura `aarch64`; Python `3.14.6`. |
| Valores del script | `android_api: 24`; `kernel: 16`. El valor de `android_api` no se equipara con la versión comercial Android 16. |
| Estado y salida | `status: PASS`; `exit=0`. |
| Siete comprobaciones | `collision: PASS`, `dependencies: PASS`, `descriptor: PASS`, `environment: PASS`, `publish: PASS`, `publisher_cleanup: PASS`, `scratch_cleanup: PASS`. |
| Colisión | `collision_errno: 17` (`EEXIST`); el informe anterior se conservó. |
| Identidad del archivo (`published`) | `device: 65100`; `inode: 2281280`; `size: 40` bytes; `sha256: 1904b7d025a3407f49d9a2bf02d41b1b07460caa737cf3d9e7e023de4458a63c`. |
| Referencias declaradas por el script | `reference_commit: 5633ffbea8ed20a992a0db51ad44d451dea225d9`; `reference_tree: 864b16cc21221a5ce5fe5b966b4b8b4f6024c615`. |

**Verificación estática de CodeRabbit:** cotejó las etapas y los campos con el script y comprobó en Git que el árbol declarado corresponde al commit de referencia. CodeRabbit no ejecutó el preflight ni verificó de forma independiente la ejecución en el dispositivo. El SHA-256 de `published` es el valor aportado por Will para el JSON artificial; el manifiesto de cierre verifica los documentos del expediente.

**Auditoría independiente de Arena:** pendiente para esta evidencia de Termux.

### Trazabilidad documental

<!-- /coderabbit-ai-generated:v1 -->

- Base y padre del registro original: `14a5959b21d74cc253d73fda1d7a982d187e88de`, rama `coderabbit/c456-f02-termux-preflight/a1252bd4`.
- [Paquete ejecutable fijado por las instrucciones](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/tree/f594663f96ffa6c82edf95aee95ebc77691dde72/auditorias/integracion_c1_c6/c456_f02_termux_preflight): `f594663f96ffa6c82edf95aee95ebc77691dde72`.
- [Candidato F-01–F-04](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/5633ffbea8ed20a992a0db51ad44d451dea225d9): `5633ffbea8ed20a992a0db51ad44d451dea225d9`, árbol `864b16cc21221a5ce5fe5b966b4b8b4f6024c615`, rama `coderabbit/c456-f02-f04/a1252bd4`.

El [script](preflight.py) llama a `verify_parent()` y `failure_report()` dentro de un directorio temporal privado de Termux. La evidencia respalda la promoción sin reemplazo de **un JSON artificial** con `renameat2(RENAME_NOREPLACE)`, el rechazo de la colisión y la limpieza en esa configuración. `dependencies: PASS` corresponde a la carga del publicador y su adaptador empaquetados; no verifica las dependencias científicas. El ensayo no cubre la publicación dual WAV, las rutas de síntesis, la sustitución concurrente del directorio en el dispositivo, la durabilidad ante pérdida de energía ni otros dispositivos o montajes.

## Referencia en la matriz de evidencias

La [Matriz Maestra C1–C6 V1.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/0404e77b9ead125915f6d10ce28c6e459e191043/auditorias/integracion_c1_c6/MATRIZ_MAESTRA_INTEGRACION_C1_C6_V1_1.md) está en una línea de historial distinta de la base exigida. Se conserva como referencia general y se enlaza este registro complementario desde el [informe del paquete F-02](INFORME.md). Para futuras actualizaciones de la matriz, la referencia corresponde a la fila C5, como evidencia de publicación del diagnóstico dentro de C456. El PASS del preflight no cambia el `PASS_LIMITED` sintético de C5 ni acredita una suite Termux completa; tampoco resuelve el [issue #2 de `linkat`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/issues/2), que corresponde a otro mecanismo. Los estados de C1–C4 y C6 se conservan; H3 sigue siendo experimental y C7 permanece `NOT_EXECUTED`.

Como antecedente separado, el [informe F-02/F-03/F-04](../c456_f02_f04/INFORME.md) registra **6 pruebas nuevas y 11 regresiones focalizadas PASS en Linux**. Es evidencia del candidato, no una ejecución en Termux. El preflight de Will no volvió a recorrer F-01, F-03 ni F-04.

## Pendientes de C456 y prioridad

| Prioridad | Clasificación | Pendiente y justificación |
| --- | --- | --- |
| Alta | Necesaria antes de integración | Revisar con Cris el expediente del candidato y documentar el dictamen de integración. Usar la evidencia Linux y el preflight de Termux en sus respectivos alcances; el PASS de un publicador no decide la aceptación del conjunto. |
| Alta | Necesaria antes de integración | Si Termux es destino de integración, comprobar en el candidato fijado las dependencias del flujo completo y ejecutar, con autorización separada, una selección sintética C4/C5/C6 que cubra despacho, salidas e informes. Para C5, comprobar en particular la publicación dual WAV anclada al descriptor, las colisiones, la preservación de resultados y la limpieza. El preflight no prueba la ruta WAV ni la vista de staging usada por los escritores. |
| Alta | Necesaria antes de integración | En la revisión de esa ejecución, comprobar que F-01 sigue bloqueando por defecto y que ni el expediente ni el manifiesto pueden conceder autorización; que F-03 devuelve diagnóstico previo al DSP y que F-04 rechaza entradas inválidas antes de STFT. Reutilizar los resultados Linux donde correspondan y comprobar solo las diferencias de entorno o recorrido que queden sin evidencia. |
| Alta | Necesaria antes de validación acústica | Aprobar el contrato de admisión de audio real: autoridad y procedencia de originales, vinculación verificable con el Mix, alineación y polaridad, e invariantes de componentes activos e inactivos. La admisión documental es distinta de la autorización explícita por invocación de F-01, que expresa intención del llamador y no autentica al propietario. |
| Alta | Necesaria antes de validación acústica | Definir un protocolo autorizado para calibrar `num_eps`, `den_eps_amp`, `mix_energy_floor` y `Mmax` de C5 y evaluar medidas y escucha. Ni los parámetros sintéticos ni la identidad binaria de WAV acreditan un resultado perceptual. |
| Baja | Opcional o diferible | Incorporar al expediente el JSON íntegro y confirmar las cadenas de versión cuando Will pueda aportarlas; ampliar la cobertura a otros dispositivos o montajes si se convierten en destinos previstos. Las pruebas de durabilidad o interrupciones extremas requieren un alcance explícito si se quieren ofrecer esas garantías. |
| Alta | No autorizada actualmente | Ejecutar una suite adicional, síntesis, audio real, MVSEP, C7 o integración productiva. Las verificaciones recomendadas arriba son pasos futuros sujetos a decisión y autorización. |

**Estado de esta entrega:** solo se registra evidencia ya aportada y se documentan pendientes. Pruebas adicionales, síntesis, audio real, MVSEP y C7: `NOT_EXECUTED`. No se modificó código ni se fusionaron ramas. C456 no se declara validado acústicamente ni integrado en producción.
