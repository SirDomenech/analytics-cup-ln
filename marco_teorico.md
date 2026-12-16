# Marco teórico: defensa del bloqueo directo con show

> Documento de trabajo. **La versión vigente de las reglas y los resultados está en la sección 9 (reglas congeladas).** Las secciones 5 a 8 recogen el proceso: sus cifras corresponden a versiones anteriores de las reglas.

**Alcance:** este marco se aplica solo a la defensa del bloqueo directo con **show**, que es la cobertura de la que tenemos datos suficientes en los 10 partidos de SkillCorner. Otras coberturas (ice, blitz, drop) quedan fuera.

## 1. Roles defensivos

| Rol | Tipo | Tarea principal |
|---|---|---|
| **Defensor del balón** | On ball | Hedge and plug. Ensuciar la línea de pase. Aguantar el 1c1. |
| **Defensor del bloqueador** | On ball | Frenar el avance (el balón no pasa la línea del bloqueo) y recuperar. |
| **Next** | Off ball | Negar el skip pass. Negar el extra pass, aguantar el 1c1 y ensuciar la triangulación. |
| **Goalkeeper** | Off ball | Recoger la caída a una altura considerable. Conseguir la recuperación si el balón llega a la esquina. |
| **Last** | Off ball | Goalkeeper del lado contrario. Bascular si el balón llega a la esquina. |

### Asignación de los roles off ball

**Definición conceptual:**
- **Next:** el siguiente defensor a la bola.
- **Goalkeeper:** quien recoge la caída.
- **Last:** el que está en el lado contrario.

**Regla medible:** en el momento del bloqueo, entre los tres defensores que no defienden ni al manejador ni al bloqueador:
1. **Lado de la jugada:** el lado hacia el que debería salir el manejador si usa el bloqueo, según la orientación del bloqueo (de qué lado del manejador se coloca el bloqueador). Se fija por la colocación, no por lo que hace después el manejador: si rechaza el bloqueo, el lado de la jugada no cambia. Vale también para los bloqueos centrales.
2. **Next:** el defensor cuyo atacante está más cerca del manejador, a distancia de pase. El Next está **siempre en el lado de la jugada**. Un defensor del lado contrario no puede ser Next, aunque su atacante sea el más cercano al balón.
3. **Goalkeeper:** de los dos restantes, el que está más cerca de la línea entre el bloqueador y el aro (la línea de caída).
4. **Last:** el que queda, en el lado contrario.

**Empates:** si dos defensores optan al mismo rol (Next o Goalkeeper) a distancias parecidas, el rol es para el **más cercano al aro**. Hay empate cuando la diferencia de distancia es de **menos de 1 pie**.
**Sin defensor en el lado de la jugada:** si los tres defensores off ball están en el lado contrario, no hay Next. La jugada no se descarta: se registra como **"sin Next"** y se analiza igual. El Goalkeeper se asigna según el paso 3. De los dos que quedan, el **Last es el más cercano al aro**. El tercero queda **sin rol** asignado en esa jugada.

**Medición del lado de la jugada:** el archivo de bloqueos de SkillCorner (`docs/picks.md`) no trae ningún campo de orientación ni de lado. Se calcula con el tracking: la posición del bloqueador respecto al manejador **1 segundo antes del bloqueo** (ver sección 5).

## 2. Fases

### Fase 1. Bloqueo (2c2)

**Objetivo:** negar la circulación después del 2c2 y retrasar la finalización.

**Éxito defensivo en la Fase 1.** La defensa gana la fase si ocurre una de estas dos cosas:
- **A. El 2c2 muere:** no hay pase fuera del 2c2 ni finalización (tiro del manejador o del bloqueador). El ataque tiene que reorganizarse.
- **B. El pase fuera llega neutralizado:** hay pase fuera del 2c2, pero el receptor no gana ventaja o la circulación no continúa.

El ataque gana la fase si finaliza dentro del 2c2, o si el pase fuera genera una ventaja que sigue la circulación.

**No ganar ventaja:** el receptor no tira y no rebasa a su defensor con el balón. Medida: el defensor sigue entre el receptor y el aro.

**La circulación no sigue:** el balón no llega a la esquina del lado hacia el que va, ni se triangula para ponerla en manos del bloqueador. Es decir, o la sigue teniendo el receptor o vuelve al manejador del bloqueo.

**Cuándo se evalúa B.** No hay ventana de tiempo fija. B se evalúa con la primera acción del receptor del pase fuera del 2c2, y se cierra en cuanto el receptor deja de tener el balón:
- **Gana el ataque** si el receptor tira, rebasa a su defensor, pasa a la esquina del lado al que va la bola o triangula con el bloqueador.
- **Gana la defensa** si el receptor devuelve el balón al manejador del bloqueo, o si su posesión termina sin ninguna de las acciones anteriores.

Si el receptor pasa a cualquier otro jugador (lado contrario, jugador ajeno a la jugada), la Fase 1 cuenta como **éxito defensivo**. La defensa ya ha cubierto las primeras opciones del ataque: el 1c1 del manejador, el pase al bloqueador y el pase al siguiente para triangular. Lo que pase después se evalúa en la **Fase 2**.

| Rol | Tarea |
|---|---|
| Defensor del bloqueador (on ball) | Conseguir que el balón no pase de la línea del bloqueo. |
| Defensor del balón (on ball) | Ensuciar la línea de pase al short roll. Aguantar el 1c1. |
| Next (off ball) | Negar el skip pass. |
| Last (off ball) | Negar la línea de pase a la espalda. |
| Goalkeeper (off ball) | Recoger la caída a una altura considerable. Negar o ensuciar la recepción del short roll. |

**Cumplimiento de la tarea en la Fase 1.** Cada rol **falla** su tarea si ocurre lo siguiente:

| Rol | Falla si… |
|---|---|
| Defensor del bloqueador | El manejador pasa la línea del bloqueo en horizontal (cruza al otro lado del bloqueador, en el sentido hacia el que sale) **y además** avanza hacia el aro o puede dar el pase directo al bloqueador. |
| Defensor del balón | Hay un pase limpio al bloqueador (short roll) o el manejador le rebasa en el 1c1. |
| Next | Hay un pase directo a la esquina, sin pasar por el atacante del Next. O bien el atacante del Next recibe y tira o le rebasa en el 1c1. |
| Last | Hay un pase a la espalda de la defensa. |
| Goalkeeper | El bloqueador recibe con espacio cerca del aro. |

Las medidas concretas de cada tarea y sus resultados están en la sección 5.

### Fase 2. Balón fuera de la acción (contexto colectivo)

**Inicio de la fase:** el primer pase fuera del 2c2, es decir, un pase del manejador o del bloqueador a un jugador que no participa en el bloqueo. Un pase entre el manejador y el bloqueador (por ejemplo, al short roll) no abre la Fase 2: el juego sigue en la Fase 1.

**Objetivo:** negar el toque de pintura.

**Toque de pintura:** el balón entra en la zona, botando o con un pase a un jugador que está dentro.

