# 7. PoA (points of attack)

## 7.1 Qué es

El PoA de una ventaja son **los puntos que añade a la acción** frente a la misma acción sin esa ventaja. El PoA de una acción es la suma del PoA de las ventajas que gana el ataque en ella.

Sirve para poner precio a cada error concreto ("un pase limpio al bloqueador cuesta 0,28 puntos") y comparar errores que ocurren con frecuencias muy distintas.

## 7.2 Estimación (`poa.py`)

1. **Variables.** Para cada acción, un indicador 0/1 por cada tipo de ventaja (rol + motivo) que aparece al menos una vez en su `secuencia`. Los desenlaces no cuentan (ver [05_atribucion_y_desenlaces.md](05_atribucion_y_desenlaces.md)).
2. **Objetivo: puntos esperados de la acción.** Calidad del primer tiro tras el bloqueo (`shotQuality` / 100 × 2 o 3) más los tiros libres anotados de la posesión desde el bloqueo. Sin tiro, 0.
   - Se usan puntos esperados y no anotados para quitar el azar de meter o fallar.
   - Con puntos anotados, la mejora de predicción sobre la media era del 2 %; con esperados, del 5 %. Con anotados había 2 ventajas con IC positivo; con esperados, 4.
3. **Modelo: regresión ridge** con intercepto sin penalizar. Todas las ventajas entran a la vez, así que cada coeficiente es el efecto propio de esa ventaja, descontando las que suele traer consigo. La penalización encoge hacia 0 las ventajas con pocos casos.
4. **Penalización (λ)** elegida por validación cruzada dejando un partido fuera, entre 0, 1, 2, 5, 10, 20, 50 y 100. Elegida: **λ = 10**.
5. **Intervalos del 95 %:** remuestreo de partidos, 2.000 repeticiones, semilla 2026.
6. **No se restringen los coeficientes a ≥ 0.** Un negativo puede ser una pista: así se descubrió que "le rebasan" no era una ventaja real.

## 7.3 Validación

Error cuadrático medio prediciendo los puntos esperados de cada partido con el resto:

| Modelo | Error |
|---|---|
| Solo la media | 0,530 |
| Contar ventajas | 0,503 |
| PoA | 0,504 |

El PoA predice un 5 % mejor que la media, igual que contar ventajas. Una sola acción tiene mucho azar, así que **el PoA sirve para poner precio a cada ventaja, no para predecir**. La correlación entre el PoA de cada acción y sus puntos esperados es 0,29.

## 7.4 Robustez al criterio de tiro bien defendido

El criterio de tiro bien defendido en la Fase 1 cambia qué acciones se pierden, y con ello algunas ventajas. Se probaron tres (`CRITERIO_TIRO`):

| Criterio | Regla | PoA pase limpio | PoA Next | PoA Goalkeeper | Error del PoA |
|---|---|---|---|---|---|
| `nivel` (vigente) | `plus` o `blocked` | +0,28 | +0,31 | +0,24 | 0,504 |
| `nivel_tipo` | Además `average` de 2 | +0,28 | +0,31 | +0,24 | 0,504 |
| `valor` | Puntos esperados del tiro por debajo de la media de los 10 partidos | +0,29 | +0,31 | +0,23 | 0,503 |

**El PoA es prácticamente idéntico con los tres.** Tiene sentido: el PoA se mide sobre los puntos esperados de la acción, no sobre si la fase se gana o se pierde. El criterio solo cambia el porcentaje de éxito de la Fase 1.

## 7.5 Resultados

Ver la tabla completa en [09_resultados.md](09_resultados.md). Las cuatro ventajas con intervalo claramente por encima de 0:

| Ventaja | Rol | Veces | PoA [IC 95 %] |
|---|---|---|---|
| Su atacante recibe el pase fuera y ataca | Next | 23 | +0,31 [+0,04; +0,62] |
| Pase limpio al bloqueador | Defensor del balón | 80 | +0,28 [+0,15; +0,41] |
| El manejador asiste desde la pintura | Defensor del bloqueador | 6 | +0,25 [+0,01; +0,55] |
| El bloqueador recibe solo en la pintura | Goalkeeper | 29 | +0,24 [+0,04; +0,49] |

## 7.6 Límites

- Las ventajas raras (menos de 15 casos) tienen intervalos anchos; en el HTML salen en cursiva.
- El PoA mide asociación dentro de 10 partidos, no causa.
- La calidad del tiro es de SkillCorner; está calibrada (ver [08_etiquetas_skillcorner.md](08_etiquetas_skillcorner.md)) pero su fórmula no es pública.
