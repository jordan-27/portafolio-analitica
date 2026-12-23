# Hurto de motocicletas en Medellín, 2014-2022

Análisis de 40.511 hurtos con coordenadas en las 16 comunas urbanas de Medellín.

**Autor:** Jordan Castiblanco, Universidad Nacional de Colombia. Proyecto del curso Análisis Geoespacial, 2026-2.

[Tablero interactivo](https://jordan-27.github.io/portafolio-analitica/seguridad/) · [Artículo (PDF)](articulo/Patrones_espacio_temporales_del_hurto_de_motocicletas.pdf) · [Presentación (PDF)](presentacion/presentacion_final.pdf) · [Notebooks](notebooks/)

## Preguntas

1. ¿Dónde se concentra el hurto y cómo cambia en el tiempo?
2. ¿Cambia el patrón al mirar barrios o comunas?
3. ¿Se asocia el hurto con la cercanía a vías principales?

## Resultados

### 1. El hurto se concentra y el foco se mueve

![Barrios foco en 2014-2016, 2017-2019 y 2020-2022](figura/13_fig_lisa_periodos.jpg)

- 39 barrios foco reúnen el 31,2 % de los hurtos en cerca del 12,5 % del área urbana.
- La Candelaria pasa de 14 barrios foco en 2014-2016 a 7 en 2020-2022; Aranjuez pasa de 6 a 12.
- El total anual varía sin una tendencia clara. El halado (hurto de la moto estacionada) pasa del 47,5 % de los casos en 2014 al 82,7 % en 2022. No se puede descartar que parte del cambio venga de la forma de clasificar el registro.

### 2. La escala cambia la conclusión

| Unidad | I de Moran | p |
|---|---:|---:|
| 269 barrios | 0,631 | 0,001 |
| 16 comunas | -0,035 | 0,373 |

Al agregar por comuna, los barrios críticos se mezclan con los tranquilos y el foco deja de verse.

### 3. Más cerca de las vías principales hay más hurtos

![Efecto local de la distancia a vías principales](figura/14_fig_gwr_efecto_local.jpg)

| Modelo | Cambio en la tasa por cada 100 m más de distancia |
|---|---:|
| Binomial negativo | -29 % (IC 95 %: -34,5 % a -23,6 %) |
| SAR, máxima verosimilitud (efecto directo) | -23 % |
| GWR (barrios con efecto significativo) | -19 % a -75 % |

La asociación es más fuerte en el centro y no se detecta en Doce de Octubre ni Santa Cruz. La distancia explica solo una parte pequeña de las diferencias entre barrios (pseudo R² de 0,017).

## Datos

| Fuente | Contenido | En el repositorio |
|---|---|---|
| MEData [1] | 86.410 registros de hurto de moto | No; se descarga aparte |
| GeoMedellín [2] | Barrios, comunas y vías del POT 2014 | Sí, en `datos_originales/` |

Se conservaron los hurtos con coordenada válida, dentro de una comuna urbana y ocurridos entre 2014 y 2022, único periodo con registro completo de coordenadas.

El archivo original incluye edad, sexo, estado civil y ocupación de las víctimas. Por eso aquí solo se publican las tablas derivadas, sin esas variables. Las tablas de hurtos conservan fecha, modalidad y coordenadas.

## Método

| Etapa | Notebooks |
|---|---|
| Verificación y depuración | `01`, `02`, `04` |
| Distancia a vías en ráster de 25 m | `03`, `05`, `06`, `07` |
| Patrones de puntos: KDE, centrografía, funciones G y F | `08a`, `08b` |
| Regresión binomial negativa | `09` |
| Autocorrelación espacial (Moran, LISA) y k-means | `10` |
| Diagnóstico de residuos | `11` |
| Dependencia y heterogeneidad espacial: SAR y GWR | `12`, `14` |
| Cambio temporal | `13` |

## Reproducir

1. Instala las dependencias desde la raíz del repositorio: `pip install -r requirements.txt`.
2. Para los notebooks `01`, `02` y `04`, descarga el registro de [MEData](https://medata.app.medellin.gov.co/dataset/1-027-23-000014) y guárdalo como `datos_originales/hurto_de_moto.csv`. El análisis usa la versión ingerida el 6 de marzo de 2025; una versión posterior puede dar cifras distintas.
3. Ejecuta los notebooks en orden, desde la carpeta `notebooks/`.

Los demás notebooks funcionan sin esa descarga, porque las tablas intermedias están en `salidas/`.

### Tablero

`python tablero/generar_datos.py` crea `docs/seguridad/datos.js` a partir de `salidas/` y `datos_originales/`. El archivo contiene conteos agregados y límites de barrios simplificados a 12 m; no incluye la ubicación de los hurtos. Para verlo en tu equipo, abre `docs/seguridad/index.html`.

## Limitaciones

- Son delitos denunciados: puede haber subregistro y variar entre zonas.
- La tasa es por km², no por motocicleta. Una tasa alta puede reflejar más exposición y no más riesgo.
- Los resultados muestran asociación, no causa.
- La malla vial es de 2014 y faltan variables como comercio, flujo de personas y parque automotor.
- El LISA no corrige por comparaciones múltiples.

El artículo desarrolla estas y otras limitaciones.

## Referencias

1. Alcaldía de Medellín, Secretaría de Seguridad y Convivencia, SISC. (2018). *Hurto de moto* [Conjunto de datos]. MEData. https://medata.app.medellin.gov.co/dataset/1-027-23-000014
2. Alcaldía de Medellín, DAP. (s. f.). *Barrios y Veredas*; *Comunas y Corregimientos*; *POT48 Vías Urbano Rural* [Capas geográficas]. GeoMedellín.
3. Alcaldía de Medellín, Secretaría de Seguridad y Convivencia. (2025). *Balance delictivo y operativo: Semana 52* [Informe].
4. Ramírez, K. V., López, Y., Castro, J. y Ocampo, J. F. (2017). Factores geográficos que influyeron en la concentración del hurto de motocicletas en diez estaciones policiales del Valle del Cauca, entre el 2010 y el 2015. *Revista Criminalidad, 59*(2), 9-31.
5. *AnalisisGeoespacial* [Libro en línea]. (s. f.). https://edieraristizabal.github.io/AnalisisGeoespacial/

### Lecturas de contexto

- González Buitrago, G. H. (2022). *Análisis exploratorio espacio-temporal de la delincuencia en Colombia asociada al hurto de vehículos entre los años 2010-2019 mediante la integración de técnicas de minería de datos, geoestadística y SIG* [Trabajo de maestría]. Universidad Distrital Francisco José de Caldas.
- Pérez-Coronado, A. y otros. (s. f.). Caracterización del hurto a motos en Medellín: ¿por qué roban en unas zonas más que en otras? En *Decodificando la Seguridad, Convivencia y Vigilancia en Medellín: Talleres de datos*.
