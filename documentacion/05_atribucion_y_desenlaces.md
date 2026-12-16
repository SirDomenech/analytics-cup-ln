# 5. Atribución y desenlaces

## 5.1 Ventaja frente a desenlace

Al principio contábamos como "ventaja del ataque" todo lo que pasaba en la acción, incluido el propio tiro o el toque de pintura. Eso hacía el análisis circular: una acción perdida tenía siempre al menos una ventaja, porque la derrota misma se contaba como ventaja.

Ahora se separan (`es_desenlace` en `marco_pipeline.py`). Son **desenlace**:
- todos los cierres de la Fase 1 (`cierre F1: …`);
- en la Fase 2, perder el 1c1 con toque de pintura, el tiro liberado y que te rebasen en la esquina.

Los desenlaces se guardan en `secuencia` para la atribución, pero no cuentan en `n_ventajas` ni en el PoA.

## 5.2 Cierres de la Fase 1

Cuando la Fase 1 se pierde, el cierre dice quién concede el desenlace:

| Cierre de la Fase 1 | Responsable |
|---|---|
| Tira el manejador dentro del 2c2 (rompen el bloqueo) | Defensor del bloqueador |
| Tira el bloqueador en la continuación | Goalkeeper |
| Tira el receptor del pase fuera, pase hacia el lado de la jugada | Next (sin Next, el defensor del receptor) |
| Tira el receptor del pase fuera, pase a la espalda | Last |
| Triangulan con el bloqueador | Defensor del bloqueador |
| Pase a la esquina sin Next | Defensor del jugador que recibe en la esquina |

El lado del pase se decide con `−y` de `receiverLoc` respecto al lado de la jugada.

## 5.3 Primer responsable

En cada acción con fracaso, el responsable es **el rol del primer fallo de toda la acción** (Fase 1 y Fase 2), ordenando por frame todos los eventos de `secuencia`, desenlaces incluidos.

- Si nadie falló antes, decide el cierre de la Fase 1 (o el desenlace de la Fase 2).
- Si no hay ningún evento, el responsable es `ninguno`.
- Columnas: `primer_responsable`, `primer_motivo`, `primer_frame`, `n_fallos`.

Motivo de esta regla: un fallo encadena otros (bola de nieve). Culpar a todos los que fallan mete ruido; el primero que concede la ventaja es quien abre la cadena.

## 5.4 Diagramas

- `flujo_ventajas.html` (Sankey): quién falla primero → cómo falla → cómo pierde la defensa. Solo acciones con fracaso.
- `red_ventajas.html` (red): cada punto es un tipo de ventaja (fase, rol, tipo); las aristas unen ventajas consecutivas de la misma acción, desde el bloqueo hasta el desenlace. Incluye el PoA de cada ventaja.
