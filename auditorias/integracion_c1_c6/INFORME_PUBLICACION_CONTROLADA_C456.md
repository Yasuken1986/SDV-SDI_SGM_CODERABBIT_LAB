<!-- coderabbit-ai-generated:v1 -->

# Publicación controlada del candidato C4/C5/C6

**Resultado:** el parche aplicado sobre la base técnica original reproduce exactamente el árbol esperado. El candidato queda disponible para auditoría independiente de Cris.

| Referencia | Identificador |
| --- | --- |
| Repositorio | `Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB` |
| Rama nueva | [`coderabbit/publicacion-controlada-c456/a1252bd4`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/tree/coderabbit/publicacion-controlada-c456/a1252bd4) |
| Base técnica y padre directo | [`8e13a4a5b9f2a9de4e9922e72f9d54fac9acf77d`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/8e13a4a5b9f2a9de4e9922e72f9d54fac9acf77d) |
| Commit nuevo del candidato | [`4f6b69d726342af25b43a6e0e6af88b60b71cab7`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/4f6b69d726342af25b43a6e0e6af88b60b71cab7) |
| Árbol Git del candidato | `ba985a4480594d78a80a983a97995248a21c5f54` |
| Parche aplicado | [`c456.patch` publicado en `8a942e5fe8108ea6ec4e4320622541b88fefeaac`](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/8a942e5fe8108ea6ec4e4320622541b88fefeaac/auditorias/integracion_c1_c6/evidencias_cierre_c456/c456.patch) |
| SHA-256 del parche | `86e7aa6414367fd99d22076dede5ed5a5019da6ca8b158eb5018c99c706fedb7` |

## Comparación de archivos

[Comparar la base con el candidato](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/compare/8e13a4a5b9f2a9de4e9922e72f9d54fac9acf77d...4f6b69d726342af25b43a6e0e6af88b60b71cab7).

| Archivo | Cambio | Líneas agregadas |
| --- | --- | ---: |
| `experimentos/consenso_4/consenso.py` | Modificado | 6 |
| `experimentos/integracion_c1_c6/consensos.py` | Modificado | 41 |
| `experimentos/integracion_c1_c6/revisados.py` | Nuevo | 121 |
| `experimentos/integracion_c1_c6/tests/test_cierre_c456.py` | Nuevo | 211 |

## Verificaciones

1. Se extrajo el parche mediante `git show` desde el commit de evidencias y se verificó su SHA-256.
2. Se creó una rama nueva con un checkout limpio en la base exacta. `git apply --check --index --whitespace=error` y `git apply --index --whitespace=error` terminaron sin errores.
3. `git write-tree` devolvió el SHA esperado. `cmp` confirmó que el diff binario con índices completos coincide con el del candidato auditado `f492b2bcda1abaeebd072f43a470d01cd3987579`. `git diff --cached --check` terminó sin errores. Se verificaron el árbol del nuevo commit y su padre directo.
4. La comparación de archivos confirma que C1, C2 y C3 permanecen intactos. No se modificaron la matriz maestra ni los contratos, ni se corrigieron los tres hallazgos LOW de Arena.
5. Este informe va en un commit posterior separado: el árbol indicado corresponde al commit del candidato, antes de añadir el informe.

Se conserva la [evidencia previa de 10 pruebas sintéticas superadas en Linux](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/8a942e5fe8108ea6ec4e4320622541b88fefeaac/auditorias/integracion_c1_c6/evidencias_cierre_c456/validacion_linux.log) porque corresponde al mismo árbol. Esta operación no repitió las pruebas ni ejecutó audio real, MVSEP o C7. No habilita C4/C5/C6 para audio real ni integra el candidato en la rama principal.
