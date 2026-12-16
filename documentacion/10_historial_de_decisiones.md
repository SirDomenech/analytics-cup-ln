# 10. Historial de decisiones

Este documento recoge, en orden, cómo se construyó el análisis: qué se decidió, por qué y qué efecto tuvo. Sirve para saber qué reglas se fijaron después de ver datos (y leer los p-valores como exploratorios) y para no repetir caminos ya descartados.

## Punto de partida

El análisis anterior (todavía en `entrega/analytics_cup_roles.ipynb`) medía roles con otra lógica: residuo de calidad del tiro, "ayuda buena", "last" y ventaja de rebote. Decidimos rehacerlo desde un marco teórico de entrenador: roles, fases y tareas.

## Etapa 1: definir el marco

| # | Decisión | Por qué |
|---|---|---|
| 1 | Roles: Next (siguiente defensor a la bola), Goalkeeper (recoge la caída), Last (lado contrario) | Es el lenguaje con el que se entrena la defensa del show. |
| 2 | Lado de la jugada = hacia donde saldría el manejador al usar el bloqueo | Define qué es "lado fuerte" para el Next. |
| 3 | El Next siempre en el lado de la jugada; si no hay, "sin Next" | Mejor reconocer que no hay Next que forzarlo. |
| 4 | Sin Next, el Last es el más cercano al aro; empates (< 1 pie) al más cercano al aro | Regla simple y defendible. |
| 5 | Fase 1 = 2c2 hasta el primer pase fuera; Fase 2 = balón fuera; Fase 3 = tiro y rebote | Cada fase tiene un objetivo defensivo distinto. |
| 6 | La Fase 1 se pierde si el receptor del pase fuera tira, rebasa, triangula o pasa a la esquina del lado | "Que la bola no llegue a la esquina ni la triangulen; o la tiene el mismo, o vuelve al manejador". |
| 7 | La Fase 2 acaba cuando muere la ventaja (vuelve al manejador, esquina sin continuación, tiro, pérdida, nuevo bloqueo) | La ventaja tiene que poder morir. |
| 8 | Solo show | Es la cobertura con datos suficientes. |

## Etapa 2: primera versión del análisis

| # | Decisión | Efecto |
|---|---|---|
| 9 | El aro se toma del tracking, no de los eventos (que van normalizados y con el eje y invertido) | Las distancias al aro dejaron de salir de unos 60 pies. |
| 10 | El lado de la jugada se mide 1 s antes del bloqueo | Bloqueos sin Next: de 165 a 214; lado más estable. |
| 11 | El Next no puede ser el defensor de un atacante en la esquina (en lugar de poner una distancia máxima) | Next más coherente. |
| 12 | Tarea del defensor del bloqueador: que el manejador no pase la línea vertical del bloqueo hacia el lado del bloqueo, ni avance hacia el aro, ni pueda dar el pase directo al bloqueador | El show se hace para que el balón no avance hacia el lado del bloqueo. |
| 13 | El defensor del bloqueador fallaba demasiado (77 % siguiendo el balón; 62 % siguiendo al manejador) | Se cambió a: cruza la línea **y** penetra desde el bloqueo (`drive` con `category = pick`) o pasa al bloqueador. Fallo en 137 de 608. |
| 14 | Fase 2, "aguantar el 1c1" para todos los roles: su atacante toca la pintura botando | El Next solo falla si le rebasan, no por cualquier recepción. |
| 15 | Caída: antes de que recupere el defensor del bloqueador es culpa del Last; después, del defensor del bloqueador | El Last tiene que aguantar ese espacio hasta que llegue. |
| 16 | Toques de pintura sin responsable: se analizó su origen. Si viene de un pase del manejador, culpa de quien le dejó llegar en la Fase 1 | Se redujeron los toques sin responsable. |

## Etapa 3: estadística, Fase 2 y bola de nieve

