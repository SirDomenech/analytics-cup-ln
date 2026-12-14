# LN Data · Claves de diseño: colores, fondos y tipografía

**Para piezas estáticas (RRSS) y vídeos de marca**

Este documento resume las decisiones de diseño que hemos aplicado en las publicaciones de LN Data:

- Ranking, cartas de tiro, comparativas, Valencia con y sin Shorts, crónica Estudiantes–Gran Canaria y evolución de Birutis.
- Los vídeos de Marcelinho Huertas y Gio Shermadini.

El objetivo es que los vídeos sigan exactamente el mismo sistema. Complementa a la *Guía de creatividades para RRSS (v3)*.

---

## 1. Tipografía

- **Familia única: DM Sans.**
- **Peso principal: Bold (700)** en titulares, cifras, etiquetas y pie.
- **Peso regular (400) solo para texto secundario:** tiempos, nombres de jugadores dentro de una anotación, aclaraciones y contexto. Nunca para titulares ni cifras.
- **Mismo dibujo en todos los tamaños** (en código: `font-optical-sizing: none`), para que el titular no se vea más fino que el resto.
- **La jerarquía se marca con el tamaño y el color, no con el grosor.**

### Tamaños de referencia

| Elemento | 1080 × 1350 (4:5) | 1200 × 630 (horizontal) | Vídeo 1920 × 1080 |
|---|---|---|---|
| Titular | 54–64 px | 36 px | 72–90 px |
| Cifra destacada | 40–76 px | 26–28 px | 120 px o más |
| Subtítulo | 21–23 px | 16 px | 32–36 px |
| Kicker (etiqueta superior) | 18–20 px, mayúsculas, espaciado 3 px | 15 px, mayúsculas | 24–28 px, mayúsculas |
| Anotaciones en gráficas | 13–17 px | 12–15 px | 22–28 px |
| Pie | 12–13 px | 12 px | 18–20 px |

En vídeo, los textos se leen durante pocos segundos y a menudo en móvil, así que van más grandes en proporción que en las piezas estáticas.

---

## 2. Paleta de marca

| Uso | Color | HEX |
|---|---|---|
| Principal | Negro | `#000000` |
| Acento | Naranja LN Data | `#fd6a0f` |
| Soporte | Blanco | `#FFFFFF` |
| **Fondo corporativo de vídeo y marca** | Azul noche | `#121933` |
| Marca LN de fondo (sobre el azul) | Gris azulado | `#394053` |

### Grises de apoyo (piezas sobre blanco)

| Uso | HEX |
|---|---|
| Texto secundario | `#4D4D4D` |
| Texto terciario y pie | `#5C5C5C` |
| Valores que pierden en una comparativa | `#8A8A8A` |
| Etiquetas de zona en gráficas ("Estudiantes (MOV) por delante") | `#9E9E9E` |
| Bordes de tarjeta y líneas | `#E5E5E5` |
| Fondo de tarjeta | `#F5F5F4` |

### Colores funcionales

| Uso | HEX |
|---|---|
| Mejor valor en comparativas (fondo de la cifra) | Verde menta `#C5E8D2` con número negro |
| Diferencia positiva sobre blanco | Verde `#15803D` |
| Diferencia positiva sobre fondo oscuro | Verde menta `#C5E8D2` |

---

## 3. Fondos

### 3.1 Piezas estáticas

| | Blanco | Negro | Naranja |
|---|---|---|---|
| **Cuándo** | Cartas de jugador, crónicas y piezas con mucha gráfica (el más usado) | Formato principal del feed | Piezas destacadas: récords, el nº 1, datos virales |
| Fondo | `#FFFFFF` | `#000000` | `#fd6a0f` |
| Texto principal | `#000000` | `#FFFFFF` | `#000000` |
| Texto secundario | `#4D4D4D` | `#B3B3B3` | `#1F1F1F` |
| Tarjetas | `#F5F5F4`, borde `#E5E5E5` | `#0F0F0F`, borde `#262626` | Negras |
| Marca de agua (isotipo LN) | Naranja al 14 % | Blanco al 9 % | Negro al 20 % |

