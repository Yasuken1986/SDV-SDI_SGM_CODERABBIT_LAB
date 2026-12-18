<!-- coderabbit-ai-generated:v1 -->

# C5 — Publicación exclusiva del diagnóstico de aborto en Termux

**Incidencia abierta. Linux: PASS en las comprobaciones funcionales. Poco X6 Pro Android 16/API 36 ARM64: NOT_EXECUTED para esta corrección.** El FAIL anterior de `enlace_informe_c5` por ausencia de `os.link` en Python 3.14.6 procede del usuario.

- Rama: `coderabbit/c5-linkat-termux/a1252bd4`.
- Base y padre directo: `4f6b69d726342af25b43a6e0e6af88b60b71cab7`, árbol `ba985a4480594d78a80a983a97995248a21c5f54`.
- [Candidato corregido](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/440fd829aa7d042d3de3df5d048a8b24c6631f04): `440fd829aa7d042d3de3df5d048a8b24c6631f04`, árbol `1a07e057d1ac53b50cd585980d0fd63b1d02a7af`.
- Solo cambian en el candidato `experimentos/consenso_5/sintesis.py` y `experimentos/consenso_5/tests/test_link_report.py`. El commit posterior incorpora el paquete y sus evidencias para poder fijar el SHA del candidato sin autorreferencia. Diagnóstico anterior: [24a6327](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/tree/24a63277cdcfad250e187f2f282a84d3f71602b3/auditorias/integracion_c1_c6/validacion_android_termux_c456).

## Fundamento y límites

Android 16 r1 declara [linkat en unistd.h](https://android.googlesource.com/platform/bionic/+/refs/tags/android-16.0.0_r1/libc/include/unistd.h), lo [exporta en libc](https://android.googlesource.com/platform/bionic/+/refs/tags/android-16.0.0_r1/libc/libc.map.txt) y lo incluye para todas las arquitecturas en [SYSCALLS.TXT](https://android.googlesource.com/platform/bionic/+/refs/tags/android-16.0.0_r1/libc/SYSCALLS.TXT), incluida ARM64. [AT_FDCWD vale −100](https://android.googlesource.com/platform/bionic/+/refs/tags/android-16.0.0_r1/libc/kernel/uapi/linux/fcntl.h). La ausencia del método Python no prueba ausencia del símbolo C. La visibilidad en el proceso Termux y el permiso efectivo del montaje se deben medir en el equipo.

Según [link(2)/linkat(2)](https://man7.org/linux/man-pages/man2/link.2.html), un nombre existente se rechaza con EEXIST. La operación crea otra referencia al mismo inode; no altera los bytes, aunque sí pueden cambiar el número de enlaces y ctime. El temporal regular se escribe, cierra y relee en una carpeta privada del mismo padre. Una sola operación crea el nombre final sin comprobar antes si está libre. Al limpiar el temporal se conserva el informe publicado. No se garantiza durabilidad ante apagado ni aislamiento frente a procesos hostiles del mismo UID. Solo almacenamiento privado.

`sintesis.link_report` usa os.link cuando está expuesto. Si falta, resuelve linkat en el proceso mediante ctypes con firma explícita, rutas codificadas sin NUL, AT_FDCWD, flags 0 y recuperación inmediata de errno. No hay reintento al fallar una operación disponible. Símbolo ausente (ENOSYS), permisos insuficientes, EXDEV o cualquier otro fallo de enlace dejan el aborto en BLOCKED con diagnostic_write_error en memoria; no se copia ni se escribe directamente en destino. El informe preexistente permanece intacto. La vía de éxito sigue usando renameat2 sin reemplazo. No se alteran certificación, fórmulas, parámetros, barrera sintética ni C1–C3.

## Evidencia reproducible Linux

Ubuntu 26.04.1 x86_64, Python 3.14.4. Desde la raíz del repositorio con las dependencias del [plan](PLAN_VALIDACION_ANDROID_TERMUX_C456.md) y el candidato disponible en Git:

```bash
PYTHONPATH=.:experimentos/consenso_1:experimentos/consenso_1/tests:experimentos/integracion_c1_c6/tests python -B -s -m unittest -v experimentos.consenso_5.tests.test_link_report experimentos.consenso_5.tests.test_sintesis.Campaign.test_repeat_and_consistency experimentos.consenso_5.tests.test_sintesis.Campaign.test_publish_abort_and_no_replace
python -I -B -c 'import os,runpy,sys; del os.link; sys.argv.pop(0); runpy.run_path(sys.argv[0], run_name="__main__")' auditorias/integracion_c1_c6/validacion_android_termux_c456/diagnostico_android_termux_c456.py --repo . --host-check --synthetic
```

- [Registro unitario](pruebas_linux.log): salida 0, seis pruebas nuevas y dos regresiones. Se usa libc real sin os.link para creación y colisión, inode y bytes, JSON completo tras limpieza, ENOENT y NUL. Se simulan símbolo ausente, escritura incompleta y denegación del mecanismo nativo. Se verifican también repetición de la síntesis normal, aborto y destino ocupado.
- [Diagnóstico](diagnostico_linux.json): el proceso padre omite os.link para reproducir la ausencia del atributo; enlace PASS con linkat, EEXIST e identidad. El proceso hijo normal ejecutó ocho casos sintéticos de integración, todos OK. Código global 2, únicamente plataforma BLOCKED. Esta simulación no reproduce Bionic ni las políticas del dispositivo.
- SHA256SUMS cubre el paquete desde esta carpeta. SHA256_CODIGO se verifica con `sha256sum -c auditorias/integracion_c1_c6/validacion_android_termux_c456/SHA256_CODIGO` desde la raíz del checkout de entrega.

## Puerta de cierre

Después de auditoría independiente de Cris, repetir en el Poco el plan adjunto, sin --host-check ni simulación, con el Python nativo que tenga las dependencias verificadas. Conservar JSON, versión y código de retorno de ambas fases. Exigir el commit y árbol anteriores, enlace con linkat si falta os.link, colisión EEXIST y misma identidad, staging limpio y posterior integración completa. Cualquier discrepancia o bloqueo impide el cierre. Sin audio musical, MVSEP ni C7 (NOT_EXECUTED); esta entrega no autoriza uso musical.