**Éxito defensivo en la Fase 2.** Si hay toque de pintura, la defensa fracasa, aunque no haya tiro. Si la acción termina sin toque de pintura, la defensa gana la fase.

**Fin de la Fase 2.** La fase termina cuando muere la ventaja, no después de un tiempo ni de un número de pases. Si el ataque da cinco pases y tira, ya es otra acción. La ventaja muere cuando:
- el balón llega a una esquina (cualquiera) y no tiene continuación, o
- el balón vuelve al manejador del bloqueo.

**Sin continuación en la esquina.** Se evalúa con la primera acción del jugador que recibe en la esquina:
- **Hay continuación** si tira, rebasa a su defensor, entra botando a la pintura o la pasa dentro.
- **No hay continuación** si se queda el balón, la devuelve hacia fuera o la pasa al perímetro. En ese caso termina la Fase 2.

| Rol | Tarea |
|---|---|
| Defensor del bloqueador | Recuperar. |
| Next | Negar el pase a la esquina y la triangulación interior. Aguantar el 1c1. |
| Last | Recoger la caída. |
| Goalkeeper | Posible 1c1 en la esquina. |

**Intercambio de funciones entre Goalkeeper y Last.** Es una rotación buscada. Cuando el balón sale de la acción, el Goalkeeper deja la caída y sale a la esquina, y el Last pasa a recoger la caída. Así, la protección del aro no queda vacía cuando el Goalkeeper sale.

### Fase 3. Tiro (rebote)

**Objetivo:** cambio de posesión sin canasta.

**Éxito defensivo en la Fase 3.** Después de un tiro fallado, la defensa gana la fase si consigue el **rebote defensivo** o un **saque de fondo a su favor**.

**Fracaso defensivo.** Canasta, rebote ofensivo o saque a favor del ataque.

**Posicionamiento colectivo:** se mide con la **ventaja de rebote**, que es el número de defensores menos el de atacantes (sin contar al tirador) a menos de 10 pies del aro en el momento del tiro.

## 3. Puntos abiertos

- **Decidido: rehacer el análisis según este marco.** La tabla de la sección 4 queda como referencia de lo que medía el análisis anterior.
- **Defensor del bloqueador:** resuelto (ver sección 5).

## 4. Correspondencia con el análisis anterior

El código anterior (`entrega/build_roles.py`) no usa los nombres Next ni Goalkeeper. Estos son los roles que medía:

| En el código | Definición actual | Rol equivalente en este marco |
|---|---|---|
| Ayuda (lado fuerte / lado débil) | Defensor no asignado al receptor que entra a menos de 6 pies de él entre el pase y el tiro | Sin equivalencia directa (¿Next? ¿Goalkeeper?) |
| Last | El más cercano al aro en el momento del tiro, en lado débil y a menos de 6 pies de su atacante | Funcionalmente más cerca de **Goalkeeper** |
| Ventaja de rebote | Defensores menos atacantes a menos de 10 pies del aro | Fase 3 |
| Bloqueo con pase (primer pase del base tras el bloqueo) | Incluye el pase al bloqueador | Corte entre la Fase 1 y la Fase 2. **Difiere:** en este marco, el pase al bloqueador sigue en la Fase 1 |
| Over / under, recuperación | Solo como variables o en `exploracion_previa/` | Defensor del balón y del bloqueador |

**Decidido:** rehacer el análisis según este marco (ver sección 5). Esta tabla queda como referencia de lo que medía el análisis anterior.

## 5. Análisis según el marco (primera versión)

Script: `analisis_marco/marco_pipeline.py`. Usa los eventos de SkillCorner y el tracking a 25 fps de los 10 partidos. Salida: una fila por bloqueo con show (`shows_roles_fases.csv`), con los roles asignados, el resultado de cada fase y el cumplimiento de la tarea de cada rol en la Fase 1.

### Decisiones de implementación

Detalles que el marco no fijaba y que ha resuelto el código. Todos revisados y confirmados.

1. **Lado de la jugada (confirmado).** Se toma el lado, a lo ancho de la pista, en el que está el bloqueador respecto al manejador **1 segundo antes del bloqueo**. En el frame del bloqueo que da SkillCorner (el contacto), el manejador está a 2,6 pies de mediana de la línea del bloqueador, y el ruido del tracking puede invertir el lado. Un segundo antes, la separación mediana es de 9 pies.
2. **Next "a distancia de pase" (confirmado).** Sin límite de distancia, pero un defensor cuyo atacante está en una **esquina** no puede ser Next. Esquina: a menos de unos 14 pies de la línea de fondo y a más de 17 pies del eje largo de la pista. Con esta regla, 214 de 608 bloqueos quedan sin Next.
3. **Rebasar al defensor (confirmado).** Se mide con las penetraciones que SkillCorner marca como `blowby`.
4. **Fase 1, caso A (confirmado).** Una pérdida o un pase fallado dentro del 2c2 cuentan como éxito defensivo. El 2c2 también "muere" si empieza un bloqueo nuevo en la posesión.
5. **Fase 2, esquina (confirmado).** Vale cualquier esquina, no solo la del lado de la jugada: si el balón llega a una esquina y no tiene continuación, la Fase 2 termina.
6. **Toque de pintura (confirmado).** Un toque del ataque que pasa por la zona (`key` o `ra`), o un pase recibido dentro de ella.
7. **Fase 3 (confirmado).** Se evalúa el primer tiro después del bloqueo, si llega antes de otro bloqueo. Los tiros con falta quedan fuera.
8. **Coordenadas.** Los eventos de SkillCorner van normalizados: el ataque va siempre hacia x negativo y el eje y está invertido respecto al tracking. El aro se toma del tracking.

### Primeros resultados

| | Bloqueos o tiros | Éxito defensivo |
|---|---|---|
| Bloqueos con show | 615 (608 con roles asignados, 214 sin Next) | — |
| Fase 1 | 608 | 45 % |
| Fase 2 (solo si hay pase fuera del 2c2) | 311 | 66 % |
| Fase 3 (primer tiro, sin falta) | 340 | 36 % |

**Fase 1, desglose.** De los 608 bloqueos, 164 terminan en tiro dentro del 2c2 y 114 en tiro del receptor del pase fuera. Son las dos vías principales por las que gana el ataque.

**Fase 3.** El 36 % incluye las canastas como fracaso, así que mezcla el rebote con el acierto del tiro. Para valorar el posicionamiento colectivo (ventaja de rebote) hay que mirar solo los tiros fallados.

### Tareas por rol en la Fase 1 (primera medición)