| # | Decisión | Efecto |
|---|---|---|
| 17 | Errores agrupados por partido e IC por remuestreo de partidos | Las acciones de un partido no son independientes. |
| 18 | Las tareas de la Fase 2 son circulares: no se prueban, solo se atribuyen | Evita resultados "perfectos" por construcción. |
| 19 | La Fase 2 se valida con sus consecuencias (puntos, faltas, tiros) | El fracaso de la Fase 2 cuesta +0,38 puntos. |
| 20 | Fracaso de la Fase 2 = toque de pintura **o** tiro liberado | El tiro liberado es el peor desenlace (+0,72 puntos). |
| 21 | Tesis de la bola de nieve: una ventaja lleva a otra | Show roto → ayuda forzada → distancia en la recepción → toque o tiro liberado → puntos. |
| 22 | Primer responsable = el primer fallo de toda la acción | Quita ruido: culpa a quien abre la cadena. |
| 23 | Rompen el bloqueo y tira el manejador: defensor del bloqueador. Canasta en la continuación: Goalkeeper. Pase a la esquina del lado: Next; a la espalda: Last | Reglas de atribución de los cierres. |
| 24 | Se congelan las reglas (sección 9 de `marco_teorico.md`, versión 1) | Éxito F1 45 %, F2 60 %, 380 de 608 acciones con fracaso. |

## Etapa 4: contar todas las ventajas y medir mejor (versión 2)

| # | Decisión | Por qué / efecto |
|---|---|---|
| 25 | Contar todas las ventajas de la acción, no solo el fracaso | Para ver la bola de nieve en una red de ventajas. |
| 26 | "No recupera a tiempo" por grados: solo es fallo si se aprovecha | "Si llegas tarde pero no hay ventaja, ha ganado la defensa". Pasó de 97 a 35 (+10 en Fases 2 cortas). Tarde sin coste: la defensa pierde la F2 solo el 16 %. |
| 27 | Separar ventaja y desenlace | Antes, con 0 ventajas la defensa casi nunca perdía: era circular. |
| 28 | "Gana la línea" y "pase limpio" solo cuentan si se aprovechan | Pase limpio: 85 de 112 aprovechados. |
| 29 | Fases 2 de menos de 1,5 s: se mide en el momento decisivo; si no, neutra | 87 acciones no tenían medida. |
| 30 | "Gana la línea" solo si tira el manejador u obliga a ayudar (no por el pase al bloqueador, que ya es fallo del defensor del balón) | Evita contar dos veces la misma ventaja. 137 → 60. |
| 31 | Tiro contestado en la Fase 1 = éxito de la defensa | El 86 % de las derrotas sin ventaja eran tiros contestados de calidad baja. |
| 32 | Contestado = solo `plus` o `blocked`; `average` es fracaso | `average` deja 1,03 puntos por tiro, al nivel del tiro medio. Éxito F1: 45 % → 67 %. |

## Etapa 5: PoA

| # | Decisión | Por qué / efecto |
|---|---|---|
| 33 | PoA: coeficiente de cada ventaja = puntos que añade, con ridge sobre todas las ventajas a la vez y penalización por validación cruzada por partido | Pone precio a cada acción concreta. |
| 34 | El PoA se muestra por acción concreta, no por rol | "No me refería tanto al rol, sino a la acción concreta". |
| 35 | No se restringen los coeficientes a ≥ 0 | Un negativo puede ser una pista; se investiga antes de forzarlo. |
| 36 | El objetivo del PoA pasa de puntos reales a puntos esperados | Quita el azar de meter o fallar: mejora la predicción del 2 % al 5 % y hay 4 ventajas con IC positivo en vez de 2. |
| 37 | "Le rebasan" (`blowby` del defensor del balón) deja de ser ventaja | 11 de 12 acciones sin puntos; el tracking confirma que rebasa, pero la ventaja muere en la ayuda. |

## Etapa 6: etiquetas de SkillCorner y tiros

| # | Decisión | Por qué / efecto |
|---|---|---|
| 38 | Contrastar `contestLevel`, `blowby` y `shotQuality` con el tracking | Dejar de depender de etiquetas sin definición pública (ver [08_etiquetas_skillcorner.md](08_etiquetas_skillcorner.md)). |
| 39 | Probar tres criterios de tiro bien defendido en la Fase 1 | El PoA no cambia con ninguno: es robusto. Se mantiene `plus`/`blocked`. |
| 40 | En la Fase 2, el triple `average` cuenta como tiro liberado | Vale lo mismo que un `light` (1,08 frente a 1,09 puntos esperados). |
