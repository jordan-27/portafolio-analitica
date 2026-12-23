# Portafolio analítica

Análisis de datos, modelos estadísticos y visualización aplicados a problemas de seguridad, salud, finanzas y procesos electorales.

**Jordan Castiblanco** · [github.com/jordan-27](https://github.com/jordan-27)

## Ver los tableros

### [Abrir el portafolio en la web](https://jordan-27.github.io/portafolio-analitica/)

Se abre en el navegador, sin instalar nada ni crear una cuenta.

| [Seguridad: hurto de motos en Medellín](https://jordan-27.github.io/portafolio-analitica/seguridad/) | [Salud: dengue en Colombia](https://jordan-27.github.io/portafolio-analitica/salud/) | [Finanzas: cobranza de cartera](https://jordan-27.github.io/portafolio-analitica/finanzas/) |
|:---:|:---:|:---:|
| [<img src="seguridad/hurto-motos-medellin/figura/13_fig_lisa_periodos.jpg" alt="Abrir el tablero de hurto de motos" width="300">](https://jordan-27.github.io/portafolio-analitica/seguridad/) | [<img src="salud/dengue-colombia/figura/mapa_2024.png" alt="Abrir el tablero de dengue" width="180">](https://jordan-27.github.io/portafolio-analitica/salud/) | [<img src="finanzas/cobranza-cartera/figura/estrategias.png" alt="Abrir el tablero de cobranza de cartera" width="300">](https://jordan-27.github.io/portafolio-analitica/finanzas/) |
| **[Abrir tablero](https://jordan-27.github.io/portafolio-analitica/seguridad/)** | **[Abrir tablero](https://jordan-27.github.io/portafolio-analitica/salud/)** | **[Abrir tablero](https://jordan-27.github.io/portafolio-analitica/finanzas/)** |

## Áreas

| Área | Contenido | Tipo | Estado |
|---|---|---|---|
| [Seguridad](seguridad/) | Hurto de motocicletas en Medellín, 2014-2022 | Proyecto propio | [Tablero](https://jordan-27.github.io/portafolio-analitica/seguridad/) y análisis publicados |
| [Salud](salud/) | Dengue en Colombia, 2007-2024 | Proyecto propio | [Tablero](https://jordan-27.github.io/portafolio-analitica/salud/) y análisis publicados |
| [Finanzas](finanzas/) | Cobranza de cartera y riesgo de impago | Proyecto propio | [Tablero](https://jordan-27.github.io/portafolio-analitica/finanzas/) y análisis publicados |
| [Procesos electorales](procesos-electorales/) | Análisis de datos electorales | Experiencia laboral | En preparación |

## Proyecto destacado: ¿dónde se roban las motos en Medellín?

[![Barrios foco del hurto de motocicletas en tres periodos](seguridad/hurto-motos-medellin/figura/13_fig_lisa_periodos.jpg)](seguridad/hurto-motos-medellin/)

*En rojo, barrios con tasa alta rodeados de barrios con tasa alta; en azul, lo contrario.*

- **Concentración:** 39 de los 269 barrios reúnen el 31 % de los 40.511 hurtos analizados.
- **Escala:** el patrón es claro por barrio y desaparece al agregar por comuna.
- **Cambio:** el foco se desplaza del centro hacia la ladera nororiental.

[Explorar el tablero](https://jordan-27.github.io/portafolio-analitica/seguridad/) · [Ver el proyecto completo](seguridad/hurto-motos-medellin/)

## Cómo se presenta cada proyecto

Cada proyecto incluye la pregunta, los datos y su fuente, el método, los resultados, las limitaciones y las referencias. Cuando se usen datos simulados, se indicará de forma expresa.

## Ejecutar los análisis

Los análisis se probaron con Python 3.11.

```bash
git clone https://github.com/jordan-27/portafolio-analitica.git
cd portafolio-analitica
python -m venv .venv
.venv\Scripts\activate        # En macOS o Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Después, sigue las instrucciones del README de cada proyecto.