Decisiones confirmadas:
- **Línea del bloqueo:** la posición del bloqueador en el momento del bloqueo. El campo se parte con una línea vertical por ese punto. Se sigue al manejador mientras tiene el balón, hasta su primer pase. El defensor del bloqueador falla si el manejador cruza la línea **y además** avanza hacia el aro (se acerca más de 1 pie respecto a donde estaba en el bloqueo) o da el pase directo al bloqueador (pase completado, limpio o no).
- **Pase limpio al bloqueador:** el pase se completa y el bloqueador recibe sin ningún defensor a menos de 4 pies, porque nadie ha llegado a tiempo.
- **Esquina del Next:** solo la del lado de la jugada. Si el manejador sale hacia la derecha, cuenta la esquina derecha.
- **Pase a la espalda (Last):** pase completado a un atacante dentro de la pintura que no es el bloqueador.
- **Goalkeeper:** el bloqueador recibe en la pintura sin ningún defensor a menos de 4 pies.

| Rol | Bloqueos medidos | Falla la tarea | Éxito F1 si cumple | Éxito F1 si falla |
|---|---|---|---|---|
| Defensor del bloqueador | 608 | 402 (66 %) | 50 % | 43 % |
| Defensor del balón | 608 | 121 (20 %) | 49 % | 30 % |
| Next | 394 (con Next) | 32 (8 %) | 50 % | 6 % |
| Last | 608 | 10 (2 %) | 46 % | 20 % |
| Goalkeeper | 608 | 29 (5 %) | 47 % | 17 % |

Lectura provisional (descriptiva, sin pruebas estadísticas todavía):
- **Next** es el rol que más separa: cuando falla, la defensa gana la Fase 1 solo en el 6 % de los casos, frente al 50 % cuando cumple.
- **Defensor del balón:** cuando falla, el éxito baja de 49 % a 30 %.
- **Last y Goalkeeper** fallan muy pocas veces (10 y 29 casos). La diferencia es grande, pero la muestra no basta para concluir nada.
- **Defensor del bloqueador.** Cruzar la línea, sin más, no separaba: pasaba en el 79 % de los bloqueos y no cambiaba el resultado (46 % frente a 44 %). Con la condición añadida (avanza hacia el aro o puede dar el pase directo al bloqueador), falla en el 66 % y ya separa: 50 % de éxito de la Fase 1 si cumple frente a 43 % si falla. Solo entre los bloqueos en los que el manejador cruza la línea, la diferencia es mayor: 59 % si no avanza ni pasa al bloqueador, frente a 43 % si lo hace.

### Tareas por rol en la Fase 2 (primera medición)

Se mide entre el pase fuera del 2c2 y el final de la Fase 2. Los roles son los asignados en el bloqueo.

| Rol | Falla si… |
|---|---|
| Defensor del bloqueador | El bloqueador recibe sin ningún defensor a menos de 4 pies; o 1,5 s después del pase fuera su defensor sigue a más de 6 pies de él; o hay un pase a la caída **después** de que haya recuperado. |
| Next | Su atacante toca la pintura botando: un toque suyo que empieza fuera de la zona, con botes, y entra en ella. |
| Last | Hay un pase a la caída **antes** de que recupere el defensor del bloqueador, o su atacante recibe en la esquina contraria y le rebasa. |
| Goalkeeper | El jugador que recibe en la esquina le rebasa o tira sin oposición (`contested = false`). Solo se aplica si el balón llega a la esquina. |

**La caída** (triangulación interior: pase desde fuera a un jugador dentro de la pintura) es responsabilidad compartida del **Last** y del **defensor del bloqueador**. El Last mantiene el rol que tenía en el bloqueo y tiene que aguantar ese espacio hasta que llega el defensor del bloqueador. Se considera que el defensor del bloqueador ha llegado si está a menos de 6 pies del bloqueador en el momento del pase. Si el pase a la caída llega antes, falla el Last; si llega después, falla el defensor del bloqueador.

| Rol | Bloqueos medidos | Falla la tarea | Éxito F2 si cumple | Éxito F2 si falla |
|---|---|---|---|---|
| Defensor del bloqueador | 311 | 118 (38 %) | 72 % | 57 % |
| Next | 203 (con Next) | 13 (6 %) | 74 % | 0 % |
| Last | 311 | 9 (3 %) | 68 % | 0 % |
| Goalkeeper | 76 (balón en la esquina) | 14 (18 %) | 68 % | 57 % |

Lectura provisional:
- **La caída:** hay 17 pases a la caída. En 8 el pase llega antes de que recupere el defensor del bloqueador (falla el Last) y en 9 después (falla el defensor del bloqueador).
- **Defensor del bloqueador:** fallar baja el éxito de la Fase 2 de 72 % a 57 %.
- **Goalkeeper:** con 76 casos aplicables, fallar baja el éxito de 68 % a 57 %.
- **Next.** Con `blowby` no fallaba nunca: SkillCorner lo marca en solo 10 de 311 jugadas de la Fase 2. Se cambia a "su atacante toca la pintura botando": falla en 13 casos y la defensa pierde la Fase 2 en todos. Como en el Last, es circular, porque ese toque ya es el fracaso de la fase.
- **Circularidad.** Las tareas de Next y Last en la Fase 2 incluyen un toque de pintura, así que su relación con el éxito de la fase es automática. Para valorar estos roles en la Fase 2 sirve más **cuántas veces fallan** y **qué parte de los toques de pintura explica cada uno** que la diferencia de éxito.
- **Last en la Fase 2 (decidido):** mantiene el rol asignado en el bloqueo, aunque el balón cambie de lado.

**Qué rol falla en cada toque de pintura.** Hay 105 jugadas con toque de pintura en la Fase 2 (fracaso defensivo). Una jugada puede tener más de un rol que falla:

| Rol | Toques de pintura en los que falla |
|---|---|
| Defensor del bloqueador | 51 (49 %) |
| Next | 13 (12 %) |
| Last | 9 (9 %) |
| Goalkeeper | 6 (6 %) |
| Ningún rol falla | 39 (37 %) |

En 39 de los 105 toques de pintura no falla ningún rol según estas reglas. Esos toques vienen de acciones que el marco todavía no asigna a nadie: por ejemplo, la penetración de un atacante que no es del Next o un pase a la pintura desde dentro.

### Origen de los toques de pintura sin rol responsable

Script: `analisis_marco/origen_toques_pintura.py`. Se analiza el primer toque de pintura de cada una de las 39 jugadas.

| Quién toca la pintura | Entra botando | Entra sin botar | Recibe dentro | Total |
|---|---|---|---|---|
| Atacante del Goalkeeper | 11 | 2 | 3 | 16 |
| Atacante del Last | 10 | 1 | 0 | 11 |
| Manejador | 5 | 0 | 0 | 5 |
| Atacante sin rol | 5 | 0 | 0 | 5 |
| Atacante del Next | 0 | 2 | 0 | 2 |
| **Total** | **31** | **5** | **3** | **39** |

