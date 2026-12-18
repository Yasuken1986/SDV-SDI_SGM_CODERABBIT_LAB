<!-- coderabbit-ai-generated:v1 -->

# Cierre operativo C4–C6: candidato y puertas de entrada para la campaña musical

**Repositorio:** `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB` · **Tarea:** `a1252bd4-b70c-407d-9698-299cb64f6bd8`

**Base técnica del parche:** `8e13a4a5b9f2a9de4e9922e72f9d54fac9acf77d` · **Candidato local:** `f492b2bcda1abaeebd072f43a470d01cd3987579`

**Base de publicación del informe:** `f8d296c9dfe76f556a9d294fa0e1068f264adecb`.

El candidato incorpora dos rutas para expedientes con revisión independiente (C4 y C6 H3) y conecta C5 certificado al selector **solo para recetas sintéticas**. Las rutas se ejercitaron exclusivamente con WAV artificiales en Linux. **La campaña conjunta todavía no está lista**: C5 no tiene admisión musical aprobada y C4/C6 aún requieren una prueba focalizada en el dispositivo. C1–C3 conservan su cierre de desarrollo y validación sintética; este informe solo registra los requisitos pendientes de preparación de la campaña.

## Base y evidencia comprobada

- [Contrato común v0.1.1](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/a08d2159d2ce7c3893867e9c59ffd98971eb5577/auditorias/integracion_c1_c6/CONTRATO_COMUN_INTEGRACION_C1_C6_V0_1_1.md), [preparación operativa](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/661082eaea24bbcf1cbbb2f3f7ca1d288e12ab39/auditorias/preparacion_operativa_c1_c6/INFORME.md) y [adenda de arquitectura](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/d07d327dee210e6b9fdf62882fb3cad7ebc2f767/auditorias/integracion_c1_c6/ADENDA_ARQUITECTURA_ADAPTADORES_C1_C6_V0_1_1.md).
- [C4-1B, código](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/19132a9a103cc83daec5c67ce1a066ce33580263/experimentos/consenso_4/consenso.py), [barrera y síntesis C5](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/07ddcc2f628c5876c2b09511ecd8b03730d3dd16/experimentos/consenso_5/sintesis.py), [núcleo C6 H3](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/031bc6896256f902fbc40464a8e8110ae56ba598/experimentos/consenso_6/h3.py) y [evidencia Termux C1 comunicada por Will](INFORME_VALIDACION_SINTETICA_TERMUX_C1_CORE4.md).
- La rama del informe no contiene el árbol de los motores: las bases técnica y documental divergen. Se publica el informe en la rama verificada. El candidato técnico va como parche reproducible para que el publicador autorizado lo verifique sobre su padre exacto en una rama nueva. Sin integrar historiales ni cambiar referencias fuente.

## Brechas y correcciones mínimas

| Método | Brecha comprobada | Conexión y límites |
| --- | --- | --- |
| **C4** | `admit_c4_manifest()` revisa expediente, precondiciones y prior; no genera máscaras ni WAV. La CLI de C4-1B exige un manifiesto sintético. | Se preservan ambos puntos de entrada. La ruta revisada acepta manifiesto `admission_mode=reviewed_real` con Mix y ambas listas, configuración 1B por rama y registro externo elegido por el operador. Verifica bytes y geometría, rol, origen, hashes, identidades únicas y evidencia de alineación/polaridad. Pasa esas mismas muestras en memoria a `render_admitted_branch()`, que conserva STFT, guardas, QP, prior, síntesis y WAV IEEE float binary64 de 1B. K≥3 por rama; una guía inválida bloquea su rama completa, conforme a la admisión revisada previa. `SUCCESS`, `FALLBACK_PRIOR`, `SUSPENDED` y `FAILED` se conservan cuando hay resultado nativo. No se convierte un expediente revisado en piloto sintético cambiando una etiqueta. |
| **C5** | `aggregate_log_ratios` solo produce un agregado intermedio; el selector histórico devuelve `c5_log_aggregate_without_synthesis_contract` para el objetivo WAV. | `run_synthetic("c5", …)` conserva el modo histórico. Con `c5_mode="certified_synthesis"` y las referencias de Mix, guías, revisión externa, configuración y subtipo, delega en `synthesize()`. El sintetizador verifica recetas, incluidas guías inactivas, usa el certificador de `log_ratio_geom`, resta en tiempo desde el Mix y conserva su propia transacción de dos WAV o diagnóstico de fallo. El selector no precrea el destino ni sustituye la transacción. Pendiente: aprobar un contrato separado de **admisión real** que especifique autoridad, vínculo de originales con el Mix, verificación de alineación/polaridad e invariantes de todos los activos e inactivos, sin cambiar `SyntheticCase`, certificar con aproximaciones ni reutilizar parámetros sintéticos como valores operativos. Una prueba focalizada de recursos en el teléfono debe preceder a cualquier promesa de rendimiento por canción. |
| **C6** | El productor `WavPreparation` y el puente proyectado ya calculan logits y WAV, pero dependían de la entrada del harness sintético. El núcleo por sí solo devuelve máscara y diagnóstico, sin síntesis. | Entrada revisada mediante el mismo esquema de expediente, con `method="c6", variant="h3"` obligatorios. Reutiliza `WavPreparation`, indicadores y logits anteriores a softmax, la verificación de rejilla y el puente existente `soft_mask_proj`. Se conserva K≥3 global, soporte local e informes Huber, incluida la vía lineal nativa para soporte local 1–2. El núcleo conserva `synthesis_status=NOT_EXECUTED`; la envolvente acredita aparte el WAV realmente verificado. No se añade un puente de magnitud ni se ejecuta H3 por defecto; `none_single_family` sigue siendo una política. |

