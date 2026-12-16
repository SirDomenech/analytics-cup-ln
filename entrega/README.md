# Defender el bloqueo con show: roles, fases y el precio de cada ventaja

Analytics Cup 2.0 · Baloncesto (ACB 2025-26) · 10 partidos de SkillCorner

## Pregunta

Cuando una defensa sale en show al bloqueo directo, ¿dónde pierde la acción, quién la pierde y cuántos puntos cuesta cada error? Para responderlo convertimos el lenguaje de pizarra de un entrenador (roles, fases y tareas) en reglas que se miden con tracking, y ponemos precio en puntos a cada ventaja que gana el ataque.

## Datos

Solo los datos de SkillCorner del concurso: tracking a 25 fps y eventos de 10 partidos de la ACB 2025-26. Analizamos los 615 bloqueos directos defendidos con show; 608 tienen los cinco roles asignables. No usamos datos externos.

## Marco

**Roles.** Además de los dos defensores del 2c2 (el del manejador y el del bloqueador), los tres defensores restantes reciben un rol en el momento del bloqueo:
- **Next:** el defensor del lado de la jugada cuyo atacante está más cerca del manejador. Niega el pase al lado y el 1c1 de su atacante.
- **Goalkeeper:** el más cercano a la línea entre el bloqueador y el aro. Recoge la caída del bloqueador.
- **Last:** el que queda, en el lado contrario. Niega el pase a la espalda.

**Fases.**
1. **Fase 1 (2c2):** desde el bloqueo hasta el primer pase fuera del 2c2. La defensa gana si el 2c2 muere, si fuerza un tiro bien defendido o si el receptor del pase fuera no consigue nada en su primera acción.
2. **Fase 2 (balón fuera):** hasta que muere la ventaja. La defensa gana si no hay toque de pintura ni tiro liberado (sin oposición, o un triple con contestación media, que vale lo mismo).
3. **Fase 3 (tiro):** el rebote. Queda fuera de este análisis.

**Tareas y ventajas.** Cada rol tiene tareas concretas; cuando falla una, el ataque gana una ventaja. Solo cuenta si el ataque la aprovecha. Por ejemplo, que el defensor del bloqueador llegue tarde solo es fallo si el bloqueador recibe solo, el Last tiene que salir a la caída o llega el toque de pintura mientras sigue lejos. El desenlace (tiro, toque, tiro liberado) no cuenta como ventaja: sirve para saber quién lo concede.

**PoA (points of attack).** Cada tipo de ventaja vale los puntos que añade a la acción frente a la misma acción sin ella. Se estima con una regresión ridge de los puntos esperados de la acción (calidad del tiro de SkillCorner × 2 o 3, más tiros libres anotados) sobre todas las ventajas a la vez. La penalización se elige dejando un partido fuera.

**Estadística.** Errores agrupados por partido e intervalos del 95 % por remuestreo de partidos (2.000 repeticiones).

## Resultados

**1. El show aguanta dos de cada tres veces en el 2c2, pero sufre con el balón fuera.** La defensa gana la Fase 1 en el 67 % de los bloqueos y la Fase 2 solo en el 44 %. En total, 281 de 608 acciones (46 %) acaban con ventaja clara del ataque.

**2. El show se pierde por el pase al bloqueador, no por la línea.**

| Ventaja | Rol que falla | Veces | PoA (puntos) [IC 95 %] |
|---|---|---|---|
| Su atacante recibe el pase fuera y ataca | Next | 23 | **+0,31** [+0,04; +0,62] |
| Pase limpio al bloqueador | Defensor del balón | 80 | **+0,28** [+0,15; +0,41] |
| El manejador asiste desde la pintura | Defensor del bloqueador | 6 | **+0,25** [+0,01; +0,55] |
| El bloqueador recibe solo en la pintura | Goalkeeper | 29 | **+0,24** [+0,04; +0,49] |
| Pase a la espalda | Last | 10 | +0,20 [−0,05; +0,41] |
| El manejador gana la línea del bloqueo | Defensor del bloqueador | 60 | +0,06 [−0,08; +0,19] |
| El defensor del bloqueador no recupera a tiempo | Defensor del bloqueador | 58 | +0,12 [−0,01; +0,25] |

El pase limpio al bloqueador es el error más frecuente con un coste claro: además de sumar 0,28 puntos, baja el éxito de la Fase 1 del 69 % al 52 % (p = 0,004). Ganar la línea, en cambio, apenas vale puntos por sí solo. Los fallos de la ayuda (Next, Goalkeeper) ocurren menos, pero cuestan tanto o más. El PoA es el mismo con tres criterios distintos de tiro bien defendido: no depende de esa decisión.