Lectura:
- **31 de los 39 son penetraciones a bote.** Las hacen sobre todo los atacantes del Goalkeeper (11) y del Last (10). En la Fase 2, el marco solo les pide a estos dos roles el 1c1 en una esquina, así que una penetración desde el ala o el centro no se atribuye a nadie.
- **El manejador vuelve a penetrar en 5.** El defensor del balón no tiene tarea en la Fase 2.
- **19 de las 39 jugadas son "sin Next".** En ellas, el defensor que estaría más cerca del balón no tiene rol (o es Last o Goalkeeper sin esa tarea), y su atacante puede penetrar sin que falle nadie.
- **Decidido:** todos los defensores tienen en la Fase 2 la tarea de **aguantar el 1c1**: falla quien deja que su atacante toque la pintura botando. Se añade también al defensor del balón y al defensor sin rol.

**Con el 1c1 para todos** (105 toques de pintura; una jugada puede tener varios roles que fallan):

| Rol | Fallos en la Fase 2 | Toques de pintura en los que falla | Éxito F2 si cumple | Éxito F2 si falla |
|---|---|---|---|---|
| Defensor del bloqueador | 118 de 311 | 51 | 72 % | 57 % |
| Defensor del balón | 10 de 311 | 10 | 68 % | 0 % |
| Next | 13 de 203 | 13 | 74 % | 0 % |
| Last | 29 de 311 | 29 | 73 % | 0 % |
| Goalkeeper | 30 de 311 | 22 | 70 % | 27 % |
| Sin rol | 8 de 108 | 8 | 66 % | 0 % |
| Ningún rol falla | — | 8 | — | — |

**Los 8 toques restantes, uno a uno:**
- **2 son penetraciones del atacante del Next** que SkillCorner registra como penetración pero con 0 botes en el toque. Es una incoherencia de los datos: deberían contar como fallo del Next en el 1c1.
- **6 son recepciones sin bote que acaban en la pintura.** El atacante (del Goalkeeper en 5, del Last en 1) recibe cerca de la zona (esquina corta, poste medio) o dentro, y entra o finaliza sin botar. En 4 de ellos el pase sale del manejador **desde dentro de la pintura**, es decir, el manejador ya había penetrado en el 2c2. Estos pases no cuentan como caída porque la regla solo considera los pases desde fuera de la zona.

**Ajustes decididos:**
1. Una penetración registrada por SkillCorner cuenta como 1c1 perdido aunque el toque tenga 0 botes.
2. Si el manejador pasa **desde dentro de la pintura** y el receptor toca la zona, el responsable es el defensor del balón o el del bloqueador, porque se ha permitido que el manejador llegue a la pintura. Se decide con la Fase 1: si allí falló el defensor del bloqueador, se le asigna a él; si falló el defensor del balón, a él; si fallaron los dos o ninguno, a los dos.

3. **Ayuda provocada por el manejador.** Si en la Fase 1 el manejador ganó al defensor del bloqueador y un pase suyo acaba en toque de pintura, el fallo es del defensor del bloqueador: su error obligó a ayudar a otro defensor (por ejemplo, el Goalkeeper se hunde a por la caída y su atacante recibe solo).
4. **Recepción en la pintura** (pase a la espalda del Last, caída, recepción del bloqueador del Goalkeeper): se decide por **dónde empieza el toque del receptor**, no por la región del evento de pase. Motivo: SkillCorner sitúa a veces en la "esquina corta" un corte por la línea de fondo que, según el tracking, se recibe a 4 pies del aro.

**Atribución final de los 105 toques de pintura de la Fase 2:**

| Rol | Fallos en la Fase 2 | Toques de pintura en los que falla | Éxito F2 si cumple | Éxito F2 si falla |
|---|---|---|---|---|
| Defensor del bloqueador | 138 de 311 | 71 | 80 % | 49 % |
| Defensor del balón | 12 de 311 | 12 | 69 % | 0 % |
| Next | 15 de 203 | 15 | 74 % | 0 % |
| Last | 32 de 311 | 32 | 74 % | 0 % |
| Goalkeeper | 30 de 311 | 22 | 70 % | 27 % |
| Sin rol | 8 de 108 | 8 | 66 % | 0 % |
| Ningún rol falla | — | 0 | — | — |

Todos los toques de pintura de la Fase 2 tienen ya al menos un rol responsable. Una jugada puede tener varios.

**Con los ajustes 3 y 4 cambia también la Fase 1:** el Last pasa de 9 a 10 fallos (el corte por la línea de fondo) y el Goalkeeper de 16 a 29 (recepciones del bloqueador en la pintura que la región del pase situaba fuera).

## 6. Pruebas estadísticas

Script: `analisis_marco/estadistica.py`.

**Método.** Para cada tarea, un modelo de probabilidad lineal: éxito de la fase según si el rol falla la tarea (0/1). El coeficiente es la diferencia de éxito entre fallar y cumplir, en puntos porcentuales (pp). Los errores están agrupados por partido, con t de 9 grados de libertad porque hay 10 partidos. Los intervalos de confianza del 95 % salen de remuestrear partidos (2.000 repeticiones). Después, un modelo conjunto con todas las tareas a la vez.

**Tareas circulares.** Si el fallo de una tarea es por definición el fracaso de la fase, la prueba no informa. Se señalan y, cuando se puede, se prueba por separado la parte que no es circular.
- **Fase 1:** el Next completo es circular, porque incluye que su atacante reciba y tire, que ya es un fracaso de la fase. Se prueba aparte el pase directo a la esquina.
- **Fase 2:** son circulares el defensor del balón, el Next, el Last, el defensor sin rol, el defensor del bloqueador completo y el Goalkeeper completo, porque sus fallos incluyen toques de pintura. Se prueban aparte la recuperación del defensor del bloqueador y el 1c1 del Goalkeeper en la esquina.

### Fase 1 (608 bloqueos, éxito medio 45 %)

| Tarea | Fallos | Éxito si cumple → si falla | Diferencia [IC 95 %] | p |
|---|---|---|---|---|
| Defensor del bloqueador | 402 | 50 % → 43 % | −6,5 pp [−14,6; +2,2] | 0,19 |
| **Defensor del balón** | 121 | 49 % → 30 % | **−19,3 pp [−26,3; −13,4]** | **< 0,001** |
| Next: pase directo a la esquina | 9 | 47 % → 22 % | −24,5 pp [−46,5; +0,6] | 0,07 |
| Last | 10 | 46 % → 20 % | −25,7 pp [−46,8; −0,9] | 0,08 |
| **Goalkeeper** | 29 | 47 % → 17 % | **−29,4 pp [−41,0; −16,8]** | **0,001** |
| *Next completo (circular)* | 32 | 50 % → 6 % | −43,5 pp | — |

**Modelo conjunto** (608 bloqueos; sin el Next, que solo existe en 394):

| Tarea | Diferencia [IC 95 %] | p |
|---|---|---|
| Defensor del bloqueador | −5,1 pp [−13,2; +3,6] | 0,31 |
| **Defensor del balón** | **−14,2 pp [−22,5; −6,7]** | **0,006** |
| Last | −23,9 pp [−46,0; +2,8] | 0,10 |
| Goalkeeper | −17,2 pp [−30,5; −0,6] | 0,05 |

### Fase 2 (311 bloqueos con pase fuera, éxito medio 66 %)