C4 y C6 comparten verificación de expedientes y directorio privado de publicación; no dependen de ejecutar C1, C2 o C3 como consensos. Reutilizan sus utilidades de plataforma, admisión y, para H3, puntuación. C5 comparte la validación de procedencia subyacente, conserva su prueba de receta y su publicación independiente. No hay tensor, síntesis ni fórmula universal. No se exige `SDV + SDI = Mix`.

La promoción C4/C6 verifica cabecera, finitud y SHA-256 de las salidas, y lee de vuelta el informe; utiliza `renameat2(RENAME_NOREPLACE)` anclado al directorio privado de destino. Solo se limpia staging propio. Una rama válida se conserva si la política nativa permite salida parcial; falta de la otra rama impide declarar el objetivo dual completo. Un fallo operativo no se convierte en éxito parcial global. El expediente se decodifica desde buffers cuyos bytes ya coinciden con las huellas esperadas; se guardan huellas del manifiesto/configuración y los respaldos de revisión usados. Se presupone un operador y procesos cooperativos: `aislamiento_mismo_uid=false`. Sin garantía de durabilidad ante pérdida de energía ni validación del almacenamiento compartido.

## Matriz única de preparación

`READY_FOR_REAL_AUDIO` requiere evidencia operativa para el perfil escogido, incluyendo entorno de campaña, pero **no equivale** a haber procesado música o a una autorización de ejecución. `NOT_READY` identifica una puerta de verificación pendiente. `BLOCKED` identifica un impedimento que exige resolver una precondición o decisión contractual.

| Consenso | Estado | Evidencia vigente y puerta pendiente |
| --- | --- | --- |
| C1 | `NOT_READY` | Cerrado sintéticamente. Will informó 10 PASS del adaptador Core-4 en Termux. Para la campaña, comprobar documentalmente el expediente y banco Core-4 concretos (cuatro trabajos apareados por rama, hashes y revisión externa) y autorización de uso. Sin repetir pruebas C1. |
| C2 | `NOT_READY` | Cerrado sintéticamente. Vincular la preparación existente al banco, método, parámetros y rejilla declarados para la campaña; adjuntar evidencia operativa de la plataforma para esa ruta, sin rediseño ni campaña histórica. |
| C3 | `NOT_READY` | Cerrado sintéticamente. Confirmar el manifiesto operativo, el perfil de la CLI y sus dependencias en el dispositivo. Mantener la regla nativa de cardinalidad y complementariedad si aplica. Sin reabrir el motor. |
| C4 | `NOT_READY` | Dos WAV y salida parcial demostrados con expediente revisado artificial en Linux. Falta revisar la conexión con Arena, reproducirla en Termux y verificar la configuración 1B y el expediente para la campaña. |
| C5 | `BLOCKED` | Se conectó la síntesis certificada sintética y se comprobó el aborto sin salida parcial. La receta requerida excluye las guías musicales. Falta aprobar un contrato separado de admisión real y demostrar instalación MPFR y capacidad en Termux. |
| C6 | `NOT_READY` | H3 explícito y verificado con dos WAV artificiales, con logits variables y aislamiento en Linux. Falta conformidad en Termux y aprobación del perfil H3 proyectado y del expediente de campaña; H3 sigue siendo experimental. |

Para cambiar un estado a `READY_FOR_REAL_AUDIO`: (1) comprobar que el expediente de campaña se liga al Mix por hashes y revisión externa; (2) validar estéreo, frecuencia, cuadros y, si aplica, rejilla, origen, roles, alineación y polaridad; (3) identificar código, perfil, banco y variantes aprobados, sin recalibrar ni corregir entradas; (4) conservar evidencia de independencia de canales y ramas; (5) acreditar dos WAV verificables en la ruta aplicable, con comportamiento parcial o atómico según consenso; (6) conservar salidas previas ante colisión y verificar huellas; (7) acreditar la ruta y sus dependencias en el dispositivo y destino privado; (8) registrar estados, configuración, versiones, hashes y comando reproducible. Cris/Will deciden el cierre. Ningún archivo de una canción requiere procesamiento para este encargo.