**3. Las ventajas se encadenan como una bola de nieve.**

| Ventajas del ataque en la acción | Acciones | La defensa gana | Puntos esperados por acción |
|---|---|---|---|
| 0 | 381 | 65 % | 0,63 |
| 1 | 150 | 39 % | 0,89 |
| 2 | 53 | 32 % | 1,14 |
| 3 o más | 24 | 8 % | 1,13 |

Romper el show obliga a ayudar a un defensor de fuera del 2c2 (+43 puntos porcentuales, p < 0,001), y cada eslabón más que gana el ataque suma 0,26 puntos (p = 0,008). Perder la Fase 2 cuesta +0,64 puntos por acción (p = 0,001).

**4. La cadena se bifurca en la recepción.** Cada 5 pies más de espacio en la recepción del pase fuera suben el tiro liberado 20 puntos porcentuales y bajan el toque de pintura 16. El tiro liberado es el peor desenlace: +0,72 puntos por acción (p = 0,003).

**5. Llegar tarde no es fallo si nadie lo castiga.** Cuando el defensor del bloqueador llega tarde y el ataque no lo aprovecha, la defensa pierde la Fase 2 el 27 % de las veces; cuando lo aprovecha, el 83 %.

## Qué miden las etiquetas de SkillCorner

El análisis usa tres etiquetas de SkillCorner sin definición pública. Las contrastamos con medidas propias del tracking (1.431 tiros y 659 penetraciones):
- **Nivel de contestación** (decide si un tiro de la Fase 1 está bien defendido: `plus` o `blocked`). La distancia del defensor más cercano, si está entre el tirador y el aro y el tipo de tiro lo reproducen en el 73 % de los casos (AUC 0,80 en partidos no vistos).
- **Blowby.** En el 85 % de los casos el manejador acaba más cerca del aro que su defensor (42 % sin la etiqueta). Pero esas penetraciones acaban igual que el resto, así que no las contamos como ventaja.
- **Calidad del tiro.** Está calibrada: los tiros con calidad media de 22 entran el 20 % de las veces y los de 74, el 73 %.

## Limitaciones

- **Diez partidos.** Son tendencias para entrenar la defensa, no conclusiones sobre la liga. El PoA de las ventajas raras (menos de 15 casos) es poco preciso.
- **Asociación, no causa.**
- **Reglas exploratorias.** Varias reglas se fijaron después de ver los datos (entre ellas, qué tiro cuenta como bien defendido y cuándo una ventaja se aprovecha). Los p-valores deben leerse como exploratorios.
- **Circularidad en la Fase 2.** Las tareas de la Fase 2 se definen por el toque de pintura o el tiro liberado, igual que el fracaso de la fase. Sirven para atribuir responsabilidades, no como prueba.
- **El PoA pone precio, no predice.** Predice los puntos esperados de partidos no vistos solo un 5 % mejor que la media, porque una sola acción tiene mucho azar.
- **No medimos manos, altura ni postura.**

## Reproducibilidad

Los scripts están en `analisis_marco/` y usan Python 3.11 con pandas, numpy y scipy. El tracking no está en el repositorio; se descarga de SkillCorner Open Data.

```
py -3.11 marco_pipeline.py <eventos> <tracking> <salida>        # roles, fases, tareas, ventajas
py -3.11 poa.py <eventos> <salida>/shows_roles_fases.csv <salida>
py -3.11 estadistica.py <salida>/shows_roles_fases.csv
py -3.11 fase2_profundo.py <eventos> <tracking> <salida>/shows_roles_fases.csv
py -3.11 cadena.py <eventos> <tracking> <salida>/shows_roles_fases.csv <salida>/shows_roles_fases_fase2.csv
py -3.11 etiquetas.py <eventos> <tracking> <salida>
py -3.11 red_ventajas.py <eventos> <salida>/shows_roles_fases.csv red_ventajas.html <salida>/poa_coeficientes.csv
```

Las reglas completas y todos los resultados están en `marco_teorico.md` (sección 9) y, con todo el detalle del procedimiento y el historial de decisiones, en la carpeta `documentacion/`. Los diagramas interactivos son `analisis_marco/red_ventajas.html` (red de ventajas por fases, con el PoA) y `analisis_marco/flujo_ventajas.html` (quién falla primero y cómo pierde la defensa).

El cuaderno `analytics_cup_roles.ipynb` reproduce todas las cifras de este documento llamando a esos scripts (`executed_roles.ipynb` es la versión ya ejecutada). Indica la carpeta del tracking con la variable de entorno `SC_TRACKING`; los resultados intermedios se guardan en `resultados/`.