La marca de agua es el isotipo LN grande, a sangre, saliendo por arriba y por la derecha, detrás del contenido.

### 3.2 Vídeos y piezas de marca

El **fondo corporativo** es el del vídeo de Marcelinho y Shermadini:

- **Azul noche `#121933`** a pantalla completa.
- **Marca LN en gris azulado `#394053`**, grande, recortada por los bordes y con la misma posición que en la portada de Substack.
  - En horizontal (1920 × 1080) es la portada tal cual, sin texto, logo ni pie.
  - En cuadrado (1080 × 1080) y 4:5 (1080 × 1350), la misma marca a escala, con el mismo borde izquierdo.
- **Sin dibujos de cancha** (líneas de triple, zona, aro). Los probamos y se descartaron: o se dibujan a medida reglamentaria o no se ponen.

Sobre este fondo:

| Elemento | Color |
|---|---|
| Texto principal | Blanco |
| Acentos (cifra clave, palabra destacada, kicker) | Naranja `#fd6a0f` |
| Tarjetas, iconos y píldoras de año | Un azul algo más claro que el fondo `[HEX por confirmar]` |
| Serie principal en gráficas | Blanco |
| Serie destacada en gráficas | Naranja |

Probamos dos alternativas que quedaron descartadas como fondo principal:

- **Negro:** funcionaba, pero el azul con la marca refuerza más la identidad.
- **Naranja degradado:** obliga a pasar los textos a negro, porque el blanco sobre naranja se lee mal.

---

## 4. Logos

### Logo completo de LN Data (cabecera, a la izquierda)

| Fondo | Versión |
|---|---|
| Blanco | Negro con "Advanced Stats" en naranja |
| Negro | Blanco con "Advanced Stats" en naranja |
| Naranja | Todo negro |
| **Azul corporativo (vídeo)** | **Marca LN en naranja y texto en blanco** |

### Isotipo LN

- **Firma en el pie,** junto a **@LN_Data**. En vídeo, en naranja.
- **Marca de agua** en piezas estáticas (ver 3.1). En vídeo no hace falta, porque la marca ya forma parte del fondo.

### Competición y equipos

- **Logo de la competición** en la cabecera, a la derecha, seguido de una línea vertical fina y la temporada o el rango de años (`2026–27`, `2019-26`). Siempre en la versión oficial adecuada al fondo: clara sobre azul o negro, a color sobre blanco.
- **Escudos de los equipos** junto al nombre del equipo (subtítulo, resultado, tablas y etiquetas de zona en gráficas). En fondos oscuros, si el contorno del escudo es oscuro, se le añade un borde fino claro (lo hicimos con el escudo de Tenerife).
- **Logos dentro de gráficas:** van incrustados en la propia gráfica para que no desaparezcan al exportar.

---

## 5. Colores de equipo

Cuando una serie representa a un equipo concreto, se usan los **colores oficiales del club**, no los de LN Data:

| Equipo | Línea y puntos | Relleno o tono claro |
|---|---|---|
| Movistar Estudiantes (MOV) | `#528EC8` | `#DCE8F4` |
| Cajasiete Gran Canaria (CGC) | `#FCD017` | `#FEF3C4` |
| Estrella Roja | `#EB1926` | — |

Reglas:

- El color del equipo se aplica a línea, puntos, relleno, círculos numerados y leyenda, todo a la vez.
- **El texto nunca va en el color claro de un equipo.** Sobre amarillo o colores claros, los números van en negro.
- Dentro de las gráficas, los equipos se nombran por sus **siglas** (MOV, CGC) y la primera vez aparece el nombre completo con la sigla: "Estudiantes (MOV)".

---

## 6. Gráficas

| Tipo | Sobre fondo claro | Sobre fondo oscuro (vídeo) |
|---|---|---|
| Serie principal | Negro | Blanco |
| Serie destacada o ganadora | Naranja | Naranja |
| Series de equipos | Colores oficiales (sección 5) | Colores oficiales (sección 5) |
| Franjas de un tramo temporal | Gris muy suave (negro al 5 %) | Blanco al 5–8 % |
| Contexto (por ejemplo, otra liga u otro equipo) | Franja gris; la etapa destacada, en naranja suave | Franja azul más clara; la etapa destacada, en naranja |

