<!-- coderabbit-ai-generated:v1 -->

# Adaptador C1 Core-4 para Termux

**Resultado: PASS_LIMITED para la validación sintética en Linux.** La validación del adaptador en el Poco X6 Pro queda pendiente.

- Repositorio: `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB`.
- Tarea de origen: `a1252bd4-b70c-407d-9698-299cb64f6bd8`.
- Base exacta del parche y padre: `fea966dcdb6a802b9512ab1abf274332554fe83d`. Su motor C1 coincide con `70565b5c56bcd904e5f1aa055aa8cacf1de43d42` en `experimentos/consenso_1`.
- La rama asignada `coderabbit/respond-spanish-greeting/a1252bd4` conserva el informe de integridad en `35e3521779810f44c56962e1e263e8384dd4411c`, pero no contiene ese selector unificado. Este cambio se entrega como parche sobre la base exacta; no se integró código en la rama asignada.

## Comportamiento

El adaptador recibe la configuración y el registro externo en raíces separadas. Dentro del área privada `$HOME/.c1-core4`, mantiene un bloqueo `flock`, copia ambas raíces sin cambiar sus rutas relativas y coteja estructura, identidades y SHA-256. Ejecuta `consenso.py` en un subproceso sobre las dos copias. C1 sigue determinando la validez de los archivos y la ponderación según la variante nativa explícita (`avg_wave` o `projected_real`). El adaptador coteja las identidades informadas de Mix, manifiestos, guías y revisión, verifica geometría, finitud y hashes de WAV y vuelve a verificar las copias. Conserva el informe nativo y añade un inventario `integridad_adapter.json`.

Publica el directorio mediante `renameat2(RENAME_NOREPLACE)`, sin alternativa que reemplace un destino existente. Un fallo controlado limpia staging. El código nativo 0 conserva `PASS_LIMITED` si están las dos ramas. El código 2 conserva `BLOCKED` cuando falta una rama; publica el informe y el WAV de la rama válida si existe, o solo informes si las dos se bloquearon. Un fallo del adaptador sale con 1 y no publica un conjunto incompleto.

## Pruebas ejecutadas por CodeRabbit

Ubuntu 26.04.1, x86_64, Python 3.14.4, NumPy 2.5.5, SoundFile 0.14.0 y libsndfile 1.2.2. **Diez pruebas específicas aprobadas.** Dos expedientes nominales ejecutaron el CLI real con ambas variantes y cotejaron las ramas, el bloqueo y las identidades. Los otros casos cubrieron hash incorrecto del Mix, hash de guía con salida parcial, modificación de la copia, sustitución con bytes idénticos, WAV o informe alterado, destino existente y una colisión real introducida entre la comprobación inicial y la publicación. Se comprobó la limpieza de staging. Una ejecución previa del módulo completo pasó 33 pruebas (nueve del adaptador y 24 nativas); la ejecución final seleccionó solo las diez del adaptador.

## Reproducir en Termux

Desde la raíz del repositorio con el parche aplicado sobre la base indicada y Python 3.14.6 con soporte de NumPy y SoundFile/libsndfile disponible. Los tests crean expedientes artificiales; `TMPDIR` los sitúa en el HOME privado.

```sh
python -m pip install -r experimentos/consenso_1/requirements.txt
TMPDIR="$HOME" PYTHONDONTWRITEBYTECODE=1 \
  PYTHONPATH=experimentos/consenso_1:experimentos/consenso_1/tests \
  python -m unittest -v test_adaptador_termux.AdaptadorTermuxTests
```

Para un expediente **sintético preparado** (sustituir las rutas; la última palabra nombra el destino nuevo en `$HOME/.c1-core4`):

```sh
python experimentos/consenso_1/adaptador_termux.py \
  "$HOME/fixture-sintetico/caso/config.json" \
  "$HOME/fixture-sintetico/revision/registry.json" resultado-sintetico
```

La entrada de operador exige el HOME privado de la instalación oficial de Termux. Las pruebas llaman al mismo flujo con un HOME temporal, sin alterar el HOME real. La disponibilidad de dependencias, el CLI de operador, la limpieza y la publicación del adaptador todavía deben validarse en Android.

## Límites e inventario

El diagnóstico del dispositivo aportado por el usuario registró A `PASS_LIMITED` y B `PASS`, con `aislamiento_mismo_uid=false`. A utilizó un lector instrumentado. El adaptador protege frente a escritores cooperativos y detecta discrepancias observables; un proceso hostil con el mismo UID puede eludir el bloqueo o modificar y restaurar datos entre verificaciones. No se acredita aislamiento frente a ese proceso ni durabilidad frente a una interrupción abrupta. El almacenamiento compartido y el audio real no están autorizados para esta validación.

Únicos archivos añadidos: `experimentos/consenso_1/adaptador_termux.py`, `experimentos/consenso_1/tests/test_adaptador_termux.py`, este informe y `auditorias/integracion_c1_c6/SHA256_ADAPTADOR_TERMUX_C1.txt`. C1 y C2–C6 permanecen sin cambios. No se ejecutaron canciones, audio real, modelos, MVSEP ni C7. **C7: NOT_EXECUTED.**
