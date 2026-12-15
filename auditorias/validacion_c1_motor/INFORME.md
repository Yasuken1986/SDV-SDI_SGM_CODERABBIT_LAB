<!-- coderabbit-ai-generated:v1 -->

# Motor funcional C1 — implementación inicial y validación sintética

## Alcance y base

- Base del trabajo: rama aislada `coderabbit/respond-spanish-greeting/a1252bd4`, HEAD previo `c498e86f24a1bb639cdcb91d68cf8467e4dbfbff`. Se reutiliza el motor cuyo blob es idéntico al de `d97e7f50b8811d29bb2e747e06023e5a7b962683`, validado históricamente en `824543bf023cea2aa84c238b10e08e3d51439922`. No se modifica `main` ni se fusionan ramas.
- Fuentes de contrato: [I1 @ 9025a4e](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md), [ficha C1 V2 @ ac28b86](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/ac28b869d5073002f5844c9d750c41978658299b/auditorias/continuidad/FICHA_CONSOLIDADA_C1_V2.md), [especificación previa](../continuidad/ESPECIFICACION_IMPLEMENTACION_CONSENSO_1.md) y Documento Maestro de Continuidad v2.0 recibido como adjunto, SHA-256 `94efadb80392bb6b2525b4250dc564a78e26f12ea9162184445a47561af6a4ed`. La aprobación de la ficha V2 por Will no se infiere de esta implementación.
- Se mantienen las dos referencias aritméticas, el contrato de revisión operativa y las ramas independientes del motor existente. La ejecución de Core-4 ahora **rechaza configuraciones incompatibles con la referencia declarada**; antes solo cotejaba las identidades nominales y el trabajo entre ramas. La regla nueva controla identificadores declarados, no acredita disponibilidad ni semántica actual de un catálogo externo. El cotejo de artefactos y revisiones sigue diferenciando los tipos JSON.

## Implementación y uso

El módulo `experimentos/consenso_1/consenso.py` admite `waveform`/`arithmetic` y `mask_stft`/`projected_real`/`arithmetic`. Deriva cada rama desde el Mix con pesos `1/K` compartidos L/R. El residuo `Mix − (SDV + SDI)` es diagnóstico y no se ajusta.

El perfil `core4` requiere cuatro modelos por rama con `40:171`, `48:11` o `48:4`, `123:163` y `146:189`. Para 40 exige `add_opt2=2` y `add_opt3=0`; para 48 y 123 exige `add_opt2=2`, según los parámetros documentados en C1 V2. Admite estos identificadores como enteros o cadenas decimales exactas; conserva los valores y tipos originales al cotejar solicitud, respuesta y revisiones. Con `custom` se requieren al menos dos guías por rama; no implica una autorización para ejecutar modelos.

La ruta de revisión independiente se proporciona fuera del manifiesto. La [especificación anterior](../continuidad/ESPECIFICACION_IMPLEMENTACION_CONSENSO_1.md) describe los descriptores, artefactos, revisión y custodia. Las dos salidas se publican cuando sus respectivas ramas concluyen. Si una rama queda bloqueada, no se escribe su WAV; el estado general del informe es `BLOCKED`, aunque la otra rama pueda tener `PASS_LIMITED`. Un fallo común impide ambas. Un fallo fatal de escritura retira el directorio nuevo; nunca se sobrescribe uno anterior.

Comandos mínimos desde la raíz del repositorio, con archivos **locales autorizados** y un directorio de salida que no exista:

```bash
python3 -m venv .venv-c1
.venv-c1/bin/python -m pip install -r auditorias/validacion_c1/requirements-ejecucion.txt
.venv-c1/bin/python experimentos/consenso_1/consenso.py CASO/config.json SALIDA_NUEVA --trusted-review-path REVISION/registry.json
```

El proceso retorna 0 cuando ambas ramas terminan con `PASS_LIMITED` y 2 cuando alguna se bloquea. El registro debe estar fuera del directorio del caso, bajo custodia independiente; sin él se bloquean las entradas que lo requieren. El comando es una instrucción de uso futuro y **no concede autorización para procesar audio real**.

En Vía B se declaran `epsilon > 0`, FFT, salto, ventanas y padding. Se verifica el producto de ventanas COLA/NOLA, la cobertura de bordes y el roundtrip con límites relativos RMS ≤ `1e-6` y pico ≤ `1e-5`, heredados de la especificación previa de Cris. No se elige FFT, salto o ventana por defecto. PCM se cuantiza al subtipo del Mix sin dither; se bloquean salidas fuera de rango en vez de saturar.

