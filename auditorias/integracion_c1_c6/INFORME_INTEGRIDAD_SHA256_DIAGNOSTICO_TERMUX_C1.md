<!-- coderabbit-ai-generated:v1 -->

# Verificación SHA-256 del diagnóstico Termux C1

**Resultado: PASS.** Los bytes publicados en el commit fijado producen el mismo SHA-256 que informó el usuario desde su dispositivo.

- Repositorio: [Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB).
- Commit examinado: [fea966dcdb6a802b9512ab1abf274332554fe83d](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/commit/fea966dcdb6a802b9512ab1abf274332554fe83d).
- Archivo: [auditorias/integracion_c1_c6/diagnostico_termux_c1/diagnostico.py](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/fea966dcdb6a802b9512ab1abf274332554fe83d/auditorias/integracion_c1_c6/diagnostico_termux_c1/diagnostico.py).
- Tamaño: **15 254 bytes**.
- SHA-256 calculado: `5557398cf9c44f3bfae84091e90b3b6f46212442da89ef01cc0aa6316eaf6aa0`.
- SHA-256 comunicado por el usuario: `5557398cf9c44f3bfae84091e90b3b6f46212442da89ef01cc0aa6316eaf6aa0`.
- Blob Git del commit: `eeed388df3d850e335938a520a69e183710ea5d2`.

## Método y comandos reproducibles

En Ubuntu 26.04.1, dentro de una copia del repositorio que contiene el commit, se ejecutó:

```sh
git show fea966dcdb6a802b9512ab1abf274332554fe83d:auditorias/integracion_c1_c6/diagnostico_termux_c1/diagnostico.py > /tmp/c1-diagnostico-fea966d-git.py
curl -fLsS --connect-timeout 15 --max-time 45 https://raw.githubusercontent.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/fea966dcdb6a802b9512ab1abf274332554fe83d/auditorias/integracion_c1_c6/diagnostico_termux_c1/diagnostico.py -o /tmp/c1-diagnostico-fea966d-raw.py
sha256sum /tmp/c1-diagnostico-fea966d-git.py /tmp/c1-diagnostico-fea966d-raw.py
wc -c /tmp/c1-diagnostico-fea966d-git.py /tmp/c1-diagnostico-fea966d-raw.py
cmp /tmp/c1-diagnostico-fea966d-git.py /tmp/c1-diagnostico-fea966d-raw.py
git hash-object /tmp/c1-diagnostico-fea966d-raw.py
git cat-file -s fea966dcdb6a802b9512ab1abf274332554fe83d:auditorias/integracion_c1_c6/diagnostico_termux_c1/diagnostico.py
git rev-parse fea966dcdb6a802b9512ab1abf274332554fe83d:auditorias/integracion_c1_c6/diagnostico_termux_c1/diagnostico.py
```

`cmp` terminó con código 0: el archivo descargado desde la URL RAW y el blob extraído por Git son idénticos byte a byte. Sus dos SHA-256 coinciden con el comunicado. El objeto calculado con `git hash-object` coincide también con el blob del commit y `git cat-file -s` confirma el tamaño.

El hash del teléfono fue proporcionado por el usuario: no se accedió a sus bytes. La comprobación acredita la coincidencia de hashes, no la viabilidad de ejecución en Android. No se modificó ningún archivo existente del proyecto; este informe es el único archivo añadido para su publicación. No se ejecutó el diagnóstico, pruebas sintéticas, audio, modelos, MVSEP ni C7. **C7: `NOT_EXECUTED`.**