| Tarea | Fallos | Éxito si cumple → si falla | Diferencia [IC 95 %] | p |
|---|---|---|---|---|
| Defensor del bloqueador: recuperación | 112 | 70 % → 60 % | −10,0 pp [−18,4; +0,2] | 0,07 |
| Goalkeeper: 1c1 en la esquina | 14 de 76 | 68 % → 57 % | −10,6 pp [−38,6; +17,9] | 0,47 |

Las demás tareas de la Fase 2 son circulares: su fallo implica un toque de pintura y, por tanto, el fracaso de la fase. Para esos roles, la medida útil es la atribución de la sección 5: en cuántos toques de pintura falla cada uno.

### Lectura

- **Fase 1, defensor del balón.** Es el resultado más sólido. Cuando permite un pase limpio al bloqueador o le rebasan, la defensa gana la Fase 1 unos 14–19 puntos menos. Se mantiene en el modelo conjunto.
- **Fase 1, Goalkeeper.** Cuando el bloqueador recibe solo en la pintura, el éxito baja unos 17–29 puntos. Es significativo por separado y está en el límite en el modelo conjunto.
- **Fase 1, Last y Next en la esquina.** Las diferencias son grandes, pero con 9 o 10 fallos los intervalos son muy anchos. Van en la dirección esperada, sin significación.
- **Fase 1, defensor del bloqueador.** Falla en dos de cada tres bloqueos, pero el efecto es pequeño y no significativo.
- **Fase 2, recuperación del defensor del bloqueador.** No recuperar a tiempo baja el éxito unos 10 puntos (p = 0,07), en el límite de la significación. En la atribución, el defensor del bloqueador es además el responsable más frecuente de los toques de pintura (71 de 105).

**Limitaciones.** Son 10 partidos, y con tan pocos grupos los errores agrupados son poco precisos; por eso se dan también los intervalos por remuestreo de partidos. Son asociaciones, no causas. Muchas reglas se ajustaron después de ver los datos (ver secciones 5 y 6), así que los p-valores hay que leerlos como exploratorios.

## 7. Fase 2 en profundidad (sin circularidad)

Script: `analisis_marco/fase2_profundo.py`. Las tareas de la Fase 2 se definen por el toque de pintura, que también es el fracaso de la fase. Para salir de esa circularidad se mira la fase de dos maneras.

### 7.1 Consecuencias: ¿tocar la pintura cuesta puntos?

Puntos de la acción = primer tiro después del bloqueo (si llega antes de otro bloqueo) más los tiros libres anotados de la posesión desde el inicio de la Fase 2.

| | Sin toque de pintura (206) | Con toque de pintura (105) | Diferencia [IC 95 %] | p |
|---|---|---|---|---|
| Puntos por acción | 0,72 | 0,94 | +0,22 [0,00; +0,42] | 0,08 |
| Acciones con tiro | 59 % | 68 % | +9 pp [−2; +19] | 0,14 |
| Puntos esperados del tiro (calidad SkillCorner) | 0,59 | 0,67 | +0,08 [−0,04; +0,24] | 0,31 |
| **Acciones con falta** | **4 %** | **14 %** | **+10 pp [+5; +16]** | **0,008** |

**Lectura.** El objetivo de la fase está bien elegido, pero su coste no viene de mejores tiros, sino de las **faltas**. Tocar la pintura triplica las faltas (del 4 % al 14 %) y eso explica la mayor parte de los +0,22 puntos por acción. La calidad del tiro apenas cambia.

**Por rol** (puntos por acción, fallo frente a cumplimiento): con 8–32 fallos por rol, ninguna diferencia es fiable salvo el defensor sin rol, con solo 8 casos. El fallo del Next es el que más se asocia a faltas: 27 % frente a 7 % (p = 0,09).

### 7.2 Situación al empezar la Fase 2: ¿se ve venir el toque de pintura?

Posición de cada defensor en el momento del pase fuera del 2c2, antes de que pase nada. Medianas en pies, y efecto de estar 5 pies más lejos en la probabilidad de toque de pintura.

| Medida | Sin toque | Con toque | Efecto de +5 pies | p |
|---|---|---|---|---|
| Defensor del bloqueador → bloqueador | 6,5 | 6,9 | −0,4 pp | 0,90 |
| Defensor del balón → manejador | 5,2 | 5,3 | +2,0 pp | 0,41 |
| Next → su atacante | 9,8 | 9,5 | −0,6 pp | 0,84 |
| Goalkeeper → su atacante | 12,6 | 10,5 | −3,8 pp | 0,13 |
| Goalkeeper → aro | 10,1 | 11,2 | +3,2 pp | 0,36 |
| Last → aro | 15,8 | 14,8 | −2,8 pp | 0,43 |
| Defensor más cercano al aro → aro | 8,3 | 8,6 | +1,7 pp | 0,70 |

**Lectura.** La colocación en el momento del pase fuera **no anticipa** el toque de pintura. Ninguna medida se acerca a la significación. Lo que decide la Fase 2 es lo que pasa **después** del pase: la reacción (recuperar, cerrar, aguantar el 1c1). Es coherente con la atribución de la sección 5, donde el defensor del bloqueador, que tiene que recuperar, es el responsable más frecuente.

### 7.3 Conclusión sobre la Fase 2

- Tocar la pintura sí cuesta: sobre todo en faltas y tiros libres, menos en calidad de tiro.
- El toque no depende de cómo está colocada la defensa al salir el balón, sino de cómo reacciona.
- El rol clave es el **defensor del bloqueador**: aparece en 71 de los 105 toques de pintura, y no recuperar a tiempo baja el éxito de la fase unos 10 puntos (p = 0,07).
- Con 10 partidos, las diferencias por rol en puntos no son fiables. Son tendencias.

## 8. Tesis: la bola de nieve

El baloncesto es un juego encadenado: una ventaja lleva a otra. En el show, la cadena sería:

> el show se rompe → otro defensor tiene que ayudar → el defensor del receptor llega tarde → toque de pintura, falta o tiro liberado → puntos

Script: `analisis_marco/cadena.py`. Son las 311 jugadas con pase fuera del 2c2. Cada eslabón se prueba por separado (probabilidad lineal, errores agrupados por partido, IC por remuestreo de partidos).

**Medidas de cada eslabón:**
- **Show roto:** en la Fase 1 falla el defensor del balón o el del bloqueador.
- **Ayuda forzada:** un defensor off ball (Next, Goalkeeper, Last, sin rol) se acerca a menos de 6 pies del manejador o del bloqueador entre el bloqueo y el pase fuera.
- **Distancia en la recepción:** distancia del defensor más cercano al receptor del pase fuera cuando recibe. Mediana: 9 pies.

### Eslabones

