# Documentación del análisis: defensa del bloqueo directo con show

Esta carpeta documenta de principio a fin qué hemos hecho, cómo y por qué. Está pensada para que cualquiera del equipo (o un revisor técnico) pueda entender cada regla, reproducir cada cifra y saber qué decisiones se tomaron y en qué orden.

`marco_teorico.md`, en la raíz del repositorio, es el documento de trabajo donde fuimos definiendo el marco. Su sección 9 recoge las reglas vigentes de forma resumida. Esta carpeta lo amplía con el detalle de implementación, los métodos y el historial completo.

## Cómo leerla

| Documento | Qué contiene |
|---|---|
| [01_datos_y_preparacion.md](01_datos_y_preparacion.md) | Datos de SkillCorner usados, sistemas de coordenadas, aro y problemas resueltos al cruzar eventos y tracking |
| [02_roles.md](02_roles.md) | Cómo se asignan Next, Goalkeeper y Last en cada bloqueo |
| [03_fases.md](03_fases.md) | Cuándo empieza y acaba cada fase y cuándo la gana la defensa |
| [04_tareas_y_ventajas.md](04_tareas_y_ventajas.md) | Cuándo falla cada rol, qué es una ventaja y cuándo se considera aprovechada |
| [05_atribucion_y_desenlaces.md](05_atribucion_y_desenlaces.md) | Primer responsable, desenlaces y diferencia entre ventaja y desenlace |
| [06_metodos_estadisticos.md](06_metodos_estadisticos.md) | Modelos, errores agrupados, remuestreo, circularidad |
| [07_poa.md](07_poa.md) | PoA (points of attack): definición, estimación, validación y robustez |
| [08_etiquetas_skillcorner.md](08_etiquetas_skillcorner.md) | Contraste de `contestLevel`, `blowby` y `shotQuality` con el tracking |
| [09_resultados.md](09_resultados.md) | Todos los resultados vigentes, con sus intervalos |
| [10_historial_de_decisiones.md](10_historial_de_decisiones.md) | Cada decisión en orden: qué se cambió, por qué y qué efecto tuvo |
| [11_reproducibilidad.md](11_reproducibilidad.md) | Scripts, órdenes, ficheros de salida y columnas |

## El análisis en cinco líneas

1. Tomamos los 615 bloqueos directos defendidos con show en 10 partidos de la ACB 2025-26 (608 con los cinco roles asignables).
2. A los tres defensores que no están en el 2c2 les asignamos un rol: Next, Goalkeeper o Last.
3. Partimos cada acción en fases (2c2, balón fuera, tiro) y definimos cuándo la gana la defensa.
4. Cada rol tiene tareas; cuando falla una y el ataque lo aprovecha, el ataque gana una ventaja.
5. El PoA pone precio en puntos esperados a cada tipo de ventaja; la red de ventajas muestra cómo se encadenan.

## Convenciones

- Distancias en pies (como el tracking de SkillCorner); tiempos en segundos o frames (25 frames = 1 s).
- "Defensor del balón" es el defensor del manejador; "defensor del bloqueador", el del bloqueador.
- Los porcentajes de éxito son siempre desde el punto de vista de la defensa.
- IC = intervalo de confianza del 95 %.
