# 4. Tareas y ventajas

## 4.1 Conceptos

- **Tarea:** lo que un rol tiene que hacer en una fase.
- **Fallo (o ventaja del ataque):** la tarea no se cumple y el ataque lo aprovecha. Cada fallo se guarda con su frame, el rol y el motivo, en la columna `secuencia`.
- **Ventaja aprovechada:** solo cuenta como ventaja lo que el ataque castiga. Si un defensor llega tarde pero no pasa nada, ese tramo lo gana la defensa.
- **Desenlace:** el tiro, el toque de pintura o el tiro liberado que cierra la acción. Se registra para saber quién lo concede, pero **no cuenta como ventaja** (ver [05_atribucion_y_desenlaces.md](05_atribucion_y_desenlaces.md)).

## 4.2 Fase 1

| Rol | Falla si… | Implementación |
|---|---|---|
| **Defensor del bloqueador** | El manejador cruza la línea vertical del bloqueo hacia el lado del bloqueo **y** penetra desde el bloqueo (`drive` con `category = pick`) o da el pase directo al bloqueador, **y la ventaja se aprovecha**: tira el manejador u obliga a ayudar a un defensor de fuera del 2c2 (a menos de 6 pies del manejador en los 2 s siguientes). | `cruce_linea` con el tracking (posición y del manejador frente a la del bloqueador al inicio, en el sentido del lado); `hay_ayuda` (`VENTANA_AYUDA = 50` frames, `AYUDA_D = 6`). Columnas `t_bloq`, `linea_estado`, `linea_ayuda`. |
| **Defensor del balón** | **Pase limpio al bloqueador** (recibe sin defensor a menos de 4 pies) **que se aprovecha**: el bloqueador tira, recibe solo en la pintura, triangulan o sale a por él un defensor de fuera del 2c2 en los 2 s siguientes. | `espacio_recepcion` (toque del receptor: `location` frente a `closestDefLoc`), `ESPACIO = 4`. Columnas `t_bal`, `pase_estado`, `pase_ayuda`. |
| **Next** | Pase directo a la esquina del lado de la jugada sin pasar por su atacante, o su atacante recibe el pase fuera y tira o rebasa. | `esquina_del_lado` (región de esquina y `−y` del receptor en el sentido del lado). Columnas `t_next`, `t_next_esquina`. |
| **Last** | Pase a la espalda: un atacante que no es el bloqueador recibe dentro de la pintura. | `recibe_en_pintura`. Columna `t_last`. |
| **Goalkeeper** | El bloqueador recibe solo dentro de la pintura. | Pase limpio al bloqueador + `recibe_en_pintura`. Columna `t_gk`. |

**"Recibe en la pintura"** se decide por dónde empieza el toque del receptor (primera región de `regionsIn`), no por la región del evento de pase. Motivo: un corte por la línea de fondo que SkillCorner sitúa en la esquina corta puede acabar recibiéndose dentro.

**Rebasan al defensor del balón** (`blowby` en una penetración del manejador): se registra (`rebasan_bal`) pero **no es ventaja ni fallo**. En la muestra, 11 de las 12 acciones acabaron sin puntos y su PoA salía negativo; el contraste con el tracking confirma que el manejador deja atrás a su defensor, pero la ventaja muere en la ayuda (ver [08_etiquetas_skillcorner.md](08_etiquetas_skillcorner.md)).

## 4.3 Fase 2

| Rol | Falla si… |
|---|---|
| **Todos** | **Aguantar el 1c1:** su atacante toca la pintura botando (un toque que empieza fuera de la zona, tiene botes y pasa por ella) o con una penetración registrada aunque el toque tenga 0 botes. **Tiro liberado:** su atacante tira liberado. |
| **Defensor del bloqueador** | El bloqueador recibe solo (sin defensor a menos de 4 pies); **llega tarde y se aprovecha** (abajo); pase a la caída después de haber recuperado; o el manejador, que le ganó en la Fase 1, da un pase que acaba en toque de pintura. |
| **Defensor del balón** | El manejador asiste desde dentro de la pintura y en la Fase 1 le ganaron a él. Si en la Fase 1 ganaron a los dos defensores del 2c2, o a ninguno, la culpa es de ambos. |
| **Last** | Pase a la caída antes de que recupere el defensor del bloqueador, o su atacante recibe en la esquina contraria y le rebasa. |
| **Goalkeeper** | El jugador que recibe en la esquina penetra o tira liberado. Solo se aplica si el balón llega a la esquina. |

**Pase a la caída:** pase recibido en la pintura desde fuera de ella. Si en ese frame el defensor del bloqueador ya está a 6 pies o menos del bloqueador, la culpa es suya; si no, del Last, que tenía que aguantar ese espacio hasta que llegara.

## 4.4 Recuperación del defensor del bloqueador, por grados

A los 1,5 s del pase fuera (`RECUP_T = 37` frames) se mira la distancia entre el defensor del bloqueador y el bloqueador (`RECUP_D = 6` pies).

| Estado (`recup_estado`) | Regla | ¿Fallo? |
|---|---|---|
| `a_tiempo` | A los 1,5 s está a 6 pies o menos. | No |
| `tarde_sin_coste` | A los 1,5 s está a más de 6 pies, pero el ataque no lo aprovecha. | No |
| `tarde_aprovechada` | A los 1,5 s está a más de 6 pies y, mientras sigue lejos, el bloqueador recibe solo, el Last tiene que salir a la caída o llega el toque o el tiro liberado. | Sí |
| `corta_aprovechada` | La Fase 2 dura menos de 1,5 s y, en el momento del desenlace, sigue a más de 6 pies. | Sí |
| `corta_neutra` | La Fase 2 dura menos de 1,5 s y no se cumple lo anterior. No hubo tiempo de recuperar. | No |

Otras columnas: `recup_seg` (segundos hasta que llega a 6 pies), `f2_seg` (duración de la Fase 2), `recup_d_ini` y `recup_d_fin` (distancias al inicio y al final).

## 4.5 Lista de ventajas que cuentan

Fase 1: el manejador gana la línea (aprovechada), pase limpio al bloqueador (aprovechado), el bloqueador recibe solo en la pintura, su atacante recibe y ataca (Next), pase directo a la esquina, pase a la espalda.

Fase 2: el bloqueador recibe solo, no recupera a tiempo (aprovechada), pase a la caída (Last o defensor del bloqueador), el manejador asiste desde la pintura, ayuda provocada por el manejador.

`n_ventajas` cuenta las ventajas de una acción sin contar los desenlaces.