- **Mapa de tiro:** dos paletas aprobadas (LN Data: naranja, gris, negro y blanco; o la original: verde, beige, rosa y blanco). Las dos están descritas en la guía v3.
- **Evolución del marcador:** línea quebrada con un punto por canasta, relleno hasta el cero y separadores discontinuos entre cuartos.
- **Máximas o cifras récord:** punto más grande con borde blanco y texto 2–4 px mayor que el resto de anotaciones.
- **Anotaciones dentro de la gráfica,** con esta jerarquía:
  - Titular del momento en mayúsculas y gris oscuro, en negrita.
  - Dato en negro, en negrita.
  - Contexto en gris, en regular.
  - Numeradas por equipo con un círculo de su color.

---

## 7. Reglas de texto y contraste

- **Kicker** (etiqueta encima del titular):
  - Sobre blanco: negro, con un cuadrado naranja delante.
  - Sobre negro o azul: en naranja.
  - Siempre en mayúsculas y con espaciado.
- **Palabra o cifra destacada:**
  - En naranja sobre fondos oscuros.
  - Sobre blanco se destaca solo con tamaño o color de fondo funcional, nunca con texto naranja.
- **Nunca texto naranja sobre blanco ni texto blanco sobre naranja.**
- **Lo destacado se marca cambiando el color del texto,** sin rótulos ni bloques detrás. La excepción es la cifra ganadora de las comparativas, que lleva su fondo verde menta.
- **El resultado de un partido y los nombres de equipo no se parten de línea** (`white-space: nowrap`).

---

## 8. Estructura común (estáticos y vídeo)

1. **Cabecera:** logo LN Data a la izquierda · logo de competición + temporada a la derecha.
2. **Kicker + titular + subtítulo** (con escudo cuando hay un equipo).
3. **Contenido:** gráfica, tabla o cifras.
4. **Pie:** isotipo + @LN_Data a la izquierda · `Fuente: [fuente] · Last Number Data` y avisos de muestra a la derecha.

En vídeo, la cabecera y el pie se mantienen fijos durante todas las escenas y solo cambia el contenido central.

---

## 9. Adaptación a vídeo

- **Formatos:** horizontal 1920 × 1080 (web, YouTube, Substack), cuadrado 1080 × 1080 y 4:5 1080 × 1350 (Instagram y LinkedIn). Si se pide para Stories o Reels, 9:16 (1080 × 1920).
- **Cada formato se recompone,** no se recorta del horizontal.
- **Una idea por escena,** con su kicker en naranja y mayúsculas (por ejemplo, "ACUMULADO POR TEMPORADA").
- **Escena de cifra:** un solo número grande en naranja con una frase corta en blanco (por ejemplo, "32,9 % de las canastas de Shermadini, asistidas por Marcelinho").
- **Escena de cierre:** marca LN grande y el lema "Datos que cuentan **historias**", con "historias" en naranja.
- **Movimiento:** suave y al servicio del dato. Por ejemplo, una línea que se dibuja y un balón que la recorre con una pausa en cada hito, o iconos que se asientan sobre su punto. Sin fondos animados que distraigan.
- **Duración orientativa:** 15–20 segundos (el de Marcelinho y Shermadini dura unos 18,5).
- **Fotos de jugadores:** recortadas sin fondo, como en las piezas estáticas.
- **Fuente siempre visible** en el pie durante todo el vídeo.

---

## 10. Checklist rápido

- [ ] DM Sans Bold en todo; regular solo en texto secundario.
- [ ] Fondo correcto para el formato: blanco, negro o naranja en estáticos, y azul `#121933` con marca `#394053` en vídeo.
- [ ] Naranja `#fd6a0f` como único acento de marca.
- [ ] Colores oficiales para series de equipos, con siglas dentro de las gráficas.
- [ ] Logos en su versión correcta para el fondo.
- [ ] Ningún texto naranja sobre blanco ni blanco sobre naranja.
- [ ] Cabecera y pie con la misma estructura.
- [ ] Fuente y avisos de muestra en el pie.
