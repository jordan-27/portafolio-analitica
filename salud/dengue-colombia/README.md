# Dengue en Colombia, 2007-2024

Análisis de 18 años de casos semanales por municipio, con canal endémico y pronóstico a 1, 4 y 8 semanas.

**Autor:** Jordan Castiblanco. Proyecto propio.

[Tablero interactivo](https://jordan-27.github.io/portafolio-analitica/salud/) · [Resultados](salidas/) · [Código](scripts/)

## Preguntas

1. ¿Dónde y cuándo se concentra el dengue?
2. ¿Qué semanas tuvieron más casos de lo esperado?
3. ¿Con cuánta anticipación se pueden pronosticar los casos, y es mejor que un método simple?

## Resultados

### 1. 2024 fue el peor año de la serie

![Incidencia anual de dengue](figura/incidencia_anual.png)

- Hubo 312.154 casos con procedencia nacional: 593 por cada 100.000 habitantes, frente a 355 en 2010.
- 26 municipios suman la mitad de los casos de 2007 a 2024.

![Incidencia por municipio en 2024](figura/mapa_2024.png)

### 2. El modelo supera al promedio histórico, pero por poco al método más simple

![Pronóstico a 4 semanas](figura/pronostico_4_semanas.png)

Error entre 2019 y 2024, promedio de 32 departamentos y 313 semanas:

| Método | MAE, 1 sem. | MAE, 4 sem. | MAE, 8 sem. | Error log, 4 sem. |
|---|---:|---:|---:|---:|
| **Modelo (ridge + boosting)** | 10,7 | 19,1 | 29,4 | 0,359 |
| Repetir la última semana | 10,5 | 19,6 | 31,7 | 0,386 |
| Mediana histórica | 59,2 | 59,2 | 59,2 | 0,969 |
| Mismo periodo del año anterior | 64,9 | 64,9 | 64,9 | 1,046 |

- **En error relativo (logarítmico) la mejora es estable:** 9,0 %, 7,0 % y 7,7 % a 1, 4 y 8 semanas. Los intervalos del 95 % no incluyen el cero.
- **En número de casos (MAE) la mejora no se distingue del azar** en ningún horizonte. A 1 semana, el modelo es incluso un 2,6 % peor.
- Los intervalos nominales del 80 % contuvieron el 85 %, 83 % y 81 % de las observaciones por departamento. En la serie nacional a 8 semanas bajan al 76 %.

### 3. Sirve para seguir un brote, no para anticipar su inicio

Se considera alerta superar el percentil 75 del canal endémico. A 4 semanas:

| Método | Detecta semanas sobre lo esperado | Alertas correctas | Anticipa el inicio |
|---|---:|---:|---:|
| Modelo | 82 % | 84 % | 32 % |
| Repetir la última semana | 83 % | 84 % | 28 % |

Con solo el historial de casos no se anticipan la mayoría de los inicios. Para mejorarlo habría que incorporar clima, serotipos circulantes e índices del mosquito.

## Datos

| Fuente | Contenido | Licencia |
|---|---|---|
| INS, SIVIGILA, [2007-2021](https://www.datos.gov.co/d/4hyg-wa9d) [1] | Casos por semana, municipio y evento | CC BY-SA 4.0 |
| INS, SIVIGILA, [2022-2024](https://www.datos.gov.co/d/wns8-p38i) [2] | Igual que la anterior | CC BY 4.0 |
| DANE [3, 4] | Población municipal, 2005-2042 | Uso público con cita |
| DANE [5] | Límites municipales, MGN 2023 | Uso público con cita |

- Se usan los eventos 210 (dengue), 220 (dengue grave) y 580 (mortalidad por dengue).
- **Validación:** los totales coinciden con los informes del INS de 2022 (67.031 casos), 2023 (128.132) y 2024 (312.643 casos y 284 muertes) [6-8].
- Se excluyen los casos del exterior o de procedencia desconocida. Por eso 2024 suma aquí 312.154.
- Los datos son conteos agregados, sin información de pacientes.

## Método

- **Canal endémico:** percentiles 25, 50 y 75 de la incidencia semanal de hasta siete años previos, con una ventana de una semana antes y después.
- **Pronóstico:** un modelo conjunto para 32 departamentos predice el cambio del logaritmo de los casos. Usa las nueve últimas semanas, el mismo periodo del año anterior, la situación nacional, la población y la estacionalidad. El resultado es el promedio simple de una regresión ridge y un boosting de árboles.
- **Evaluación:** para cada año de 2019 a 2024 se entrena solo con años anteriores. Los intervalos se calibran con los errores del año previo.
- **Solidez de la mejora:** bootstrap por bloques de 13 semanas, con 4.000 repeticiones.
- Bogotá se excluye del pronóstico porque su altitud impide la transmisión local.

## Reproducir

Desde esta carpeta, con las dependencias de `requirements.txt` de la raíz:

```bash
python scripts/04_descriptivo.py
python scripts/05_pronostico.py
python scripts/06_datos_tablero.py
python scripts/07_figuras.py
```

Los datos ya depurados están en `datos/`. Los scripts `01`, `02` y `03` los reconstruyen desde las fuentes; `02` y `03` necesitan los archivos del DANE [3-5].

## Limitaciones

- Son casos notificados: hay subregistro, y puede variar entre territorios y años.
- El pronóstico se evaluó con datos definitivos. En tiempo real, los retrasos en los reportes aumentarían el error.
- La incidencia usa la población total. El INS usa la población en riesgo, por eso publica tasas más altas (937,4 en 2024).
- La proporción de casos graves cae del 16,5 % en 2007 al 1,0 % en 2024. No debe leerse solo como mejora clínica: los criterios de clasificación y notificación pudieron cambiar.
- El modelo no incluye clima, serotipos ni control vectorial.
- La serie termina en 2024, último año publicado por el INS en datos abiertos al momento de la consulta (diciembre de 2026).

## Referencias

1. Instituto Nacional de Salud. *Datos de Vigilancia en Salud Pública de Colombia* [Conjunto de datos]. Datos Abiertos Colombia. https://www.datos.gov.co/d/4hyg-wa9d
2. Instituto Nacional de Salud. *SIVIGILA* [Conjunto de datos]. Datos Abiertos Colombia. https://www.datos.gov.co/d/wns8-p38i
3. DANE. *Proyecciones de población municipal por área, 2005-2017*. https://www.dane.gov.co/index.php/estadisticas-por-tema/demografia-y-poblacion/proyecciones-de-poblacion
4. DANE. (2025). *Proyecciones de población municipal por área geográfica, 2018-2042*. Misma página.
5. DANE. (2023). *Marco Geoestadístico Nacional, nivel municipio*. https://geoportal.dane.gov.co/servicios/descarga-y-metadatos/datos-geoestadisticos/
6. Instituto Nacional de Salud. *Informe de evento: dengue, 2022*. https://www.ins.gov.co/buscador-eventos/Informesdeevento/DENGUE%20INFORME%20DE%20EVENTO%202022.pdf
7. Instituto Nacional de Salud. *Informe de evento: dengue, 2023*. https://www.ins.gov.co/buscador-eventos/Informesdeevento/DENGUE%20INFORME%20DE%20EVENTO%202023.pdf
8. Instituto Nacional de Salud. *Informe de evento: dengue, 2024*. https://www.ins.gov.co/buscador-eventos/Informesdeevento/DENGUE%20INFORME%20DE%20EVENTO%202024.pdf
