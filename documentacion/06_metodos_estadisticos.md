# 6. Métodos estadísticos

## 6.1 Unidad de análisis y dependencia

La unidad es el bloqueo (la acción). Las acciones de un mismo partido no son independientes (mismos equipos, mismos jugadores, mismo arbitraje), así que **todos los errores se agrupan por partido**. Con solo 10 grupos esos errores son imprecisos, por lo que también damos intervalos por remuestreo de partidos.

## 6.2 Modelo para una tarea (`estadistica.py`)

Modelo lineal de probabilidad:

éxito de la fase = a + b · (falla la tarea)

- `b` es la diferencia de éxito entre fallar y cumplir, en puntos porcentuales.
- **Errores agrupados por partido (CR1)**, con corrección por número de grupos. El p-valor sale de una t con G − 1 = 9 grados de libertad (`ols_cluster`).
- **IC del 95 % por remuestreo de partidos** (`bootstrap_partidos`): 2.000 repeticiones con semilla 2026, remuestreando partidos enteros con reemplazo.

El **modelo conjunto** mete todas las tareas no circulares a la vez (sin el Next, porque solo existe en 394 bloqueos).

## 6.3 Circularidad

Una tarea es **circular** si su fallo forma parte de la definición del fracaso de la fase. Pasa con casi todas las tareas de la Fase 2: perder el 1c1 implica un toque de pintura, y el toque es el fracaso. Para esas tareas no se hace prueba estadística, porque saldría siempre una diferencia enorme por construcción. Se usan solo para atribuir.

La recuperación por grados también es circular: "tarde y aprovechada" se define en parte por el toque o el tiro liberado.

## 6.4 Consecuencias en puntos (`fase2_profundo.py`)

Para la Fase 2 se miden las consecuencias reales, que no son circulares:
- `pts_total`: puntos de la acción (primer tiro tras el bloqueo más tiros libres anotados de la posesión desde la Fase 2);
- `xp`: puntos esperados del tiro (`shotQuality` / 100 × 2 o 3);
- `falta` y `hay_tiro`.

Se comparan las acciones con y sin fracaso con el mismo modelo (errores agrupados y remuestreo). También se miran posiciones al empezar la Fase 2 (distancias de cada rol a su atacante y al aro), con el efecto expresado por cada 5 pies.

## 6.5 Bola de nieve (`cadena.py`)

Eslabones, cada uno probado por separado en las 311 jugadas con Fase 2:

0. **Show roto:** en la Fase 1 falla el defensor del balón o el del bloqueador.
1. **Ayuda forzada:** algún defensor de fuera del 2c2 (Next, Goalkeeper, Last, sin rol) se acerca a menos de 6 pies del manejador o del bloqueador entre el bloqueo y el pase fuera. El tracking se muestrea cada 5 frames (0,2 s).
2. **Distancia en la recepción:** distancia del defensor más cercano al receptor del pase fuera.
3. **Toque de pintura, tiro liberado, falta.**
4. **Puntos de la acción.**

Además se prueba "cada eslabón más que gana el ataque → puntos".

## 6.6 Tareas de la Fase 1 frente a puntos

Como el éxito de la Fase 1 depende del criterio de tiro bien defendido, cada tarea de la Fase 1 también se mide contra los puntos de la acción (primer tiro más tiros libres desde el bloqueo).

## 6.7 Lectura de los p-valores

Muchas reglas se fijaron después de ver los datos (ver [10_historial_de_decisiones.md](10_historial_de_decisiones.md)). Los p-valores deben leerse como **exploratorios**: indican qué efectos son grandes y estables entre partidos, no confirman hipótesis fijadas de antemano.
