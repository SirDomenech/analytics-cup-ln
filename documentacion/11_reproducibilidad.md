# 11. Reproducibilidad

## 11.1 Entorno

- Python 3.11 con pandas, numpy (2.3) y scipy (1.16). En Windows: `py -3.11`.
- Eventos: `datos/skillcorner_open_data/json/` (en el repositorio).
- Tracking: no está en el repositorio (unos 550 MB). Se descarga de SkillCorner Open Data. Los scripts lo buscan de forma recursiva en la carpeta que se les pasa.

## 11.2 Orden de ejecución

Desde `analisis_marco/`, con `<eventos>` = carpeta de eventos, `<tracking>` = carpeta de tracking y `<salida>` = carpeta de resultados:

| Paso | Orden | Produce |
|---|---|---|
| 1 | `py -3.11 marco_pipeline.py <eventos> <tracking> <salida>` | `shows_roles_fases.csv` |
| 2 | `py -3.11 poa.py <eventos> <salida>/shows_roles_fases.csv <salida>` | `poa_coeficientes.csv`, `poa_acciones.csv` y el informe por pantalla |
| 3 | `py -3.11 red_ventajas.py <eventos> <salida>/shows_roles_fases.csv red_ventajas.html <salida>/poa_coeficientes.csv` | `red_ventajas.html` (usa `poa_acciones.csv` de la misma carpeta para los puntos esperados) |
| 4 | `py -3.11 diagrama_flujo.py <salida>/shows_roles_fases.csv flujo_ventajas.html` | `flujo_ventajas.html` |
| 5 | `py -3.11 estadistica.py <salida>/shows_roles_fases.csv` | Pruebas de las tareas (por pantalla) |
| 6 | `py -3.11 fase2_profundo.py <eventos> <tracking> <salida>/shows_roles_fases.csv` | `shows_roles_fases_fase2.csv` y consecuencias de la Fase 2 |
| 7 | `py -3.11 cadena.py <eventos> <tracking> <salida>/shows_roles_fases.csv <salida>/shows_roles_fases_fase2.csv` | `shows_roles_fases_cadena*.csv` y eslabones de la bola de nieve |
| 8 | `py -3.11 etiquetas.py <eventos> <tracking> <salida>` | `etiquetas_tiros.csv`, `etiquetas_drives.csv` |
| — | `py -3.11 origen_toques_pintura.py …` | Análisis auxiliar del origen de los toques de pintura (etapa 2) |

Los pasos 1, 6, 7 y 8 leen el tracking y tardan varios minutos. Los demás son rápidos.

## 11.3 Notebook

`entrega/analytics_cup_roles.ipynb` ejecuta todos los pasos anteriores en orden y muestra cada cifra de la entrega, incluido el contraste de etiquetas y la robustez del PoA. Variables: `SC_EVENTOS`, `SC_TRACKING` y `SC_SALIDA` (por defecto `resultados/`, ignorada por git). Los pasos ya hechos no se repiten salvo con `REHACER = True`. `entrega/executed_roles.ipynb` es la versión ejecutada.

## 11.4 Variables de entorno

| Variable | Valores | Efecto |
|---|---|---|
| `CRITERIO_TIRO` | `nivel` (por defecto), `nivel_tipo`, `valor` | Criterio de tiro bien defendido en la Fase 1 (ver [07_poa.md](07_poa.md)) |
| `POA_OBJETIVO` | `xp` (por defecto), `pts` | Objetivo del PoA: puntos esperados o puntos reales. Con `pts`, los ficheros salen con el sufijo `_pts`. |
| `MARGEN_LINEA` | pies (por defecto 0) | Margen para el cruce de la línea del bloqueo |

## 11.5 Columnas principales de `shows_roles_fases.csv`

| Columna | Qué es |
|---|---|
| `game`, `pick`, `possession`, `frame` | Identificación del bloqueo |
| `roles_ok` | Tiene los cinco roles asignables |
| `next`, `goalkeeper`, `last`, `sin_rol` | Id del defensor en cada rol |
| `next_atac`, `gk_atac`, `last_atac`, `sin_rol_atac` | Id de su atacante |
| `sin_next`, `lado` | Jugada sin Next; lado de la jugada (+1 / −1) |
| `f1_exito`, `f1_motivo` | Resultado y motivo de la Fase 1 |
| `hay_pase_fuera`, `pase_bloq` | Hubo pase fuera; hubo pase al bloqueador |
| `f2_exito`, `f2_toque`, `f2_liberado`, `f2_fin`, `f2_ini`, `f2_fin_frame` | Resultado, motivo y frames de la Fase 2 |
| `tiro`, `f3_exito`, `f3_motivo`, `ventaja_rebote` | Primer tiro y Fase 3 (no analizada) |
| `t_bloq`, `t_bal`, `t_next`, `t_next_esquina`, `t_last`, `t_gk` | Fallo de cada tarea de la Fase 1 (1 = falla) |
| `t2_*` | Fallo de cada tarea de la Fase 2 |
| `cruza_linea`, `linea_estado`, `linea_ayuda` | Cruce de la línea y si se aprovecha |
| `pase_estado`, `pase_ayuda` | Pase limpio al bloqueador y si se aprovecha |
| `rebasan_bal` | `blowby` del manejador (registrado, no cuenta) |
| `recup_estado`, `recup_seg`, `f2_seg`, `recup_d_ini`, `recup_d_fin` | Recuperación del defensor del bloqueador |
| `caida_antes`, `caida_despues` | Pase a la caída antes o después de recuperar |
| `secuencia` | Lista JSON `[frame, rol, motivo]` de todos los fallos y desenlaces, en orden |
| `n_fallos`, `n_ventajas` | Número de eventos y de ventajas (sin desenlaces) |
| `fracaso_accion`, `primer_responsable`, `primer_motivo`, `primer_frame` | Fracaso de la acción y su primer responsable |

## 11.6 Privacidad antes de publicar

Según el README del repositorio, antes de publicar hay que quitar nombres de jugadores, posiciones en pista y datos brutos de SkillCorner. Los CSV de salida contienen ids de jugadores y frames: no se publican. Los HTML solo muestran roles y recuentos.
