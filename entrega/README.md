# Roles defensivos en el bloqueo con show: ayuda, last y rebote

Analytics Cup 2.0 · Baloncesto (ACB 2025-26) · 10 partidos de SkillCorner

## Pregunta

¿Qué roles defensivos explican la calidad que concede una defensa de bloqueo con show, y cuál de ellos debemos reforzar? El objetivo de la defensa es que el rival no anote, así que medimos la calidad concedida por encima de lo esperado.

## Datos

Usamos solo los datos de SkillCorner de este concurso: tracking y eventos de 10 partidos de la ACB 2025-26. No usamos agregados de temporada ni otros datos externos.

## Métodos

**Residuo (criterio principal).** Para cada tiro, el residuo es la calidad oficial del tiro (`shotQuality`) menos la calidad esperada. La calidad esperada sale de un modelo lineal con contestación, distancia, triple y distancia del defensor más cercano (R² = 0,50, 1.433 tiros). Un residuo negativo indica que la defensa concedió menos de lo esperado.

**Roles.** Dentro de cada bloqueo con pase, definimos:
- **Ayuda:** defensor no asignado al receptor que entra a menos de 6 pies de él entre el pase y el tiro.
- **Ayuda buena:** la ayuda llega a 6 pies o menos del tirador 0,5 s antes del tiro, y su atacante no queda libre en el tiro (hay otro defensor a 6 pies o menos de él).
- **Last:** el defensor no asignado al receptor más cercano al aro en el tiro, en lado débil y a menos de 6 pies de su atacante.
- **Ventaja de rebote:** defensores menos atacantes (sin contar al tirador) a menos de 10 pies del aro en el momento del tiro.

**Rebote.** Para este rol el criterio es el rebote defensivo registrado, no el residuo, porque la ventaja de rebote afecta a las segundas oportunidades y no a la calidad del tiro.

**Estadística.** Los p-valores y los intervalos de confianza usan errores agrupados por partido. Los intervalos por partidos se obtienen con remuestreo de partidos (2.000 repeticiones).

## Resultados

| Rol | Muestra | Efecto | Estadística |
|---|---|---|---|
| Ayuda buena, lado fuerte | 291 ayudas (48 buenas) | −4,8 puntos, controlando distancia | p = 0,08 |
| Ayuda buena, lado débil | 264 ayudas (31 buenas) | −3,8 puntos, controlando distancia | p = 0,14 |
| Ayuda buena en bloqueos con show | 329 tiros con pase (39 con ayuda buena) | −8,4 puntos | p = 0,009 |
| *Last* (regla revisada) | 698 tiros (92 con last) | +0,6 puntos, controlando distancia | p = 0,65 |
| Ventaja de rebote, todos los tiros | 696 tiros con rebote registrado | OR = 1,61 por jugador | p < 0,001 |
| Ventaja de rebote, solo tiros con pase | 289 tiros | OR = 1,93 por jugador | p = 0,001 |
| Ventaja de rebote con radio de 6 pies | 696 tiros | OR = 1,19 por jugador | p = 0,28 |

La ayuda buena en bloqueos con show es el resultado con más señal: los tiros con ayuda buena concedieron 8 puntos menos de lo esperado. Las ayudas buenas por lado van en la misma dirección, pero sin significación estadística. *Last* no muestra efecto en la muestra actual.

En rebote, cada jugador de ventaja en la zona del aro aumenta la probabilidad de rebote defensivo. Con ventaja 0, la defensa gana el rebote en el 61 % de los casos; con ventaja +2, en el 75 %.

Show por sí solo no se asocia a menos rebote defensivo cuando controlamos la ventaja (OR = 0,66, p = 0,21). Show / Under no concede significativamente menos que Show / Over (−3,8 puntos, p = 0,20; 38 casos under).

## Limitaciones

- **Diez partidos.** Son tendencias para reforzar la defensa, no conclusiones sobre la liga.
- **Asociación, no causa.** La ayuda buena y la calidad concedida se relacionan, pero no demostramos que una cause la otra.
- **Residuo y tirador.** El modelo de calidad esperada no incluye la habilidad del tirador, así que el residuo puede reflejar en parte quién lanza.
- **Solapamiento.** La definición de ayuda buena incluye la distancia del defensor al tirador, que ya forma parte del modelo de calidad esperada.
- **Muestra de tiros.** Solo medimos tiros con pase y con ayuda identificable. Ice, blitz y sin cobertura tienen muy pocos casos.
- **No medimos tamaño ni orientación del cuerpo.** Los datos tienen posición y velocidad, pero no altura ni postura.

## Decisiones tomadas después de ver resultados

Algunas definiciones se ajustaron tras ver los primeros resultados, y lo indicamos para que se lean como tales:
- **Lado del pase:** la segunda definición (356 casos) sustituyó a la primera (46 casos).
- **Recuperación del defensor del bloqueador:** la segunda definición sustituyó a la primera, que daba nulo.
- **Last:** la regla pasó de "lado débil" a "lado débil y a menos de 6 pies de su atacante", porque la primera aparecía en el 40 % de los tiros.
- **Radio de rebote:** 10 pies se eligió después de ver también el de 6 pies, que se reporta como sensibilidad.

## Reproducibilidad

El cuaderno `analytics_cup_roles.ipynb` reproduce todas las cifras de este documento con Python (pandas, numpy, scipy, statsmodels, scikit-learn). Para ejecutarlo:

1. Instala las dependencias con `pip install -r requirements.txt`.
2. Coloca los archivos de los 10 partidos en una carpeta y define `SC_DATA` con su ruta.
3. Ejecuta el cuaderno de principio a fin.

No se usa ningún dato externo al concurso ni se incluyen los datos en el repositorio.
