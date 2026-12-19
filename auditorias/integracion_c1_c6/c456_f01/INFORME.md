<!-- coderabbit-ai-generated:v1 -->

# C456 — F-01: barrera de autorización de ejecución

## Referencias y alcance

- [Auditoría Arena, §5.2 y §8](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/1fc5b344592cdb0df141b4549c49fabc7d78f06d/auditorias/integracion_c1_c6/AUDITORIA_ARENA_CANDIDATO_C456_4F6B69D7.md): registrar la procedencia mediante `reviewed_real` no autorizaba por sí solo una ejecución, pero la interfaz anterior no exigía una decisión separada.
- Base y padre directo: `86945532ad4a21b4ab71dcb20918f2087c0e0f32`; candidato auditado: `4f6b69d726342af25b43a6e0e6af88b60b71cab7`. Entre ambos solo se añadió el informe de publicación.
- Rama de entrega: `coderabbit/c456-f01-authorization/a1252bd4`.

## Contrato de la barrera

`run_reviewed()` exige el argumento de solo palabra clave `owner_authorization=ReviewedAuthorization.OWNER_APPROVED_THIS_RUN` para superar la barrera. La comprobación es por identidad del miembro del enum. Una cadena con el mismo texto, un booleano, un número o un objeto JSON no cuentan. La API no deriva esta decisión del manifiesto, de la configuración, del registro de procedencia, de variables de entorno ni de llamadas anteriores.

| Argumento de ejecución | Resultado de la barrera | Diagnóstico |
| --- | --- | --- |
| Omitido o `None` | `BLOCKED` | `owner_authorization_required`; `presented=false`, `mode=null` |
| Otro valor | `BLOCKED` | `invalid_owner_authorization`; `presented=true`, `mode=null` |
| Miembro exacto del enum | Continúa hacia validación y admisión | `presented=true`, `mode="explicit_operator_confirmation"` en los informes que se generan |

El rechazo se devuelve como informe en memoria con `stage="authorization"`, `processing="NOT_EXECUTED"` y sin ramas. Ocurre antes de abrir o resolver entradas y antes de crear staging, ejecutar STFT, procesar canales o exportar WAV. No se materializa un informe en un destino de ejecución que nunca se abrió. Las ejecuciones admitidas añaden el campo `authorization` al informe existente, sin guardar el valor recibido, secretos o credenciales. Se preservan las huellas de entrada y salida.

La confirmación solo supera esta barrera: sigue siendo necesario `admission_mode="reviewed_real"` y cumplir la admisión documental. C6 aún exige `variant="h3"`. C5 sigue en la ruta sintética existente y no se habilita para audio real. El mecanismo verifica la opción explícita del llamador por invocación; no autentica a Will, no acredita consentimiento fuera de la API ni impide que código con acceso al proceso proporcione deliberadamente ese miembro. La activación operativa sigue fuera de este encargo.

## Validación focalizada

Ubuntu 26.04.1 x86_64, Linux 6.18.67/glibc 2.43, CPython 3.14.4, NumPy 2.5.5, SoundFile 0.14.0/libsndfile 1.2.2 y gmpy2 2.2.2. Fixtures WAV generados de forma artificial, en directorios temporales privados. Sin servicios externos.

```sh
python3 -m venv /tmp/c456-f01-venv
/tmp/c456-f01-venv/bin/python -m pip install -r experimentos/consenso_5/requirements-certificacion.txt
/tmp/c456-f01-venv/bin/python -m pip install -r experimentos/consenso_5/requirements-pruebas-certificacion.txt
/tmp/c456-f01-venv/bin/python -m pip install -r experimentos/consenso_4/requirements.txt
PYTHON=/tmp/c456-f01-venv/bin/python bash auditorias/integracion_c1_c6/c456_f01/validar.sh
sha256sum -c auditorias/integracion_c1_c6/c456_f01/SHA256SUMS
```

- **4 nuevas, PASS:** expediente C4 verificado y llamadas revisadas C4/C6 bloqueadas sin autorización; valores inválidos no se convierten ni registran; declaraciones en manifiesto, configuración o registro no autorizan; la autorización válida solo rige esa llamada y no reemplaza la admisión. Se verificaron estado, modalidad, ausencia de llamada al procesamiento/publicación, ausencia de temporales, igualdad del informe en memoria y en disco al publicar, y las huellas de las entradas.
- **12 regresiones, PASS:** rutas revisadas C4/C6 sobre fixtures artificiales, variante H3, aislamiento, rechazo documental, fallos parciales y publicación; despacho sintético focalizado C1–C6, incluida certificación C5 y colisión sin sobrescritura. Véase [el registro completo](ejecucion.log).
- **0 FAIL / 0 BLOCKED** como resultados de la selección ejecutada. El estado de producto `BLOCKED` fue afirmado por los casos negativos esperados.
- **NOT_EXECUTED:** campañas históricas completas, audio real, MVSEP, Android/Termux, C7 e integración productiva.

## Inventario

- Modificado: `experimentos/integracion_c1_c6/revisados.py`.
- Modificado: `experimentos/integracion_c1_c6/tests/test_cierre_c456.py` (pruebas nuevas y opt-in explícito en fixtures de las pruebas revisadas anteriores).
- Añadidos: este informe, [script reproducible](validar.sh), [registro](ejecucion.log) y [manifiesto SHA‑256](SHA256SUMS), todos en esta carpeta.

La evidencia cubre el defecto F-01 en el punto de entrada auditado. No se modificaron los motores C1–C6, las fórmulas, el certificador C5, H3, ni F-02 a F-04. La decisión operativa sigue pendiente de auditoría y autorización independiente.