# Cobranza de cartera: ¿a quién contactar primero?

Modelo de riesgo de impago y pérdida esperada para ordenar la gestión de cobranza según la capacidad del equipo.

**Autor:** Jordan Castiblanco. Proyecto propio.

[Tablero interactivo](https://jordan-27.github.io/portafolio-analitica/finanzas/) · [Resultados](salidas/) · [Código](scripts/)

> Los datos son públicos y anónimos, de clientes de tarjeta de crédito en Taiwán en 2005. El proyecto demuestra el método. No describe el mercado colombiano.

## Pregunta

Si el equipo solo puede contactar a una parte de los clientes, ¿a cuáles conviene llamar para cubrir la mayor parte del saldo que no se va a pagar?

## Resultados

![Saldo impago cubierto por estrategia](figura/estrategias.png)

| Clientes contactados | Pérdida esperada (modelo) | Regla simple | Mayor saldo | Ventaja frente a la regla simple (IC 95 %) |
|---:|---:|---:|---:|---:|
| 5 % | 42,7 % | 42,1 % | 28,8 % | 0,6 puntos (-0,8 a 1,6) |
| 10 % | 59,2 % | 57,7 % | 44,0 % | 1,5 puntos (0,4 a 2,6) |
| 20 % | 77,1 % | 74,8 % | 64,0 % | 2,3 puntos (1,5 a 3,3) |
| 30 % | 86,7 % | 84,1 % | 77,1 % | 2,6 puntos (2,0 a 3,1) |

- **Lo decisivo es combinar riesgo y saldo.** Ordenar solo por probabilidad de impago cubre el 54 % con el 20 % de contactos.
- **La regla simple es difícil de superar.** Multiplica la tasa de impago de cada nivel de atraso por el saldo. El modelo mejora poco, y con el 5 % de contactos la diferencia no es concluyente.
- **Las probabilidades están bien calibradas** en los grupos de mayor riesgo: en el 10 % más alto se previó 67,8 % y se observó 70,0 %. En los dos grupos de menor riesgo el modelo sobrestima cerca de 2 puntos.
- **Los datos personales casi no aportan.** Añadir sexo, edad, estado civil y educación sube el AUC de 0,782 a 0,783.

| Modelo | AUC | Brier |
|---|---:|---:|
| **Usado: promedio de logística y boosting** | 0,782 | 0,135 |
| Boosting | 0,784 | 0,134 |
| Regresión logística | 0,770 | 0,138 |
| Solo atraso actual | 0,696 | 0,142 |

## Datos

*Default of Credit Card Clients* [1], licencia CC BY 4.0: 30.000 clientes con cupo, atrasos, saldos y pagos de abril a septiembre de 2005, y si dejaron de pagar el mes siguiente (22,1 %).

- Se retiraron 35 registros idénticos. Quedan 29.965.
- No hay valores faltantes. Algunos códigos no están documentados por la fuente: 0 y -2 en atraso, 0, 5 y 6 en educación, y 0 en estado civil. En atraso se tratan como "sin atraso".
- El impago observado respalda esa lectura: 12,8 % con código 0 y 13,2 % con -2, frente a 33,9 % con un mes de atraso.

## Método

- **Probabilidad de impago:** promedio simple de una regresión logística y un boosting de árboles, con 12 variables de comportamiento de pago.
- **Pérdida esperada** = probabilidad de impago × saldo facturado × pérdida si no paga (*PD × EAD × LGD*). Es la descomposición usual en riesgo de crédito [2].
- **La pérdida si no paga es un supuesto** (45 % por defecto, ajustable en el tablero). No cambia el orden de contacto, solo el monto.
- **Evaluación:** validación cruzada de 5 partes. Cada cliente se predice con un modelo que no lo vio. Los parámetros se fijaron de antemano.
- **Incertidumbre:** bootstrap de clientes con 500 repeticiones.
- **Grupos:** se compara el porcentaje contactado y el error por sexo y edad en [grupos.csv](salidas/grupos.csv).

## Reproducir

Desde esta carpeta, con las dependencias de `requirements.txt` de la raíz:

```bash
python scripts/02_modelo.py
python scripts/03_datos_tablero.py
python scripts/04_figura.py
```

Los datos preparados están en `datos/`. `01_preparar.py` los reconstruye desde el Excel original [1].

## Limitaciones

- **No mide recuperación.** "Saldo cubierto" es el saldo de los contactados que no pagaron. Saber cuánto se recupera por llamar exige un experimento con grupo de control.
- El impago es de un solo mes. No equivale a una pérdida definitiva.
- Hay una sola fecha de corte. No se pudo evaluar el modelo en meses posteriores ni ante cambios económicos.
- Los datos son de otro país y de 2005. Para usarlo con una cartera real hay que ajustarlo y validarlo de nuevo.
- Excluir los datos personales no garantiza un trato igual: otras variables pueden estar relacionadas con ellos.

## Referencias

1. Yeh, I.-C. (2009). *Default of Credit Card Clients* [Conjunto de datos]. UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H
2. Basel Committee on Banking Supervision. (2005). *An Explanatory Note on the Basel II IRB Risk Weight Functions*. Bank for International Settlements. https://www.bis.org/bcbs/irbriskweight.htm
3. Yeh, I.-C., y Lien, C.-H. (2009). The comparisons of data mining techniques for the predictive accuracy of probability of default of credit card clients. *Expert Systems with Applications, 36*(2), 2473-2480. https://doi.org/10.1016/j.eswa.2007.12.020
