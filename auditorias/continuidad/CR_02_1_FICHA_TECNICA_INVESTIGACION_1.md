<!-- coderabbit-ai-generated:v1 -->

# CR-02.1 — Ficha técnica de Investigación 1: Promedios y ponderaciones

**Proyecto:** SDV-SDI_SGM · **Etapa:** CR-02 · **Redacción:** CodeRabbit · **Dirección técnica y auditoría:** Cris · **Autoridad de aprobación:** Will.

## A. Identificación y estado

**Línea:** Investigación 1, consensos basados en promedios y ponderaciones. **Fuente técnica primaria:** [Investigación 1, revisión `9025a4e951763216c53e8af00cd30da59b5886ac`](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md). El [índice oficial](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/README.md) se consulta en la misma revisión. La [matriz CR-01.2](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3b11d63b35cde3fa33298c28a8673815e3eaa919/auditorias/continuidad/CR_01_MATRIZ_CONTRACTUAL_SEIS_CONSENSOS.md) sirve de referencia transversal y registro de discrepancias; la [auditoría final de Arena](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/47428e839ad42ab3e12861785486ab7d029989f9/auditorias/continuidad/AUDITORIA_ARENA_CR_01_2.md) precisa cómo citarla. Ninguna sustituye el contrato técnico de I1.

| Aspecto | Estado de I1 en la revisión fuente |
| --- | --- |
| Documento | Aprobado documentalmente; cierre del 9 de diciembre de 2026. |
| Implementación | `NOT_IMPLEMENTED`. |
| Pruebas de audio | `NOT_EXECUTED`. |
| Evaluación auditiva | `NOT_EVALUATED`. |