| Eslabón | Efecto [IC 95 %] | p |
|---|---|---|
| **Show roto → ayuda forzada** | **+20 pp [+5; +35]** | **0,03** |
| Ayuda forzada → distancia en la recepción | +0,6 pies [+0,1; +1,4] | 0,16 |
| Show roto → distancia en la recepción | +0,4 pies [−0,1; +0,9] | 0,19 |
| **+5 pies en la recepción → el receptor tira** | **+15 pp [+11; +20]** | **< 0,001** |
| **+5 pies en la recepción → puntos esperados del tiro** | **+0,21 [+0,16; +0,27]** | **< 0,001** |
| **+5 pies en la recepción → toque de pintura** | **−16 pp [−20; −10]** | **< 0,001** |
| Toque de pintura → puntos | +0,22 [−0,02; +0,43] | 0,08 |
| **Falta → puntos** | **+0,63 [+0,25; +0,90]** | **0,006** |
| **Cada ventaja más del ataque → puntos** | **+0,18 [+0,05; +0,34]** | **0,04** |

### Por tramos de distancia en la recepción

| Distancia | Jugadas | El receptor tira | Toque de pintura | Puntos esperados del tiro | Puntos |
|---|---|---|---|---|---|
| < 4 pies | 16 | 31 % | 62 % | 0,48 | 0,62 |
| 4–7 pies | 58 | 28 % | 47 % | 0,53 | 0,98 |
| 7–10 pies | 126 | 31 % | 34 % | 0,51 | 0,56 |
| 10–15 pies | 94 | 45 % | 26 % | 0,79 | 0,97 |
| > 15 pies | 17 | 71 % | 6 % | 0,89 | 1,12 |

### Lectura

1. **La cadena existe, pero se bifurca.** Romper el show obliga a ayudar (+20 pp). A partir de la recepción, el ataque tiene dos salidas:
   - **Defensor lejos → tiro liberado.** Por cada 5 pies más, el receptor tira 15 pp más y con mejor tiro (+0,21 puntos esperados).
   - **Defensor encima → el balón sigue moviéndose y acaba en la pintura.** Con el defensor a menos de 4 pies, hay toque de pintura en el 62 % de las jugadas.
2. **Las ventajas se suman.** Cada eslabón que gana el ataque añade unos 0,18 puntos por acción (p = 0,04).
3. **El eslabón más débil es "ayuda → llegar tarde".** La ayuda alarga la distancia en la recepción, pero poco (+0,6 pies, sin significación). La medida "defensor más cercano" puede no captar bien quién tenía que cerrar.
4. **Consecuencia para el marco.** El objetivo de la Fase 2 ("negar el toque de pintura") solo cubre una de las dos salidas. Un tiro liberado tras una llegada tarde cuenta hoy como **éxito** de la Fase 2, aunque sea el mejor tiro del ataque. **[ABIERTO]** Decidir si el objetivo de la Fase 2 pasa a ser "negar el toque de pintura **o el tiro liberado**", o si se mide la fase por los puntos esperados.


## 9. Reglas congeladas y resultados vigentes

Versión 2 (16-12-2026): incorpora el tiro bien defendido (`plus` o `blocked`) como éxito en la Fase 1, el PoA, las ventajas "aprovechadas" y la separación entre ventaja y desenlace. Las cifras de la versión 1 están en `scratchpad/marco_teorico_pre_v2.md` y en las secciones 5 a 8. Todo lo que sigue sale de `analisis_marco/marco_pipeline.py` (roles, fases, tareas y primer responsable), `estadistica.py`, `fase2_profundo.py` y `cadena.py`.

### 9.1 Alcance y datos

- Bloqueos directos con **show** (`scrDefType = show`) en los 10 partidos de SkillCorner: 615 bloqueos, 608 con roles asignados.
- Eventos de SkillCorner y tracking a 25 fps. Los eventos van normalizados (ataque hacia x negativo y eje y invertido); el aro se toma del tracking.

### 9.2 Roles

En el momento del bloqueo, entre los tres defensores que no defienden ni al manejador ni al bloqueador:

1. **Lado de la jugada:** el lado, a lo ancho de la pista, en el que está el bloqueador respecto al manejador **1 segundo antes del bloqueo**.
2. **Next:** el defensor del lado de la jugada cuyo atacante está más cerca del manejador. No puede serlo el defensor de un atacante que está en una esquina (a menos de unos 14 pies de la línea de fondo y a más de 17 pies del eje largo). Si no hay ninguno, la jugada es **sin Next**.
3. **Goalkeeper:** de los restantes, el más cercano a la línea entre el bloqueador y el aro.
4. **Last:** el que queda. Sin Next, de los dos restantes el más cercano al aro; el otro queda **sin rol**.
5. **Empates** (menos de 1 pie de diferencia): gana el más cercano al aro.
6. Los roles se mantienen toda la acción. En la Fase 2, Goalkeeper y Last intercambian funciones: el Goalkeeper sale a la esquina y el Last recoge la caída.

### 9.3 Fases y su éxito defensivo

- **Fase 1 (2c2):** desde el bloqueo hasta el primer pase fuera del 2c2. La defensa gana si el 2c2 muere sin pase fuera ni tiro (incluidas pérdidas, pases fallados y un nuevo bloqueo), o si el receptor del pase fuera, en su primera acción, no tira, no rebasa, no pasa a la esquina del lado de la jugada y no triangula con el bloqueador. **Un tiro bien defendido cuenta como éxito de la defensa**, lo tire el manejador, el bloqueador o el receptor del pase fuera. Bien defendido = nivel de contestación de SkillCorner `plus` o `blocked` (0,81 y 0 puntos por tiro). Un tiro `average` sigue siendo fracaso: deja 1,03 puntos por tiro, al nivel del tiro medio.
- **Fase 2 (balón fuera del 2c2):** desde el pase fuera hasta que muere la ventaja (el balón vuelve al manejador, llega a una esquina sin continuación, tiro, pérdida o nuevo bloqueo). **La defensa gana si no hay toque de pintura ni tiro liberado** (tiro con `contested = false`).
- **Fase 3 (tiro):** primer tiro después del bloqueo, sin falta. La defensa gana con rebote defensivo o saque a su favor.

### 9.4 Tareas: cuándo falla cada rol

**Fase 1**

| Rol | Falla si… |
|---|---|
| Defensor del bloqueador | El manejador cruza la línea vertical del bloqueo hacia el lado del bloqueo **y** SkillCorner registra una penetración suya desde el bloqueo (`drive` con `category = pick`), o da el pase directo al bloqueador, **y la ventaja se aprovecha**: tira el manejador u obliga a ayudar a un defensor de fuera del 2c2 (a menos de 6 pies del manejador en los 2 s siguientes). El pase al bloqueador ya no basta, porque tiene su propio fallo (defensor del balón). |
| Defensor del balón | Pase limpio al bloqueador (recibe sin defensor a menos de 4 pies) **que se aprovecha**: el bloqueador tira, recibe solo en la pintura, triangulan o sale a por él un defensor de fuera del 2c2 en los 2 s siguientes. |
| Next | Pase directo a la esquina del lado de la jugada sin pasar por su atacante, o su atacante recibe el pase fuera y tira o rebasa. |
| Last | Pase a la espalda: un atacante que no es el bloqueador recibe dentro de la pintura. |
| Goalkeeper | El bloqueador recibe solo dentro de la pintura. |

