# Participación electoral en Colombia, 2006-2018

Participación en siete votaciones presidenciales, por municipio: dónde se vota más, dónde menos y cómo ha cambiado.

**Autor:** Jordan Castiblanco. Proyecto propio con datos públicos.

[Tablero interactivo](https://jordan-27.github.io/portafolio-analitica/electoral/) · [Resultados](salidas/) · [Código](scripts/)

> El análisis mide cuánto se vota. No usa ni publica resultados de candidatos o partidos.

## Resultados

![Participación nacional por elección](figura/participacion_nacional.png)

- **La participación creció, con altibajos.** En primera vuelta pasó de 43,7 % en 2006 a 57,7 % en 2018, con una caída a 41,5 % en 2014.
- **La segunda vuelta no siempre atrae menos votantes.** Frente a la primera, los votos bajaron 10,0 % en 2010, subieron 19,7 % en 2014 y casi no cambiaron en 2018 (-0,4 %).
- **El aumento de 2014 fue muy desigual:** 70,7 % más votos en Atlántico y 4,8 % más en Bogotá.
- **La baja participación persiste.** 127 de 1.116 municipios estuvieron en el quinto más bajo en las cuatro primeras vueltas. Si no hubiera relación entre elecciones se esperarían cerca de 2.
- **Hay un patrón territorial claro.** Los municipios vecinos tienen niveles parecidos (I de Moran entre 0,51 y 0,64, p = 0,001).
- **Los municipios más poblados tienden a participar menos** (correlación de Spearman entre -0,26 y -0,37). La proporción urbana casi no se relaciona (-0,03 a 0,15).

![Participación por municipio, primera vuelta de 2018](figura/mapa_2018.png)

Son asociaciones. No demuestran por qué se vota más o menos en cada lugar.

## Datos

| Fuente | Contenido | Condiciones |
|---|---|---|
| Registraduría y CEDE, Universidad de los Andes [1, 2] | Votos por municipio en elecciones presidenciales | CC0 1.0 en el repositorio del CEDE |
| DANE [3] | Población por edad y municipio | Uso público con cita |
| DANE [4] | Límites municipales, MGN 2023 | Uso público con cita |

- Los votos se descargaron del portal de la Registraduría [1]. El CEDE publica el mismo repositorio con licencia CC0 [2].
- El archivo de votos de este proyecto conserva solo totales: candidatos (sumados), blancos, nulos y tarjetas no marcadas.
- No hay registros duplicados. Belén de Bajirá (27415) queda fuera en 2010, con unos 1.200 votos, porque no figura en la población del DANE.

## Método

- **Participación** = todos los votos depositados / población de 18 años o más.
- **No es la participación oficial**, que se calcula sobre el censo electoral. No se encontró ese censo por municipio como datos abiertos. La población en edad de votar permite comparar municipios y años con un mismo criterio.
- Se excluyen los votos en el exterior.
- **Autocorrelación espacial:** I de Moran con vecindad *queen* y 999 permutaciones.

## Reproducir

Desde esta carpeta, con las dependencias de `requirements.txt` de la raíz:

```bash
python scripts/03_analisis.py
python scripts/04_datos_tablero.py
python scripts/05_figuras.py
```

Los datos preparados están en `datos/`. Los scripts `01` y `02` los reconstruyen desde las fuentes [1, 3]. Los límites municipales se toman del [proyecto de dengue](../../salud/dengue-colombia/).

## Limitaciones

- **Residencia y lugar de votación pueden diferir.** Cuatro municipios superan el 100 % en la segunda vuelta de 2018. Eso no prueba por sí solo una irregularidad.
- **Cambio de serie en 2018.** El DANE usa otra proyección desde ese año. La población de 18 años o más queda 1,4 % por debajo de la tendencia anterior, así que la participación nacional de 2018 puede estar sobrestimada cerca de 1 punto. En el municipio típico la diferencia es de 2,2 %.
- La población incluye personas que no pueden votar, como extranjeros y militares activos.
- En zonas muy apartadas, las proyecciones de población son menos precisas.
- La serie termina en 2018, última elección presidencial disponible en la descarga de la Registraduría al momento de la consulta (diciembre de 2026).

## Referencias

1. Registraduría Nacional del Estado Civil, CEDAE. *Resultados electorales: descarga de datos*. https://cedae.registraduria.gov.co/datos-para-la-democracia/resultados-electorales/descarga-datos
2. Centro de Estudios sobre Desarrollo Económico, CEDE. (2026). *Resultados Electorales de Colombia* [Conjunto de datos]. Universidad de los Andes, DataHub. https://doi.org/10.71590/R2KLKI
3. DANE. *Proyecciones de población municipal por área, sexo y edad, 2005-2017 y 2018-2042*. https://www.dane.gov.co/index.php/estadisticas-por-tema/demografia-y-poblacion/proyecciones-de-poblacion
4. DANE. (2023). *Marco Geoestadístico Nacional, nivel municipio*. https://geoportal.dane.gov.co/servicios/descarga-y-metadatos/datos-geoestadisticos/
5. Torres, S., Barinas-Forero, A., Forero-Mesa, W., Sánchez, J. E., y Tibavisco, M. (2026). *Resultados electorales de Colombia*. Documentos CEDE, 2026-16. https://ideas.repec.org/p/col/000089/022385.html
