<!-- coderabbit-ai-generated:v1 -->

# C3 — cardinalidad M/K y perfil inicial de tau_config

Base: `148d1133895c3818ab2669b77b188bd17ac00c29`. Rama: `coderabbit/c3-operativo/a1252bd4`.

<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:75342b54a2fb91606f8ca2f92067160a5c88be8934bbf9da0ad7af0c37e4efa5 -->

## M/K: decisión D-11 ratificada


<!-- /coderabbit-ai-generated:v1 -->
[I3 §2.1](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L120-L128) describe DES para `K≥3` y `M<K`. [§6.2](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_3_Consensos_Adaptativos_y_Seleccion.md#L372-L385) admite `1≤M_top≤K` para la opción Top-M. La [ficha C3 v0.2, §10.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/60b967e28b6e42237c09b274943320843c0d13e4/auditorias/continuidad/DISENO_OPERATIVO_CONSENSO_3_V0_2.md#L318-L338) recoge la discrepancia D-11.

- `K` operativo es la cantidad de estimaciones admitidas en una rama, no la cantidad declarada ni un objetivo fijo. El piloto valida el manifiesto, la procedencia, el linaje, la unicidad, la alineación documental y la lectura y geometría de guías. Los rechazos recuperables reducen la cantidad declarada al K efectivo; los errores fatales abortan la operación. SDV y SDI pueden tener distintos K.
- `M` (configuración `des_top_m`) es el tamaño del subconjunto de entradas admitidas que se seleccionaría por afinidad local en DES. Una selección con descarte requiere `1≤M<K` y `K≥3`. El soft gating actual no consume M: usa las K entradas acreditadas; si K<2 suspende, y con K=2 exige acreditación del par exacto.
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:3422172664f1ff2d5f89315bba652841f29d140b7a65b12c28ec2cb082a11500 -->

- **D-11 resuelto por decisión explícita del propietario:** validar M frente al K efectivo después de la admisión. Con `M=K`, DES selecciona el conjunto completo de estimaciones admitidas y no descarta por ranking; los pesos pueden seguir siendo adaptativos. Con `M<K`, DES puede seleccionar un subconjunto y descartar las restantes estimaciones en la selección instantánea. Con `M>K`, la configuración es inválida y debe rechazarse explícitamente, sin reducir M automáticamente.
- Esta decisión resuelve la interpretación operativa para el proyecto ante las formulaciones distintas de I3 §§2.1 y 6.2, que permanecen sin modificar. La condición `1≤M` y el alcance de DES de I3 §2.1 se conservan; esta ratificación no declara implementadas ni verificadas las rutas DES o Top-M. El soft gating actual continúa usando las K entradas admitidas.


<!-- /coderabbit-ai-generated:v1 -->
<!-- coderabbit-ai-generated:v1 -->

<!-- coderabbit-ai-generated-section:v1:3d53f6c73e78e98dd585fb09b024eba56d1bee46afd634850c3a2c2e33877b4a -->

Ejemplo sintético razonado: se declaran cuatro guías; una se rechaza por offset, así que K=3. Para afinidades de las tres admitidas de `0.9, 0.6, 0.2`, con M=2 un futuro Top-M retendría las dos primeras. Conforme a la decisión ratificada, M=3 no descartaría ninguna y M=4 sería inválido aunque hubiese cuatro guías declaradas. El piloto actual usa las tres admitidas y no ejecuta esta selección.


<!-- /coderabbit-ai-generated:v1 -->
## Perfil inicial reproducible

Se documenta el perfil [config_ramas_ejemplo.json](config_ramas_ejemplo.json) existente como punto de partida provisional para pruebas sintéticas: `tau_config=1e-12` explícito en ambas ramas. No se incorpora como valor por defecto; el contrato no determina un valor único. El valor conserva la referencia del piloto anterior y admite errores de suma del orden de unos miles de pasos binary64 alrededor de uno (un paso hacia arriba es `2^-52`), sin admitir desviaciones del orden de `sum_tol=1e-8` de este ejemplo. No es calibración ni aprobación operativa definitiva.

El motor exige un número finito no negativo por rama; cero exige suma exactamente unitaria. Para los perfiles y las penalizaciones declaradas, acepta una masa finita positiva con `abs(S−1) <= tau_config` y normaliza solo los pesos que pasan la guarda. `sum_tol` conserva su función sobre los pesos operativos y el prior explícito mantiene su regla separada `min(sum_tol, 1e-12)`. La CLI recibe el valor del manifiesto; una configuración inválida sale con código 1 y diagnóstico, sin crear el destino.

## Validación sintética

Ubuntu 26.04.1, Python 3.14.4, NumPy 2.5.5 y SoundFile 0.14.0. Se ejecutó:

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest -v \
  auditorias.validacion_c3_operativo.test_tau_config \
  auditorias.validacion_c3_operativo.test_operativo.TestConfiguration \
  auditorias.validacion_c3_operativo.test_fallback_trace
```

**9 PASS, 0 FAIL, 0 BLOCKED, 0 NOT_EXECUTED entre las pruebas seleccionadas.** Dos pruebas nuevas comprobaron por CLI que la suma `0x1.0000000001197p+0` se admite y que su sucesora `0x1.0000000001198p+0` se rechaza tanto para perfiles como para penalizaciones, aun cuando la desviación cabe en `sum_tol`. Las tres regresiones de configuración verificaron el borde exacto, la separación de tolerancias y la validación antes de leer el Mix. Las cuatro de traza comprobaron el dominio de los índices y la coincidencia entre los vectores registrados y aplicados en las tres causas de fallback. [Pruebas](test_tau_config.py) · [Log](tau_config_inicial.log).

Las campañas históricas no se repitieron completas ni se contabilizaron como resultados nuevos. No cambió el ejemplo ejecutable del README; se conserva la evidencia previa. No se ejecutaron CI, selección DES, audio real, modelos, MVSEP ni C7 (`NOT_EXECUTED`).
