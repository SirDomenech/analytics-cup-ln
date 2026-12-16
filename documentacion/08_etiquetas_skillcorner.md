# 8. Etiquetas de SkillCorner: qué miden

El análisis depende de tres etiquetas de SkillCorner cuya definición no es pública. La documentación solo dice:
- `contested` es verdadero si `contestLevel` es `average`, `plus` o `blocked`; los niveles posibles son `open`, `light`, `average`, `plus` y `blocked`.
- `blowby`: "si el que penetra deja atrás a su defensor".
- `shotQuality`: puntuación de calidad del tiro de 0 a 100.

Para no usarlas como una caja negra, las contrastamos con medidas propias del tracking (`etiquetas.py`): **1.431 tiros** y **659 penetraciones** de los 10 partidos.

## 8.1 Medidas propias

**Tiros**, en el frame de lanzamiento (`startFrame` del tiro = momento de soltar el balón):
- distancia del defensor más cercano (de cualquier defensor del equipo que defiende);
- velocidad de cierre: cuánto se ha acercado ese defensor en los 0,5 s anteriores (12 frames), en pies por segundo;
- "delante": coseno del ángulo aro–tirador–defensor (1 = el defensor está justo entre el tirador y el aro);
- defensores a menos de 6 pies.

Nuestro defensor más cercano coincide con el `closestDefId` de SkillCorner en el **97 %** de los tiros.

**Penetraciones**, al inicio y al final:
- separación entre el manejador y su defensor;
- "ventaja hacia el aro": distancia del defensor al aro menos distancia del manejador al aro (positivo = el manejador está por delante).

## 8.2 `contestLevel`

**Puntos por tiro según el nivel** (todos los tiros de los 10 partidos):

| Nivel | Tiros | Defensor más cercano (mediana) | Acierto | Puntos por tiro | Calidad |
|---|---|---|---|---|---|
| open | 301 | 6,0 pies | 55 % | 1,25 | 56 |
| light | 93 | 4,1 | 52 % | 1,11 | 52 |
| average | 395 | 4,5 | 42 % | 1,03 | 41 |
| plus | 593 | 2,8 | 37 % | 0,81 | 37 |
| blocked | 51 | 2,2 | 0 % | 0 | 35 |

**`average` mezcla dos tiros distintos.** Puntos esperados por tiro en las acciones de show:

| Nivel | Tiro de 2 | Triple |
|---|---|---|
| open | 1,33 | 1,20 |
| light | 1,25 | 1,09 |
| average | 0,83 | 1,08 |
| plus | 0,77 | 0,97 |
| blocked | 0,82 | 0,85 |

Un `average` de 2 vale como un `plus`; un `average` triple vale como un `light`. De ahí salen dos reglas:
- **Fase 2:** el triple `average` cuenta como tiro liberado.
- **Fase 1:** el tiro bien defendido sigue siendo `plus` o `blocked`. Se probaron alternativas y el PoA no cambia (ver [07_poa.md](07_poa.md)).

**¿Se puede reproducir con el tracking?** Predecir si un tiro es `plus` o `blocked` con una regresión logística, validada dejando un partido fuera:

| Variables | Acierto | AUC |
|---|---|---|
| Solo la distancia del defensor más cercano | 70 % | 0,77 |
| + distancia al aro (con interacción) | 70 % | 0,77 |
| + velocidad de cierre, "delante" y defensores cerca | 72 % | 0,79 |
| + tipo de tiro (en recepción, desde la pintura) | 73 % | 0,80 |

Lo que más pesa es la distancia del defensor; después, que esté delante. La velocidad de cierre no aporta.

**Regla equivalente** (el umbral que mejor acierta por zona): bien defendido si el defensor está a menos de

| Zona (distancia al aro) | Tiros | Umbral | Acierto |
|---|---|---|---|
| Menos de 6 pies | 527 | 3,25 pies | 73 % |
| 6 a 22 pies | 400 | 3,75 pies | 66 % |
| Más de 22 pies | 504 | 4,25 pies | 75 % |

Alrededor de una cuarta parte de la etiqueta depende de lo que el tracking no ve (manos, altura, postura).

## 8.3 `blowby`

| | Con `blowby` (149) | Sin `blowby` (510) |
|---|---|---|
| Separación con el defensor al inicio | 4,2 pies | 5,3 |
| Separación al final | 6,6 pies | 3,9 |
| Acaba más cerca del aro que su defensor | **85 %** | 42 % |

En las penetraciones desde bloqueo: 81 % frente a 46 %.

La etiqueta mide lo que dice. Pero esas penetraciones acaban igual que el resto: tiro cerca del aro 41 % frente a 36 %, pase fuera 23 % frente a 29 %, pérdida 4 % en ambas. **La ventaja muere en la ayuda.** Por eso "le rebasan" no cuenta como ventaja del defensor del balón.

## 8.4 `shotQuality`

**Calibración** frente al acierto real (quintiles, 1.358 tiros con todas las medidas):

| Calidad media | Acierto real |
|---|---|
| 22 | 20 % |
| 33 | 29 % |
| 39 | 36 % |
| 46 | 51 % |
| 74 | 73 % |

Funciona como un porcentaje de acierto esperado. Correlación con meter o fallar: 0,40.

**Qué la explica** (regresión lineal, R²):

| Variables | R² |
|---|---|
| Distancia al aro | 0,22 |
| + triple | 0,24 |
| + distancia del defensor | 0,38 |
| + nivel de contestación | 0,49 |
| + tipo de tiro, en recepción, desde la pintura, botes | 0,56 |
| + "delante", defensores cerca, velocidad de cierre | 0,58 |

Esto respalda usar puntos esperados (calidad × valor del tiro) como objetivo del PoA.
