# 2. Roles

## 2.1 Idea

En un bloqueo con show hay dos defensores en el 2c2: el **defensor del balón** (del manejador) y el **defensor del bloqueador**, que sale a mostrarse. Los otros tres defensores tienen una función según dónde estén:

| Rol | Función en el marco |
|---|---|
| **Next** | Siguiente defensor a la bola, en el lado de la jugada. Niega el pase a su lado (extra pass, skip pass), aguanta el 1c1 de su atacante y embarra la triangulación. |
| **Goalkeeper** | Recoge la caída del bloqueador a una altura considerable. Si la bola llega a la esquina, recupera. |
| **Last** | El goalkeeper del lado contrario: bascula y niega el pase a la espalda. |

Los roles se asignan en el frame del bloqueo y **se mantienen toda la acción**. En la Fase 2, Goalkeeper y Last intercambian funciones: el Goalkeeper sale a la esquina y el Last recoge la caída.

## 2.2 Lado de la jugada

Es el lado hacia el que saldría el manejador si usa el bloqueo: el lado, a lo ancho de la pista, en el que está el bloqueador respecto al manejador.

- Se mide **1 segundo antes del bloqueo** (25 frames), no en el frame del bloqueo.
- Motivo: en el frame del contacto el manejador ya está casi en la línea del bloqueador y el ruido del tracking puede invertir el lado.
- Efecto de este cambio: las jugadas "sin Next" pasaron de 165 a 214. El lado quedó mejor definido y algunos defensores dejaron de contar como del lado de la jugada.

## 2.3 Algoritmo (`asignar_roles` en `marco_pipeline.py`)

Candidatos: los tres defensores emparejados (según `matchups` vigentes en el frame del bloqueo) que no son el defensor del balón ni el del bloqueador. Si no hay exactamente tres con posición en el tracking, el bloqueo queda fuera.

Para cada candidato se calcula:
- distancia al aro;
- si está en el lado de la jugada (su y respecto a la del manejador, en el sentido del lado);
- distancia de **su atacante** al manejador;
- distancia a la línea entre el bloqueador y el aro (la "línea de caída");
- si su atacante está en una esquina (tracking).

Orden de asignación:

1. **Next.** Entre los defensores del lado de la jugada cuyo atacante **no** está en una esquina, el que tiene a su atacante más cerca del manejador. Si no hay ninguno, la jugada es **sin Next**.
2. **Goalkeeper.** De los restantes, el más cercano a la línea de caída (bloqueador → aro).
3. **Last.** De los restantes, el más cercano al aro.
4. **Sin rol.** Si no hubo Next, queda un defensor sin rol.

**Empates.** Si dos candidatos están a menos de 1 pie en el criterio que decide, gana el más cercano al aro (`EMPATE = 1`, función `elegir`).

## 2.4 Decisiones de diseño (y por qué)

| Decisión | Motivo |
|---|---|
| Next siempre en el lado de la jugada | Es quien está en la línea de pase natural del manejador al salir del bloqueo. |
| Los defensores de atacantes en la esquina no pueden ser Next | En vez de poner un máximo de distancia, se excluyen las esquinas: el defensor de la esquina no es el "siguiente" a la bola. |
| Si no hay Next, se cuenta como "sin Next" | Mejor que forzar un Next que no cumple la definición. |
| Last sin Next = el más cercano al aro | El Last es el último hombre; sin Next, el otro defensor queda sin rol. |
| Desempate por cercanía al aro | Ante la duda, el más hundido cumple mejor la función de protección. |

## 2.5 Resultado

608 bloqueos con roles; 394 con Next y 214 sin Next.
