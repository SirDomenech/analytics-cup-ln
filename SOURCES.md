# Origen de cada carpeta y archivo

Repositorio de trabajo del equipo para la Analytics Cup 2.0 de SkillCorner (baloncesto ACB 2025-26, región Europa). Uso privado: no publicar nombres de jugadores ni datos brutos.

| Carpeta / archivo | Qué es | Origen |
|---|---|---|
| `datos/skillcorner_open_data/json/` | Eventos dinámicos (`*_dynamic_events*.json`) y datos de partido (`*_game_data*.json`) de 10 partidos | **SkillCorner Open Data** (repositorio público de SkillCorner, ACB 2025-26). Descargado por Miguel Domenech |
| `datos/skillcorner_open_data/tracking/` | Tracking a 25 fps (`*_tracking_data*.jsonl.gz`, `114169_tracking_data.jsonl_2`) | **SkillCorner Open Data**. Archivos grandes en Git LFS |
| `datos/skillcorner_open_data/docs/` | Documentación de cada tipo de evento (`picks.md`, `shots.md`, `chances.md`, etc.) | **SkillCorner Open Data**, documentación del repositorio (README y esquema de datos) |
| `referencias/attachment.txt`, `referencias/attachment-cff63a27.txt` | Calendario y reglas del concurso (Analytics Cup 2.0) | **Documentación oficial del concurso SkillCorner**, subida por Miguel Domenech. Resumen de fechas: entrega 18 dic 2026, final Europa 17 feb 2027 (París) |
| `referencias/LN_Data_claves_diseno_estaticos_y_videos.md` | Guía de marca de Last Number Data (colores, fuentes) | **Creada por Miguel Domenech** (identidad de LN Data) |
| `referencias/1795*_image.png` | Capturas de pantalla de trabajo | **Miguel Domenech** (capturas durante la sesión) |
| `analisis/` | Scripts Python y CSV del análisis (residuos, roles, notas, métricas por estilo de defensa, ventaja de rebote) | **Creado en la sesión de trabajo con Claude** a partir de los datos de SkillCorner. Las posiciones de cancha (`plantilla_posiciones*.csv`, `ficha_jugadores_cancha.csv`) son **dato de Miguel Domenech** (rellenado a mano, solo uso interno) |
| `dashboard/` | Código y configuración del dashboard "Defensive role detection" (`dash_index.html`, `d_*.json`, `ds_*.json`) | **Creado con Claude** a partir de los CSV de `analisis/`. Las notas de ficha de jugador se calculan ahí |
| `entrega/` | Material para la entrega (README, handoff para Lluis, notebook, script de roles, licencia MIT) | **Creado con Claude** para Miguel y Lluis Navarro |
| `exploracion_previa/` | Análisis anteriores (consistencia, ayuda buena, LAST, over, factores de ayuda, amenaza de pos.) | **Creado con Claude** en sesiones previas. Sin pickles (regenerables) |

## Avisos
- Los agregados de temporada (`acb_shotsaggregates_20252026`, GitHub de SkillCorner) **no** se usan en la entrega: descalifican. No están en este repo.
- Vídeos (.mov/.mp4) **no** se han subido: son grabaciones de pantalla y material de otros proyectos.
- Los nombres de jugadores solo aparecen en archivos de `analisis/` y `dashboard/`. El repo debe ser privado hasta quitarlos para la entrega.

## Tracking no incluido en el repositorio
La carpeta `datos/skillcorner_open_data/tracking/` (~550 MB, archivos `*_tracking_data*.jsonl.gz`) **no está en el repositorio**: no se pudo subir por límite de red del entorno de trabajo. Para trabajar, descárgala de SkillCorner Open Data y colócala en esa carpeta.
