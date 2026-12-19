<!-- coderabbit-ai-generated:v1 -->

# Publicación del informe de fallo C5 con renameat2

- Rama: `coderabbit/c5-failure-renameat2/a1252bd4`.
- Padre directo: `440fd829aa7d042d3de3df5d048a8b24c6631f04` (árbol `1a07e057d1ac53b50cd585980d0fd63b1d02a7af`).
- [Sonda aislada previa](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/651120af76a7bcc64f8a9542b9ad80a22ed03007): PASS en Poco X6 Pro 2311DRK48G, Android 16/API 36, AArch64, Python 3.14.6, según el resultado comunicado por Will. No es una ejecución de este candidato.

## Cambio y límites

`link_report()` llama al publicador existente `_publish()` y devuelve `renameat2`. Se eliminan las rutas `os.link()` y `linkat()`. Se conserva el rechazo de NUL y un símbolo ausente se registra como ENOSYS. Si el destino existe, se propaga el EEXIST de la syscall. El éxito consume el nombre original; el fallo de syscall no promueve el temporal y el contexto se encarga de limpiarlo. El informe se serializa como JSON sin NaN, se cierra y se relee verificando el contenido exacto antes de publicarlo. Los errores de publicación se devuelven en `diagnostic_write_error`.

Solo se modifica el publicador del informe y sus pruebas. `_publish()` y el flujo de publicación dual WAV no cambian. En la regresión de síntesis, la inyección de fallo se aplica solo al directorio de WAV para que el informe pase por la syscall real. El diagnóstico de la rama anterior fija otro candidato y comprueba semántica de hardlink; no debe usarse para certificar este cambio.

## Validación

Ubuntu 26.04.1, Linux x86_64, Python 3.14.4. Desde la raíz del candidato, con NumPy, SoundFile y gmpy2 instalados:

```sh
PYTHONPATH=.:experimentos/consenso_1:experimentos/consenso_1/tests:experimentos/integracion_c1_c6/tests python -B -s -m unittest -v experimentos.consenso_5.tests.test_link_report experimentos.consenso_5.tests.test_sintesis experimentos.consenso_5.tests.test_alcance_sintetico
```

- [Primera corrida](linux-inicial.log): 30 pruebas, un fallo causado por una inyección que interceptaba también la publicación del JSON.
- [Corrida final](linux.log): 30/30 PASS. Syscall real para destino nuevo, archivo vacío, ocupado y symlink; identidad, tamaño y SHA-256, consumo del origen, conservación del origen ante colisión y regresiones de síntesis y alcance. Fallos simulados para EACCES, símbolo ausente y escritura incompleta, con comprobación de limpieza y registro del error.
- **Implementación en Android/Termux: NOT_EXECUTED.** Tras revisión de Cris, ejecutar solo el módulo `experimentos.consenso_5.tests.test_link_report` con el mismo `PYTHONPATH` y `TMPDIR` apuntando a una carpeta privada 0700 bajo HOME. La sonda anterior no acredita la implementación.
- Integración completa C4/C5/C6, audio real, MVSEP y C7: NOT_EXECUTED.

## Archivos y huellas

Código: `experimentos/consenso_5/sintesis.py`. Pruebas: `experimentos/consenso_5/tests/test_link_report.py` y `experimentos/consenso_5/tests/test_sintesis.py`. El resto de archivos del commit pertenecen exclusivamente a este informe y sus evidencias. Desde la raíz: `sha256sum -c auditorias/integracion_c1_c6/c5_failure_renameat2/SHA256SUMS`.