**Fase 2**

| Rol | Falla si… |
|---|---|
| Todos | **Aguantar el 1c1:** su atacante toca la pintura botando (o con una penetración registrada aunque el toque tenga 0 botes). **Tiro liberado:** su atacante tira sin oposición. |
| Defensor del bloqueador | El bloqueador recibe solo; **llega tarde y se aprovecha** (ver la recuperación por grados, abajo); pase a la caída después de haber recuperado; o el manejador, que le ganó en la Fase 1, da un pase que acaba en toque de pintura. |
| Defensor del balón | El manejador asiste desde dentro de la pintura y en la Fase 1 le ganaron a él (si ganaron a los dos defensores o a ninguno, la culpa es de ambos). |
| Last | Pase a la caída antes de que recupere el defensor del bloqueador, o su atacante recibe en la esquina contraria y le rebasa. |
| Goalkeeper | El jugador que recibe en la esquina le rebasa o tira sin oposición. |

"Recibir dentro de la pintura" se decide por dónde empieza el toque del receptor, no por la región del evento de pase.

**Recuperación del defensor del bloqueador, por grados.** Llegar tarde solo es fallo si el ataque lo castiga. Si llega tarde y no pasa nada, ese tramo lo gana la defensa.

| Estado | Regla |
|---|---|
| A tiempo | A los 1,5 s del pase fuera está a 6 pies o menos del bloqueador. |
| Tarde sin coste | A los 1,5 s está a más de 6 pies, pero el ataque no lo aprovecha. |
| Tarde y aprovechada (fallo) | A los 1,5 s está a más de 6 pies y, mientras sigue lejos, el bloqueador recibe solo, el Last tiene que salir a la caída o llega el toque de pintura o el tiro liberado. |
| Fase 2 corta, aprovechada (fallo) | La Fase 2 dura menos de 1,5 s y, en el momento del desenlace (toque o tiro liberado), sigue a más de 6 pies. |
| Fase 2 corta, neutra | La Fase 2 dura menos de 1,5 s y no se cumple lo anterior: no hubo tiempo de recuperar y no se le culpa. |

**Ventaja frente a desenlace.** Los fallos que son el propio desenlace (los cierres de la Fase 1, perder el 1c1 con toque de pintura y el tiro liberado de la Fase 2) se usan para atribuir quién lo concede, pero **no cuentan como ventaja del ataque**. Las ventajas son los fallos intermedios. "Le rebasan" (`blowby` del defensor del balón) se registra pero no cuenta: en esta muestra casi nunca acaba en nada (11 de 12 acciones sin puntos). Ventajas: ganar la línea, pase limpio, el bloqueador recibe solo, pase a la espalda, pase directo a la esquina, recibir y atacar (Next), llegar tarde y aprovecharlo, pase a la caída y las asistencias del manejador desde la pintura.

### 9.5 Primer responsable

En cada acción que acaba en fracaso (pierde la defensa la Fase 1 o la Fase 2), el responsable es **el rol del primer fallo de toda la acción**. Si ningún rol ha fallado antes, la responsabilidad la decide cómo se cierra la Fase 1:

| Cierre de la Fase 1 | Responsable |
|---|---|
| Tira el manejador dentro del 2c2 (rompen el bloqueo) | Defensor del bloqueador |
| Tira el bloqueador en la continuación | Goalkeeper |
| Tira el receptor del pase fuera, pase hacia el lado de la jugada | Next (si no hay Next, el defensor del receptor) |
| Tira el receptor del pase fuera, pase a la espalda | Last |
| Triangulan con el bloqueador | Defensor del bloqueador |
| Pase a la esquina sin Next | Defensor del jugador de la esquina |

Estos cierres solo cuentan para el primer responsable. No entran en la tasa de fallo de cada rol, porque son el propio fracaso de la fase.

### 9.6 Resultados vigentes

Salen de `marco_pipeline.py`, `poa.py`, `estadistica.py`, `fase2_profundo.py`, `cadena.py` y `etiquetas.py`. Diagramas interactivos: `analisis_marco/red_ventajas.html` (red de ventajas por fases, con el PoA) y `analisis_marco/flujo_ventajas.html` (primer responsable).

**Éxito defensivo por fase:** Fase 1, **67 %** (608 bloqueos). Fase 2, 60 % (311 bloqueos con pase fuera). **266 de 608 acciones (44 %) acaban en fracaso.**

**Primer responsable** (266 acciones con fracaso): defensor del bloqueador 94 (35 %), defensor del balón 56 (21 %), Last 42 (16 %), Next 30 (11 %), Goalkeeper 28 (11 %), sin rol 10 (4 %), sin responsable 6 (2 %).

**Ventajas aprovechadas.** El manejador gana la línea 137 veces y se aprovecha en 60 (tira o fuerza ayuda). El pase limpio al bloqueador se da 112 veces y se aprovecha en 80.

**Recuperación del defensor del bloqueador** (311 acciones con Fase 2): a tiempo 127 (la defensa pierde la F2 el 45 %); tarde sin coste 62 (16 %); tarde y aprovechada 35 + 10 cortas (77 %); Fase 2 corta neutra 76.

**Tareas de la Fase 1** (diferencia de éxito de la fase; errores agrupados por partido, IC por remuestreo de partidos):

| Tarea | Fallos | Éxito si cumple → si falla | Diferencia [IC 95 %] | p |
|---|---|---|---|---|
| **Defensor del balón** (pase limpio aprovechado) | 80 | 69 % → 52 % | **−16,8 pp [−26,7; −8,6]** | **0,004** |
| Goalkeeper | 29 | 68 % → 52 % | −16,2 pp [−28,2; +0,3] | 0,047 |
| Last | 10 | 67 % → 50 % | −17,4 pp [−41,9; +14,6] | 0,26 |
| Next: pase directo a la esquina | 9 | 69 % → 56 % | −13,3 pp [−67,6; +28,4] | 0,52 |
| Defensor del bloqueador (línea aprovechada) | 60 | 66 % → 77 % | +10,6 pp [−2,5; +22,6] | 0,14 |

**PoA (points of attack): cuántos puntos vale cada ventaja.** Regresión ridge de los puntos esperados de la acción (calidad del tiro × 2 o 3, más tiros libres anotados) sobre todas las ventajas a la vez; penalización elegida dejando un partido fuera (λ = 10); IC por remuestreo de partidos. Base: 0,68 puntos en una acción sin ventajas.

