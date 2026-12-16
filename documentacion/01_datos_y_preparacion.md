# 1. Datos y preparación

## 1.1 Qué datos usamos

Solo los datos abiertos de SkillCorner del concurso: 10 partidos de la ACB 2025-26.

| Fuente | Fichero | Uso |
|---|---|---|
| Eventos | `{partido}_dynamic_events*.json` (en `datos/skillcorner_open_data/json/`) | Bloqueos (`picks`), pases, tiros, toques, penetraciones (`drives`), emparejamientos (`matchups`), rebotes, faltas, tiros libres, pérdidas |
| Tracking | `{partido}_tracking_data.jsonl.gz` (25 fps, ~550 MB; no está en el repositorio) | Posición de los 10 jugadores y del balón en cada frame |

Partidos: 191313, 114086, 114099, 114169, 114234, 114243, 178442, 179612, 184439, 188630.

No usamos agregados de temporada ni datos externos.

## 1.2 Qué bloqueos entran

- Bloqueos directos (`picks`) con `scrDefType = show`: **615**.
- Hacen falta exactamente tres defensores emparejados fuera del 2c2, con posición en el tracking en el frame del bloqueo. Se cumplen en **608**; los 7 restantes quedan fuera (`roles_ok = False`).
- Solo analizamos el show porque es la cobertura con muestra suficiente; ice, blitz, drop y switch tienen muy pocos casos.

## 1.3 Coordenadas: el problema principal al cruzar eventos y tracking

Eventos y tracking no usan el mismo sistema:

| | Eventos | Tracking |
|---|---|---|
| Sentido de ataque | Normalizado: el ataque siempre va hacia x negativo | Real: cada equipo ataca un aro distinto según el periodo |
| Eje y | Invertido respecto al tracking | Real |

Consecuencias y soluciones:

1. **Aro.** Si se tomaba el aro de las coordenadas de los eventos, las distancias al aro salían de unos 60 pies, imposibles. Ahora el aro se toma del tracking: `HOOP_X = 40,76` pies desde el centro (pista FIBA: 14 m − 1,575 m), con el signo del medio campo en el que está el manejador en el frame del bloqueo.
2. **Eje y.** Cuando una posición viene de un evento (por ejemplo `receiverLoc` de un pase) y se compara con el tracking, se usa `−y`.

## 1.4 El frame del bloqueo

El campo `frame` del bloqueo es el momento del contacto. En ese instante el manejador ya está casi en la línea del bloqueador (mediana: 2,6 pies). Por eso el lado de la jugada no se mide ahí sino 1 s antes (25 frames): ver [02_roles.md](02_roles.md).

## 1.5 Lectura del tracking

El tracking pesa mucho. `leer_tracking` en `marco_pipeline.py` lee el fichero línea a línea y solo parsea los frames que se piden: extrae el número de frame de los primeros caracteres de la línea sin parsear todo el JSON. Devuelve `{frame: {playerId: (x, y), 'ball': (x, y)}}`.

El pipeline hace dos lecturas por partido:
1. Los frames de los bloqueos y 1 s antes (roles).
2. Las ventanas de la Fase 1 y de la Fase 2 (cruce de línea, recuperación, ayudas, caídas).

## 1.6 Línea de tiempo de la posesión

Para cada posesión, `linea_tiempo` ordena por frame pases, tiros, pérdidas, penetraciones y bloqueos. Las fases se recorren sobre esta línea de tiempo.

## 1.7 Regiones de la pista

SkillCorner etiqueta regiones. Usamos:
- **Pintura:** `key` y `ra` (zona restringida).
- **Esquina:** cualquier región cuyo nombre contenga `corner`.

Para el rol Next también hace falta saber si un atacante está en la esquina con el tracking: `x` a más de 32 pies del centro (a menos de unos 14 pies de la línea de fondo) y `|y|` de 17 pies o más.

## 1.8 Python

Python 3.11 con pandas, numpy 2.3 y scipy 1.16. No usamos statsmodels ni scikit-learn: los modelos con errores agrupados, el remuestreo, la regresión ridge y las logísticas están programados con numpy y scipy.