`report.json` conserva SHA del Mix, entradas y configuración, identidades, procedencia y respaldo de revisión, configuración efectiva, pesos, verificaciones, métricas STFT cuando aplican, estado por rama, estado general, razón de bloqueo y residuo. `PASS_LIMITED` no certifica el origen real, alineación acústica perfecta ni calidad perceptual: la independencia del revisor y la suficiencia de sus evidencias son condiciones de operación y custodia.

## Pruebas sintéticas

Entorno: Ubuntu 26.04.1; Python 3.14.4; NumPy 2.5.5; SoundFile 0.14.0; libsndfile 1.2.2. Fixtures: muestras generadas, WAV temporales y registros ficticios creados por `auditorias/validacion_c1/sintetico.py` y las pruebas nuevas; no se usan canciones ni credenciales. Ejecución desde la raíz:

```bash
python3 -m venv .venv-c1
.venv-c1/bin/python -m pip install -r auditorias/validacion_c1/requirements-ejecucion.txt
PYTHONDONTWRITEBYTECODE=1 .venv-c1/bin/python -m unittest discover -s experimentos/consenso_1/tests -v
```

En esta ejecución se utilizó `/tmp/c1-first-engine-venv/bin/python` con las mismas versiones; resultado **17/17 métodos PASS**, con subcasos comprobados por aserciones. [Log completo](ejecucion.log). Antes de esta ejecución una prueba preliminar comparó muestras de R con decimales escritos manualmente de manera exacta y falló por redondeo `5.55e-17`; se corrigió el oráculo para comparar R con el resultado original sin perturbación, conservando una tolerancia para el valor decimal.

| Cobertura solicitada | Evidencia de esta ejecución |
| --- | --- |
| Media de onda y pesos por canal | `test_media_onda_y_pesos_iguales_por_canal`: oráculo numérico, cambio solo en L y R idéntico; `test_determinismo_y_ausencia_de_ganancia_en_flujo` verifica salida PCM contra resta esperada. |
| `projected_real` y canales | `test_mascara_proyectada_con_dft_directa_y_bordes`: oráculo independiente de DFT completa, recorte, bordes y R invariable. |
| Pesos y K | Core-4 produce pesos `[0.25]*4` simétricos; K=0 y K=1 bloquean la rama. No se implementan esquemas ponderados adicionales. |
| Duplicados, entradas y geometría | IDs/SHA duplicados, manifiestos incompletos, tasas y longitudes declaradas o reales incompatibles, mono, multicanal, archivos corruptos, NaN e Inf se rechazan con estado de rama. |
| Silencio, energía y STFT | Mix totalmente silencioso se bloquea como silencio inesperado conforme a I1; un canal silencioso y baja energía se verifican numéricamente. Roundtrip, NOLA/COLA, bordes, padding y recorte se comprueban para la configuración sintética ensayada. |
| Determinismo y no posprocesado | Se comparan muestras repetidas en ambas vías, y en onda contra la resta aritmética cuantizada. No es una prueba perceptual ni una garantía de identidad de bytes del contenedor. |
| Procedencia y reportes | Expedientes ficticios con revisiones locales: hashes, configuración, pesos, estados y residuo se inspeccionan. Registro ausente y errores por rama causan bloqueo; no se certifica origen real. |
| CLI y protección | Se verifican éxito, código 2 ante bloqueo y no sobrescritura del destino. |

Los **34 PASS históricos** se conservan como evidencia del motor anterior con su alcance propio; no se repitió la campaña completa por rutina. La comprobación estática histórica F05 exige identidad exacta con el motor anterior y el runner histórico fija el commit base: no es un test válido del motor modificado sin adaptar sus hipótesis. Los nuevos casos reutilizan su generador de fixtures y ejercitan las rutas afectadas, pero no sustituyen automáticamente a los 34 resultados históricos.

## Limitaciones y estados

- **Pendiente de auditoría independiente.** Las entradas y revisiones sintéticas no son pruebas de autenticidad de MVSEP, alineación acústica, calidad musical ni resultado general en canciones.
- No se implementan `complex_stft`, `magnitude_ratio`, pesos estáticos, por banda, tiempo o tiempo-frecuencia, ponderación adaptativa, `prior_weights` ni integración de producción. Permanecen fuera del alcance inicial.
- La revisión externa requiere custodia y comprobación humanas; el programa no autentica por sí mismo al proveedor o al revisor.
- Audio real, MVSEP, descarga de modelos, evaluación auditiva, integración al repositorio principal y C7: **NOT_EXECUTED**. No hay cierre global ni ganador de C1.
