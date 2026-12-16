# 3. Fases

Cada acción se parte en tres fases, cada una con su objetivo defensivo:

| Fase | Desde → hasta | Objetivo de la defensa |
|---|---|---|
| **1. Bloqueo (2c2)** | El bloqueo → el primer pase fuera del 2c2 o el final del 2c2 | Negar la circulación y retrasar la finalización |
| **2. Bola fuera** | El primer pase fuera → que muere la ventaja | Negar el toque de pintura y el tiro liberado |
| **3. Tiro** | El tiro → el cambio de posesión | Cambio de posesión sin canasta (rebote). **No se analiza en esta versión.** |

## 3.1 Fase 1 (`fase1`)

Se recorre la línea de tiempo desde el frame del bloqueo. La primera de estas situaciones decide la fase:

| Situación | Resultado | Motivo registrado |
|---|---|---|
| Nuevo bloqueo | Gana la defensa | `A: 2c2 muere (nueva acción)` |
| Tiro del manejador o del bloqueador **bien defendido** | Gana la defensa | `A: tiro contestado en 2c2` |
| Tiro del manejador o del bloqueador no bien defendido | Pierde la defensa | `finaliza en 2c2` |
| Pérdida | Gana la defensa | `A: pérdida` |
| Pase del manejador o del bloqueador no completado | Gana la defensa | `A: pase fallado` |
| Pase entre manejador y bloqueador | Sigue la fase | — |
| **Pase fuera del 2c2** | Se evalúa la primera acción del receptor (abajo) | — |
| Se acaba la posesión | Gana la defensa | `A: fin de posesión` |

**Primera acción del receptor del pase fuera** (`primera_accion`: su primer tiro, pase, pérdida o penetración con `blowby`):

| Primera acción | Resultado | Motivo |
|---|---|---|
| Tiro bien defendido | Gana la defensa | `B: receptor tira contestado` |
| Tiro no bien defendido | Pierde | `B: receptor tira` |
| Penetración en la que rebasa | Pierde | `B: receptor rebasa` |
| Pase al bloqueador (triangulación) | Pierde | `B: triangula con el bloqueador` |
| Pase a la esquina del lado de la jugada | Pierde | `B: pase a la esquina del lado` |
| Pase de vuelta al manejador | Gana | `B: vuelve al manejador` |
| Pase a otro jugador | Gana la Fase 1; empieza la Fase 2 | `B: pase a otro (Fase 2)` |
| Nada de lo anterior | Gana | `B: receptor sin acción` |

**Tiro bien defendido.** Nivel de contestación de SkillCorner `plus` o `blocked`. Un `average` cuenta como no bien defendido. Ver [08_etiquetas_skillcorner.md](08_etiquetas_skillcorner.md) y la robustez en [07_poa.md](07_poa.md).

## 3.2 Fase 2 (`fase2`)

Empieza en el primer pase fuera del 2c2 (su `startFrame`). Acaba en el primero de estos momentos:

| Fin | Motivo |
|---|---|
| Tiro o pérdida | `tiro` / `pérdida` |
| Nuevo bloqueo | `nueva acción` |
| El balón vuelve al manejador | `vuelve al manejador` |
| Pase a una esquina cuyo receptor no tiene continuación (no tira, no penetra, no pasa a la pintura) | `esquina sin continuación` |
| Se acaba la posesión | `fin de posesión` |

**La defensa gana la Fase 2 si no hay toque de pintura ni tiro liberado.**

- **Toque de pintura:** algún toque de la posesión dentro de la fase pasa por `key` o `ra`, o algún pase completado se recibe en la pintura.
- **Tiro liberado** (`es_liberado`): tiro sin oposición (`open` o `light`, es decir `contested = false`) **o triple con nivel `average`**. El triple `average` se incluye porque vale lo mismo que un `light`: 1,08 frente a 1,09 puntos esperados por tiro.

## 3.3 Fase 3 (`fase3`)

Primer tiro después del bloqueo, antes de otro bloqueo. Canasta: pierde la defensa. Falta en el tiro: sin valorar. Si se falla: rebote o saque defensivo, gana; ofensivo, pierde. Se registra la "ventaja de rebote" (defensores menos atacantes a menos de 10 pies del aro en el tiro), pero **la Fase 3 no entra en los resultados de esta versión**.

## 3.4 Acción con fracaso

Una acción acaba en fracaso defensivo si la defensa pierde la Fase 1 o la Fase 2 (`fracaso_accion`).