La aprobación documental no valida rendimiento acústico, ni constituye aprobación de esta ficha. [I1 L3–17](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L3-L17) [I1 L374–381](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L374-L381) [IDX L10–19](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/README.md#L10-L19)

## B. Propósito y alcance

Combinar estimaciones de una misma fuente objetivo mediante promedios o combinaciones lineales convexas. La diversidad de errores puede ayudar a reducir su varianza; acumular modelos redundantes puede reforzar un fallo común. Las entradas son estimaciones instrumentales para SDV y vocales para SDI, no un par de stems mutuamente complementarios. La estimación instrumental debe minimizar voz, incluidos coros y colas vocales que se desean conservar en SDV; la estimación vocal debe recoger la voz y sus colas con mínimo bleed instrumental para evitar huecos en SDI. Las familias citadas son ejemplos de entradas compatibles, no una lista cerrada ni una elección de modelos. [I1 L23–32](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L23-L32) [I1 L69–83](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L69-L83) [I1 L358–368](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L358-L368)

I1 documenta combinaciones lineales, validación de pesos y comparaciones futuras. No abarca generación automática adaptativa o probabilística de pesos, selección dinámica compleja, implementación de motores ni evaluación acústica ejecutada. [I1 L11–17](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L11-L17) [I1 L166–176](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L166-L176) [I1 L374–394](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L374-L394)

## C. Arquitectura dual

| Rama | Consenso y salida |
| --- | --- |
| `branch_sdv` | Combina `inst_estimates` y resta la estimación instrumental del Mix Original: $SDV_c = Mix_c - \widehat{S}_{inst,c}$. |
| `branch_sdi` | Combina `voc_estimates` y resta la estimación vocal del mismo Mix Original: $SDI_c = Mix_c - \widehat{S}_{voc,c}$. |

Cada rama configura por separado sus entradas, cardinalidad, pesos, representación y variante. Una salida nunca se deriva de la otra. El residuo $R_c = Mix_c - (SDV_c + SDI_c) = \widehat{S}_{inst,c} + \widehat{S}_{voc,c} - Mix_c$ es exclusivamente diagnóstico. No se impone $M_{inst}+M_{voc}=1$ ni $SDV+SDI=Mix$. [I1 L101–106](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L101-L106) [I1 L112–145](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L112-L145) [I1 L274–287](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L274-L287) [I1 L358–368](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L358-L368)

## D. Variantes documentadas

En lo siguiente, $K$ es la cardinalidad del consenso de una rama y $c$ es el canal. Todas las ponderaciones usan pesos no negativos, suma unitaria en el punto evaluado e igualdad de pesos entre L y R. [I1 L52–63](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L52-L63) [I1 L281–287](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L281-L287)

### D.1 Media aritmética

- **Dominio y fórmula:** en onda, $\widehat{S}_c(n)=\frac{1}{K}\sum_{k=1}^{K}\hat{s}_{k,c}(n)$; en máscaras, $M_c(t,f)=\frac{1}{K}\sum_{k=1}^{K}M_{k,c}(t,f)$ y $\widehat{S}_c(t,f)=M_c(t,f)\cdot X_c(t,f)$. La secuencia de STFT compleja admite también pesos constantes $w_k=1/K$.
- **Pesos y condiciones:** `arithmetic`, $w_k=1/K$ implícito y suma unitaria; $K\ge2$ para consenso. Referencia determinista sin pesos que ajustar. Da la misma contribución a cada entrada, incluso si aporta bleed o pertenece a una familia sobrerrepresentada. [I1 L101–105](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L101-L105) [I1 L149–152](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L149-L152) [I1 L195–202](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L195-L202) [I1 L281–298](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L281-L298)

### D.2 Media ponderada estática

- **Dominio y fórmula:** señal o máscara, con $w_k\ge0$ constante en $(t,f)$ y $\sum_{k=1}^{K}w_k=1$. Estos pesos se aplican en $\sum_k w_k\widehat{S}_k$ o $(\sum_k w_kM_k)\cdot X$, según la vía; en onda se aplican a las muestras de cada stem.
- **Pesos y condiciones:** `static`, vector global $[w_1,\ldots,w_K]$ compartido entre L y R de esa rama; $K\ge2$. Puede priorizar la fiabilidad global con contribución de otros modelos. Un vector constante no se adapta a pasajes ni corrige por sí solo redundancia, ganancia o desfase. [I1 L52–63](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L52-L63) [I1 L101–105](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L101-L105) [I1 L154–156](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L154-L156) [I1 L178–198](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L178-L198) [I1 L281–298](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L281-L298) [I1 L390–394](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L390-L394)

### D.3 Ponderación por frecuencia

- **Dominio y fórmula:** STFT o subbandas, por bin o mediante $B$ subbandas: $w_k(f)=\sum_{b=1}^{B}\alpha_{k,b}\,\phi_b(f)$, con $\sum_{b=1}^{B}\phi_b(f)=1$ y $\sum_{k=1}^{K}\alpha_{k,b}=1$ para cada $b$. Se valida $w_k(f)\ge0$ y $\sum_k w_k(f)=1$ para cada $f$.
- **Pesos y condiciones:** `frequency_bands`, matriz $[\alpha_{k,b}]$ y transiciones solapadas $\phi_b(f)$. Permite aprovechar fortalezas por zona espectral. $K\ge2$ es viable; $K\ge3$ con familias distintas es una posibilidad de mayor complementariedad, no un mínimo. Transiciones bruscas pueden generar escalones tímbricos y ringing; los pesos por banda siguen sin calibración empírica. [I1 L56–63](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L56-L63) [I1 L101–106](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L101-L106) [I1 L158–164](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L158-L164) [I1 L204–206](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L204-L206) [I1 L284–287](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L284-L287) [I1 L348–350](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L348-L350) [I1 L390–394](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L390-L394)

### D.4 Ponderación por tiempo

- **Dominio y fórmula:** onda por ventanas o STFT por tramas o segmentos; $w_k(t)\ge0$ y $\sum_k w_k(t)=1$ en cada $t$. En onda, se interpola suavemente entre tramas para obtener $w_k(n)$.
- **Pesos y condiciones:** `time_smooth`, matriz por trama y límite máximo de variación entre tramas adyacentes. Puede tratar fallos localizados en pausas vocales o ataques; los cambios bruscos arriesgan bombeo y clics. I1 describe envolventes de pesos predefinidas o consistencia de energía local en esquemas suaves; la conmutación adaptativa compleja corresponde a I3. [I1 L56–63](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L56-L63) [I1 L166–168](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L166-L168) [I1 L204–206](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L204-L206) [I1 L281–294](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L281-L294) [I1 L348–350](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L348-L350)

### D.5 Ponderación tiempo-frecuencia

- **Dominio y fórmula:** STFT o máscara; $w_k(t,f)\ge0$ y $\sum_k w_k(t,f)=1$ en cada $(t,f)$, con variación suave en ambos ejes.
- **Pesos y condiciones:** `time_frequency`, tensor dado o factorización parametrizada $w_k(f)\cdot g_k(t)$ normalizada. Representa a la vez variaciones por banda y por pasaje. I1 especifica la forma y validación de pesos ya provistos; la generación automática adaptativa o probabilística queda para I3 e I4. Aplicar pesos variables puede introducir transiciones audibles e inconsistencia STFT. [I1 L56–63](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L56-L63) [I1 L170–172](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L170-L172) [I1 L178–184](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L178-L184) [I1 L204–206](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L204-L206) [I1 L281–287](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L281-L287) [I1 L383–388](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L383-L388)

### D.6 Comparación transversal: señal frente a máscaras

Esta variante compara representaciones; no añade un sexto esquema de ponderación. **Vía A** combina $\sum_k w_k\hat{s}_k$ en onda o $\sum_k w_k\widehat{S}_k$ en STFT compleja y conserva la fase propia de las estimaciones, con riesgo de interferencia si no son coherentes. **Vía B** forma $(\sum_k w_k M_k)\cdot X$ en STFT común. Promediar máscaras reales evita cancelación directa entre fases de modelos durante el promedio, pero la estimación queda ligada a la fase del Mix, al recorte y a la posible inconsistencia STFT. Ambas vías aplican la normalización del esquema elegido y ninguna es ganadora documental. [I1 L52–63](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L52-L63) [I1 L174–184](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L174-L184) [I1 L337–341](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L337-L341) [I1 L358–368](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L358-L368)

## E. Dominios y representaciones

| `fusion_domain` | Representación y condición |
| --- | --- |
| `waveform` | Señal temporal $\hat{s}_{k,c}(n)$. La fusión directa requiere comprobar alineación; diferencias submuestra o de retardo pueden provocar filtrado peine. |
| `complex_stft` | Coeficientes complejos $\widehat{S}_{k,c}(t,f)$ en una rejilla STFT común al Mix y a las estimaciones, con fase propia y pesos reales. |
| `mask_stft` | Máscaras reales implícitas respecto a $X_c(t,f)$, extraídas de los stems; no se presuponen máscaras internas de los modelos. |

[I1 L85–99](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L85-L99) [I1 L274–280](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L274-L280) [I1 L289–311](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L289-L311) [I1 L337–341](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L337-L341)

**`projected_real`** — proyección sobre la fase del Mix:

$$M_{k,c}^{(proj)}(t,f)=\operatorname{clip}\left(\frac{\operatorname{Re}\big(\widehat{S}_{k,c}(t,f)\cdot X_c^*(t,f)\big)}{|X_c(t,f)|^2+\varepsilon},\ 0,\ 1\right)$$

**`magnitude_ratio`** — razón de magnitudes:

$$M_{k,c}^{(mag)}(t,f)=\operatorname{clip}\left(\frac{|\widehat{S}_{k,c}(t,f)|}{|X_c(t,f)|+\varepsilon},\ 0,\ 1\right)$$

El $\varepsilon>0$ es configurable en la especificación, sin valor fijado. La proyección atenúa la contrafase, descarta cuadratura, trunca valores fuera de $[0,1]$ y es sensible al estabilizador y la rejilla en bins de baja energía. La razón de magnitudes ignora la fase del stem y recorta magnitudes superiores a las del Mix. En ambos casos, la estimación al aplicar $M_c\cdot X_c$ usa la fase del Mix: una máscara acotada no garantiza reconstruir el stem, y la modificación del espectro puede ser inconsistente incluso si el par STFT/iSTFT reconstruye bien el Mix sin modificar. [I1 L93–99](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L93-L99) [I1 L174–184](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L174-L184) [I1 L274–280](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L274-L280) [I1 L302–311](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L302-L311)

## F. Cardinalidad y requisitos de entrada

| Rama | Inventario | Consenso |
| --- | --- | --- |
| Instrumental | $K_{inst}\ge1$ | $K_{inst}\ge2$ |
| Vocal | $K_{voc}\ge1$ | $K_{voc}\ge2$ |

Con $K=1$ hay evaluación o paso de modelo único, sin consenso. Las cardinalidades cuentan por separado y pueden diferir. No existe un número fijo ni una lista fija de modelos. Cada conjunto responde a su objetivo acústico descrito en B; no se exige incluir modelos de Karaoke o De-Reverb. [I1 L69–83](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L69-L83) [I1 L101–106](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L101-L106) [I1 L259–265](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L259-L265) [I1 L383–388](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L383-L388)

## G. Contrato estéreo

Se conservan señales, espectros y máscaras separados para L y R, sin downmix. En el mismo punto de evaluación y dentro de cada rama, $w_{k,L}=w_{k,R}$ para todos los esquemas; las ramas sí pueden usar configuraciones de pesos diferentes. Aplicar el mismo peso a señales separadas no las mezcla ni autoriza calcular pesos independientes por canal. [I1 L112–117](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L112-L117) [I1 L208–210](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L208-L210) [I1 L276–287](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L276-L287) [I1 L383–388](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L383-L388)

## H. Manifiesto y validaciones

| Campo | Contrato |
| --- | --- |
| `mix_original` | Entrada obligatoria común. WAV estéreo de dos canales L/R, PCM float32/int24/int16 según la fuente. |
| `inst_estimates` | Lista variable de estimaciones instrumentales para `branch_sdv`. |
| `voc_estimates` | Lista variable de estimaciones vocales para `branch_sdi`. |

Ambas listas describen cada entrada mediante `{ id, model_name, family, domain_origin, file_path, weight_spec }`: identificador, nombre de modelo, familia, dominio de origen, ruta y especificación de peso. El manifiesto no replica las 15 entradas fijas de los motores anteriores. [I1 L259–265](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L259-L265)

Antes de procesar, comprobar SR idéntica al Mix, estéreo exacto de dos canales, longitud de $N$ muestras, finitud (sin `NaN` ni `Inf`) y ausencia de silencio digital completo inesperado. Calcular SHA-256 del Mix, de cada entrada y del archivo de configuración. Rechazar una SR distinta o una entrada mono o multicanal; con longitud discrepante, rechazar o registrar bloqueo explícito. No subsanar incompatibilidades mediante remuestreo automático, desplazamiento temporal ni *time-stretching* ocultos. [I1 L267–272](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L267-L272) [I1 L358–368](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L358-L368)

## I. Parámetros y configuración

| Campo literal | Admisión y función |
| --- | --- |
| `fusion_domain` | `"mask_stft"`, `"waveform"` o `"complex_stft"`; selecciona la ruta de cada rama. |
| `mask_extraction_mode` | Solo con `"mask_stft"`: `"projected_real"` o `"magnitude_ratio"`; selecciona una máscara acotada a $[0,1]$. |
| `weighting_scheme` | `"arithmetic"`, `"static"`, `"frequency_bands"`, `"time_smooth"` o `"time_frequency"`. |
| `stft_params` | Para `"mask_stft"` y `"complex_stft"`: `n_fft`, `hop_length`, `analysis_window`, `synthesis_window`, `center_padding`, con recorte exacto a $N$. La fuente ejemplifica FFT 4096, salto 1024 y ventanas Hann o raíz de Hann simétricas que satisfagan COLA/NOLA; no los fija como valores por defecto. |
| `weights` | Aritmético implícito; vector estático; matriz por bandas con curvas solapadas; matriz temporal con suavizado; o tensor tiempo-frecuencia (o factorización normalizada) dado en configuración o etapa previa. |

En todos los esquemas: pesos no negativos, suma unitaria en cada punto evaluado y pesos iguales entre L y R. El $\varepsilon$ configurable para máscaras se conserva como símbolo de la fuente; no se le asignan aquí nombre de clave ni valor por defecto. [I1 L274–287](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L274-L287)

## J. Secuencia operativa

Usar el mismo Mix Original de referencia en las dos ramas. La fuente escribe la secuencia instrumental y remite a una secuencia vocal análoga e independiente. Las fórmulas con $q$ abajo usan una notación común: $q=inst$ para SDV o $q=voc$ para SDI; toman $K_q$ y los pesos propios de la rama. [I1 L112–145](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L112-L145) [I1 L289–311](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L289-L311)

1. **Fusión temporal:** combinar $\widehat{S}_{q,c}(n)=\sum_{k=1}^{K_q} w_k(n)\,\hat{s}_{q,k,c}(n)$; los pesos aritméticos/estáticos son constantes y los de `time_smooth` se interpolan entre tramas. Restar la estimación de $x_c(n)$.
2. **Fusión STFT compleja:** transformar estimaciones con los mismos `stft_params` y formar $\widehat{S}_{q,c}(t,f)=\sum_{k=1}^{K_q}w_k(t,f)\,\widehat{S}_{q,k,c}(t,f)$, donde el peso efectivo puede ser constante, por frecuencia, por tiempo o conjunto. Verificar coherencia de fase entre entradas; reconstruir por iSTFT, recortar a $N$ y restar de $x_c$. La resta en STFT es la alternativa lineal equivalente bajo reconstrucción perfecta del par análisis/síntesis.
3. **Consenso de máscaras:** aplicar la misma STFT al Mix y las estimaciones; extraer $M_{q,k,c}$ según E y formar $M_{q,c}(t,f)=\sum_{k=1}^{K_q} w_k(t,f)\,M_{q,k,c}(t,f)$. Entonces, con la máscara propia de cada rama:

$$SDV_c(n)=\operatorname{iSTFT}\Big((1-M_{inst,c}(t,f))\cdot X_c(t,f)\Big),\qquad
SDI_c(n)=\operatorname{iSTFT}\Big((1-M_{voc,c}(t,f))\cdot X_c(t,f)\Big).$$

La identidad $\operatorname{iSTFT}(\operatorname{STFT}(x_c))=x_c$ se condiciona en I1 a COLA/NOLA del par de ventanas, `hop_length` divisor adecuado de `n_fft` y bordes/padding simétricos. Antes de validar una implementación futura se debe medir y verificar el error numérico de reconstrucción directa con $M\equiv0$ sobre señales de prueba. Esa prueba no demuestra consistencia del espectro modificado por una máscara variable. [I1 L289–311](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L289-L311)

## K. Salidas y procedencia

| Artefacto | Contenido |
| --- | --- |
| `SDV.wav` | Estéreo L/R, mismo formato y SR que el Mix; sin normalización, dither ni limitación. |
| `SDI.wav` | Estéreo L/R, mismo formato y SR que el Mix; sin posprocesado. |
| `report.json` | Hashes de entradas, configuración exacta de ambas ramas, métricas objetivas del residuo, correlación L/R y estado de validación. |

Las prohibiciones de normalización, EQ, limitación, dither, remuestreo y cambio de fase se preservan como controles de I1. No se impone un objetivo de residuo que fuerce complementariedad. [I1 L313–317](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L313-L317) [I1 L358–368](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L358-L368)

## L. Evaluación futura

| Evaluación prevista | Criterios |
| --- | --- |
| Con referencia | En mezclas sintéticas controladas con stems conocidos: SDR/SI-SDR por canal para SDV y SDI, SIR para interferencia, SAR para artefactos y correlación de errores reales por bandas. |
| Sin referencia | Energía relativa y distribución espectral de $R_c$; correlación intercanal, ILD por bandas y diferencia de fase interaural en las regiones indicadas por I1; correlación y diferencias entre estimaciones; discontinuidades de flujo espectral con pesos variables. Acuerdo entre estimaciones no demuestra correlación de errores. |
| Escucha ciega de SDV | Naturalidad y timbre vocal, emoción, microdinámica, vibrato y articulación, colas de reverberación y espacio, ausencia de bleed instrumental y artefactos. |
| Escucha ciega de SDI | Ausencia de voz, fantasmas o colas vocales, cuerpo e integridad instrumental (transitorios, graves y ausencia de huecos), coherencia espacial/estéreo, ausencia de distorsión y bombeo. |
| Experimento A | Fijar las entradas y comparar referencia individual, media aritmética, ponderación estática y por bandas entre las vías A y B; respetar el dominio aplicable, sin trasladar la ponderación espectral a onda directa. |
| Experimento B | Fijar la media aritmética de máscaras (Vía B) y variar la composición de las entradas: misma familia frente a familias diversas, con y sin un modelo de onda. |

Resultados objetivos y auditivos se registrarían por separado: una mejora de SDR no constituye aprobación perceptual. Estas son métricas y diseños futuros, no resultados de esta ficha. [I1 L52–63](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L52-L63) [I1 L217–253](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L217-L253)

## M. Decisiones documentales aprobadas

- **Referencias base comparables:** media aritmética en máscaras sobre STFT común (Vía B) y media aritmética directa en onda, `avg_wave` (Vía A). El cierre §8.2 describe B en general; §7.1, respuesta 6, especifica máscaras proyectadas para esa referencia. No se restringe por ello el dominio `mask_stft`, que también admite razón de magnitud.
- **Estéreo:** pesos simétricos L/R y evaluación separada de las estimaciones por canal.
- **Variante tiempo-frecuencia:** I1 conserva su formulación y validación; el diseño operativo libre o aprendido queda sujeto a I3 e I4.
- **Modelos especiales:** De-Reverb o Karaoke no son obligatorios; su eventual inclusión se justifica caso por caso.
- **Sin ganador:** las referencias comparables no anticipan el resultado de futuras pruebas.

[I1 L274–287](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L274-L287) [I1 L352–356](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L352-L356) [I1 L383–388](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L383-L388)

## N. Riesgos y cuestiones abiertas

| Riesgo o límite | Consecuencia y cautela |
| --- | --- |
| Outliers y redundancia | El promedio puede incorporar bleed o diluir detalles y sobreponderar fallos de una familia. Medir acuerdo sin referencia no identifica errores comunes; agrupar familias se presenta como mitigación documental. |
| Fase e interferencia | Alineación imperfecta o fases incoherentes en Vía A pueden atenuar agudos y transitorios o causar filtrado peine. La mitigación documentada no convierte una vía en ganadora. |
| Máscaras y sobre-sustracción | Fase del Mix, pérdida de cuadratura, baja energía y recorte limitan la reconstrucción. Una sobreestimación puede eliminar cuerpo vocal o instrumental; no forzar la suma de las ramas. |
| Pesos variables | Transiciones abruptas pueden producir cambios tímbricos, ringing, clics o bombeo. Las transiciones suaves y límites de variación evitan cambios bruscos; I1 no fija una calibración general. |
| Evidencia y calibración | Pesos por banda pendientes de calibración empírica para un conjunto concreto; sin evaluación numérica propia ni auditiva para SDV-SDI en esta revisión. La evidencia bibliográfica de separación no valida la resta específica al Mix. |

[I1 L93–99](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L93-L99) [I1 L188–213](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L188-L213) [I1 L227–233](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L227-L233) [I1 L348–350](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L348-L350) [I1 L390–394](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L390-L394)

## O. Trazabilidad y estado final

| Naturaleza | Registro |
| --- | --- |
| Hecho explícito | Ambas salidas se obtienen del Mix Original y tienen ramas independientes; el estéreo se procesa por canal con pesos compartidos. [I1 L112–117](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L112-L117) [I1 L274–287](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L274-L287) |
| Decisión aprobada documentalmente | Dos referencias aritméticas, simetría de pesos y alcance acotado de la ponderación tiempo-frecuencia. [I1 L374–388](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L374-L388) |
| Deducción | Con pesos convexos y máscaras individuales en $[0,1]$, también se mantiene en ese intervalo la máscara de consenso y su complemento. Esto acota el multiplicador espectral, sin garantizar equivalencia a un stem ni una forma de onda dada. [I1 L178–184](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L178-L184) [I1 L281–287](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L281-L287) [I1 L302–311](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L302-L311) |
| Cuestión pendiente | Calibración por banda y diseño operativo adaptativo fuera de I1. La discrepancia D-12 permanece abierta: I1 no define `prior_weights`; I4 conserva la suspensión como alternativa explícita al fallback con referente pendiente. No se elige correspondencia de claves. [I1 L274–287](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L274-L287) [I1 L383–394](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L383-L394) [MAT L101–101](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/3b11d63b35cde3fa33298c28a8673815e3eaa919/auditorias/continuidad/CR_01_MATRIZ_CONTRACTUAL_SEIS_CONSENSOS.md#L101-L101) |
| Validación experimental futura | Medición numérica de reconstrucción directa y comparaciones objetivas/auditivas separadas, bajo autorización futura. [I1 L217–253](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L217-L253) [I1 L309–317](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L309-L317) [I1 L374–381](https://github.com/Yasuken1986/G-mini_v2/blob/9025a4e951763216c53e8af00cd30da59b5886ac/public/investigaciones/Investigacion_1_Promedios_y_Ponderaciones.md#L374-L381) |

**Precauciones transversales de cita:** la auditoría ubica la cláusula del piso de I4 en §4, riesgo 1; conserva la salvedad de AP-3 sobre Tukey con $K=3$ heterogéneo (peso nulo especialmente si $\mathrm{MAD}=0$ fuerza $\hat{\sigma}=\sigma_{\min}$); y atribuye AP-4 a la combinación de suavizados o pesos dinámicos rápidos de I3 e I4. Se registran como precisiones de lectura, sin incorporarlas al contrato de I1 ni corregir los documentos citados. [ARENA L120–142](https://github.com/Yasuken1986/SDV-SDI_SGM_CODERABBIT_LAB/blob/47428e839ad42ab3e12861785486ab7d029989f9/auditorias/continuidad/AUDITORIA_ARENA_CR_01_2.md#L120-L142)

**Estado de la entrega:** ficha documental pendiente de auditoría de Cris y decisión de Will. No se ejecutaron pruebas, motores ni procesamiento de audio.