## Validación focalizada y Termux

**Linux Ubuntu 26.04.1 x86_64: 8 pruebas nuevas, 2 regresiones focalizadas, 10 PASS, 0 fallos en la corrida final (5,857 s, salida 0).** Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0, libsndfile 1.2.2, gmpy2 2.2.2 (MPFR 4.2.1). El primer arranque quedó bloqueado por falta de gmpy2; al instalar la versión de la campaña publicada no se alteró código matemático. No se repitieron campañas históricas. Las dos regresiones comprueban exclusivamente la CLI sintética C4 tras extraer el punto de despacho, y la ruta de agregado C5 tras introducir la opción certificada.

| Pruebas nuevas | Resultado en Linux |
| --- | --- |
| C4: admisión sin DSP; dos WAV y huellas verificadas al ejecutar; perturbación solo L de SDV no modifica R ni SDI. | PASS |
| C6: opt-in H3; logits no constantes; diagnósticos nativos; determinismo de muestras/hashes; perturbación aislada. | PASS |
| C4/C6: guía con hash inválido rechazada, el otro WAV se conserva, objetivo dual bloqueado. | PASS |
| C4: colisión entre preflight y promoción; preservación del destino y limpieza. | PASS |
| C6: fallo inducido después de escribir WAV temporal; solo se conserva la otra rama válida y el objetivo es FAIL. | PASS |
| C4/C5: rechazo de destino que atraviesa un enlace o solapa entradas. | PASS |
| C5: despacho certificado, dos WAV y reporte; colisión devuelve diagnóstico sin reemplazar nada. | PASS |
| C5: prueba sintética faltante en guía de peso cero; cero celdas y ningún WAV. | PASS |

Desde la raíz de un checkout candidato, usar un Python del entorno con las dependencias comprobadas:
```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.:experimentos/consenso_1:experimentos/consenso_1/tests:experimentos/integracion_c1_c6/tests \
  python -m unittest -v experimentos.integracion_c1_c6.tests.test_cierre_c456 \
  experimentos.integracion_c1_c6.tests.test_consensos.Integration.test_c4_operational_dispatch_and_independence \
  experimentos.integracion_c1_c6.tests.test_consensos.Integration.test_c5_intermediate_only
```

En Android 16 / Termux, solo tras autorizar la candidata: verificar que `sys.executable` puede importar NumPy y SoundFile y, para C5, gmpy2 con MPFR; registrar sus versiones, libsndfile y ABI aarch64. Usar repositorio, fixtures temporales (`TMPDIR` bajo un directorio privado de `$HOME`, modo 0700) y destino sobre almacenamiento privado. Ejecutar solo la cobertura de arriba; la sonda previa y los 10 PASS de C1 son evidencia del dispositivo para **C1** y sus primitivas de publicación, no para los nuevos adaptadores. Verificar espacio y memoria disponibles; el puente H3 materializa máscaras y logits, C4 usa matrices por bloque y la certificación MPFR de C5 puede ser costosa. Si falla una dependencia o la promoción de publicación en el montaje elegido, informar bloqueo: no cambiar a renombrado con sobrescritura ni reducir controles. **Nuevas pruebas en Termux: NOT_EXECUTED.**

## Inventario y solicitud a Arena

El candidato toca solo `experimentos/consenso_4/consenso.py` (entrada para muestras admitidas); `experimentos/integracion_c1_c6/consensos.py` (despacho C5), `experimentos/integracion_c1_c6/revisados.py` (C4/C6 y publicación) y `experimentos/integracion_c1_c6/tests/test_cierre_c456.py`. Parche SHA-256: `86e7aa6414367fd99d22076dede5ed5a5019da6ca8b158eb5018c99c706fedb7`. Log SHA-256: `151b01cb600539c98be65751003603aaf520892953df8dd36af239fcd920d410`. Su aplicación contra el padre exacto reprodujo el árbol `ba985a4480594d78a80a983a97995248a21c5f54`.

**Solicitud de revisión independiente a Arena:** cotejar el parche con el padre `8e13a4a5b9f2a9de4e9922e72f9d54fac9acf77d`; comprobar que C4 no despacha con solo el resultado de admisión y renderiza las mismas muestras verificadas; que C5 conserva el rechazo previo a STFT para recetas incompletas y su publicación dual; y que C6 solo activa H3 explícitamente, sin perder diagnósticos ni convertir una salida parcial en éxito global. Revisar también colisiones, distinción entre rechazo de guía y fallo de exportación y las condiciones pendientes en Termux. Registrar hallazgos con SHA y líneas. Esta solicitud queda disponible en el informe para traslado a Arena; no consta una entrega directa ni un dictamen.

**Audio musical, MVSEP, modelos y C7: NOT_EXECUTED.** No hubo merge, rebase, reset, force-push ni cambios en ramas fuente o en C1–C3. No se autoriza la campaña por publicar este informe.