| Ventaja | Rol | Veces | PoA [IC 95 %] |
|---|---|---|---|
| **Su atacante recibe y tira o rebasa** (F1) | Next | 23 | **+0,31 [+0,04; +0,62]** |
| **Pase limpio al bloqueador** (F1) | Defensor del balón | 80 | **+0,28 [+0,14; +0,41]** |
| **El manejador asiste desde la pintura** (F2) | Defensor del bloqueador | 6 | **+0,25 [+0,02; +0,55]** |
| **El bloqueador recibe solo en la pintura** (F1) | Goalkeeper | 29 | **+0,24 [+0,04; +0,48]** |
| Pase a la espalda (F1) | Last | 10 | +0,21 [−0,04; +0,43] |
| Caída tras recuperar (F2) | Defensor del bloqueador | 10 | +0,20 [−0,06; +0,44] |
| Caída antes de que recupere (F2) | Last | 11 | +0,15 [−0,02; +0,29] |
| Pase directo a la esquina (F1) | Next | 9 | +0,10 [−0,08; +0,29] |
| Gana la línea (F1) | Defensor del bloqueador | 60 | +0,05 [−0,08; +0,18] |
| No recupera a tiempo (F2) | Defensor del bloqueador | 45 | +0,03 [−0,11; +0,18] |
| El bloqueador recibe solo (F2) | Defensor del bloqueador | 31 | +0,01 [−0,12; +0,13] |
| Ayuda provocada (F2, 3 casos: poco fiable) | Defensor del bloqueador | 3 | −0,22 [−0,38; +0,00] |

PoA concedido por rol, por cada 100 bloqueos: defensor del balón +3,7; Next +1,3; defensor del bloqueador +1,2; Goalkeeper +1,1; Last +0,6. El PoA predice los puntos esperados de partidos no vistos un 5 % mejor que la media (error 0,505 frente a 0,530), casi igual que contar ventajas (0,506): su valor es poner precio a cada ventaja, no predecir.

**Ventajas por acción** (sin contar el desenlace; media 0,53):

| Ventajas | Acciones | La defensa gana | La defensa pierde | Puntos por acción |
|---|---|---|---|---|
| 0 | 392 | 262 (67 %) | 130 | 0,64 |
| 1 | 140 | 61 (44 %) | 79 | 0,88 |
| 2 | 53 | 17 (32 %) | 36 | 1,13 |
| 3 o más | 23 | 2 (9 %) | 21 | 1,13 |

**Fase 2: consecuencias del fracaso:** +0,38 puntos por acción [+0,16; +0,58] (p = 0,008); puntos esperados +0,23 (p = 0,011); faltas del 5 % al 12 % (p = 0,03). Solo el tiro liberado: +0,72 puntos (p = 0,003). Las tareas de la Fase 2 y la recuperación por grados son circulares y solo sirven para atribuir. Un **Next más hundido hacia el aro** al empezar la Fase 2 se asocia a más fracaso (−6,3 pp por cada 5 pies más lejos del aro, p = 0,004).

**Bola de nieve** (311 jugadas con Fase 2):

| Eslabón | Efecto [IC 95 %] | p |
|---|---|---|
| **Show roto → ayuda forzada** | **+43 pp [+26; +56]** | **< 0,001** |
| Ayuda forzada → distancia en la recepción | +0,6 pies [+0,1; +1,4] | 0,16 |
| **+5 pies en la recepción → tiro liberado** | **+9 pp [+6; +13]** | **0,001** |
| **+5 pies en la recepción → toque de pintura** | **−16 pp [−20; −10]** | **< 0,001** |
| **Fracaso de la Fase 2 → puntos** | **+0,38 [+0,16; +0,59]** | **0,008** |
| **Cada eslabón más que gana el ataque → puntos** | **+0,21 [+0,07; +0,37]** | **0,025** |

### 9.7 Contraste de las etiquetas de SkillCorner con el tracking

`etiquetas.py` calcula medidas propias para 1.431 tiros y 659 penetraciones de los 10 partidos.

- **`contestLevel`.** Sobre todo es la distancia del defensor más cercano (nuestro defensor más cercano coincide con el de SkillCorner en el 97 % de los tiros). Solo con esa distancia se acierta si un tiro es `plus`/`blocked` el 70 % de las veces (AUC 0,77, validado dejando un partido fuera); añadiendo si el defensor está entre el tirador y el aro, cuántos defensores hay cerca y el tipo de tiro, el 73 % (AUC 0,80). La velocidad de cierre no aporta. Regla equivalente: bien defendido si el defensor está a menos de unos 3,25 pies cerca del aro, 3,75 a media distancia y 4,25 en tiros lejanos (66–75 % de acierto). Alrededor de una cuarta parte depende de lo que no se ve en el tracking (manos, altura).
- **`blowby`.** Coincide con dejar atrás al defensor: en el 85 % de las penetraciones con `blowby` el manejador acaba más cerca del aro que su defensor (42 % sin `blowby`); la separación final es de 6,6 pies frente a 3,9. Pero acaban igual (tiro cerca del aro 41 % frente a 36 %; pérdidas 4 % en ambas): la ventaja muere en la ayuda. Por eso no cuenta como ventaja.
- **`shotQuality`.** Calibrada frente al acierto real: por quintiles, calidad 22 → 20 % de acierto, 33 → 29 %, 39 → 36 %, 46 → 51 %, 74 → 73 %. La distancia al aro, la del defensor, el nivel de contestación y el tipo de tiro explican el 56 % de su variación.

### 9.8 Conclusiones

1. **El show se pierde por el pase al bloqueador, no por la línea.** El pase limpio aprovechado es el fallo más frecuente con valor claro (80 veces, +0,28 puntos cada vez, −17 pp de éxito en la Fase 1). Ganar la línea, una vez filtrado lo que no se aprovecha, apenas vale puntos (+0,05).
2. **Los fallos de la ayuda pasan poco pero cuestan.** Que el atacante del Next reciba y ataque (+0,31) o que el bloqueador reciba solo en la pintura (Goalkeeper, +0,24) valen tanto o más que el pase limpio.
3. **Las ventajas se encadenan.** Romper el show obliga a ayudar (+43 pp). Sin ventajas la defensa gana 2 de cada 3 acciones; con 2, 1 de cada 3; con 3 o más, casi nunca.
4. **La cadena se bifurca en la recepción.** Si el defensor llega tarde, tiro liberado (1,43 puntos por acción). Si llega encima, el balón sigue hasta la pintura y aparecen las faltas.
5. **Llegar tarde no es fallo si nadie lo castiga.** Cuando el defensor del bloqueador llega tarde sin coste, la defensa pierde la Fase 2 solo el 16 % de las veces.

**Limitaciones.** Son 10 partidos; los errores agrupados con 10 grupos son poco precisos, por eso se dan también intervalos por remuestreo de partidos. Son asociaciones, no causas. Muchas reglas se fijaron después de ver los datos (secciones 5 a 8 y esta versión 2), así que los p-valores son exploratorios. Las tareas de la Fase 2 y la recuperación por grados son circulares y solo sirven para atribuir. El éxito de la Fase 1 depende del nivel de contestación de SkillCorner; se ha contrastado con el tracking (sección 9.7) y se explica en buena parte, pero no del todo. El PoA de las ventajas raras (menos de 15 casos) es poco preciso.
