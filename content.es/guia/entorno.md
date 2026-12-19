---
title: "Entorno de trabajo"
weight: 4
bookToc: true
---

# Entorno de trabajo

## Lo que necesitas

Todo el curso funciona **en tu ordenador, sin cuentas en la nube ni tarjeta de crédito**. Basta un portátil normal: 8 GB de RAM (16 GB mejor), 20 GB libres y cualquier sistema operativo. No hace falta tarjeta gráfica: los modelos del curso están pensados para entrenar en CPU en minutos.

| Herramienta | Para qué | Versión de referencia |
|---|---|---|
| **Python** | el lenguaje del curso | 3.12 o 3.13 |
| **uv** | instala Python, crea el entorno virtual y gestiona dependencias | 0.9 o posterior |
| **JupyterLab** | cuadernos para explorar y experimentar | 4.x |
| **VS Code** (opcional) | editor con extensiones de Python y Jupyter | la última |
| **Git** | control de versiones del proyecto | 2.40 o posterior |
| **Docker** (algunos módulos) | bases de datos y servicios sin instalarlos | Docker Engine o Desktop 28 |

## Instalar uv y crear el proyecto

[uv](https://docs.astral.sh/uv/) sustituye a `pip`, `venv` y `pyenv` con una sola herramienta muy rápida. Se instala con una línea:

```bash
# Linux y macOS
curl -LsSf https://astral.sh/uv/install.sh | sh
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Crea el repositorio de BiciTuria y su entorno (solo la primera vez):

```bash
uv init bicituria --python 3.12     # crea la carpeta con pyproject.toml
cd bicituria
uv add jupyterlab pandas matplotlib seaborn scikit-learn
git init && echo -e "datos/\n.venv/\n.ipynb_checkpoints/\n.env" > .gitignore
```

Cada día, para trabajar:

```bash
cd bicituria
uv run jupyter lab                  # abre JupyterLab en el navegador con el entorno del proyecto
```

`uv run` activa el entorno virtual `.venv` por ti. Si un compañero clona tu repositorio, le basta `uv sync` para tener exactamente las mismas versiones, porque quedan apuntadas en `uv.lock`.

> [!TIP]
> **Desde cero.** Un **entorno virtual** es una carpeta con su propio Python y sus propias bibliotecas, separada del resto del sistema. Así un proyecto puede usar pandas 2 y otro pandas 3 sin pelearse. `uv` crea uno por proyecto en `.venv/`.

## Repaso exprés de Python

Si vienes de Java o JavaScript, esto es lo que más vas a usar:

```python
# listas, diccionarios y comprensiones
estaciones = [{"id": 1, "barrio": "Ruzafa", "capacidad": 20}, {"id": 2, "barrio": "Cabanyal", "capacidad": 15}]
grandes = [e["id"] for e in estaciones if e["capacidad"] >= 20]      # [1]
por_barrio = {e["barrio"]: e["capacidad"] for e in estaciones}      # {'Ruzafa': 20, 'Cabanyal': 15}

# funciones con valores por defecto y anotaciones de tipo
def ocupacion(bicis: int, capacidad: int = 20) -> float:
    return bicis / capacidad

# leer un CSV con pandas
import pandas as pd
viajes = pd.read_csv("datos/viajes.csv", parse_dates=["inicio", "fin"])
viajes.groupby(viajes["inicio"].dt.hour)["id"].count().plot(kind="bar")
```

Para un repaso más largo, el [tutorial oficial de Python en español](https://docs.python.org/es/3/tutorial/) es muy bueno.

## Asistentes de IA

En este curso estudias cómo funcionan los asistentes de IA, así que puedes usarlos, con dos condiciones: **declarar** en el `README.md` qué les has pedido y **entender** cada línea que entregas. Nunca pegues en un asistente externo datos personales reales: los de BiciTuria son sintéticos, los de una empresa no.

## Servicios del módulo con Docker

En este módulo trabajas con varias bases de datos y servicios. En vez de instalarlos, los arrancas con **Docker Compose** con un solo fichero. Descarga estos tres ficheros en la raíz del repositorio `bicituria`:

{{< descarga "recursos/compose.yaml" >}}

{{< descarga "recursos/env.ejemplo" "bash" >}}

{{< descarga "recursos/mosquitto.conf" "text" >}}

```bash
cp env.ejemplo .env            # y edita las contraseñas
docker compose up -d           # arranca PostgreSQL, MongoDB, Redis, Mosquitto y Adminer
docker compose ps              # comprueba que están en marcha
docker compose exec postgres psql -U bicituria    # consola de PostgreSQL
docker compose exec mongo mongosh -u admin -p     # consola de MongoDB
```

> [!WARNING]
> Los puertos están publicados solo en `127.0.0.1`: nadie más de la red puede llegar a tus bases de datos. No lo cambies a `0.0.0.0` sin contraseñas fuertes y cortafuegos: es exactamente el error que causó el secuestro masivo de bases de datos MongoDB de 2017.

## Bibliotecas de este módulo

```bash
uv add jupyterlab pandas polars duckdb pyarrow sqlalchemy "psycopg[binary]" pymongo redis \
       lxml requests charset-normalizer fsspec rdflib sparqlwrapper asyncua paho-mqtt \
       python-dotenv cryptography pyspark
```

| Biblioteca | Para qué la usas |
|---|---|
| **psycopg**, **SQLAlchemy** | conectar con PostgreSQL desde Python (UD02 y UD03) |
| **pandas**, **Polars**, **DuckDB**, **pyarrow** | transformar datos en memoria y leer o escribir Parquet (todas) |
| **pymongo**, **redis** | MongoDB y Redis (UD04) |
| **lxml**, **requests**, **charset-normalizer**, **fsspec** | XML con XPath, llamadas a APIs, detectar codificaciones y leer ficheros de carpetas, SFTP o la nube (UD01 y UD05) |
| **rdflib**, **SPARQLWrapper** | RDF y consultas SPARQL (UD06) |
| **asyncua**, **paho-mqtt** | OPC UA y MQTT para los sensores (UD06) |
| **cryptography**, **python-dotenv** | cifrar ficheros y leer credenciales del `.env` (UD05) |
| **pyspark** | procesamiento distribuido (UD07); necesita Java 17 o 21 instalado |

> [!TIP]
> Si Spark te da problemas con Java en tu ordenador, usa la imagen oficial: `docker run -it --rm -v "$PWD":/w -w /w spark:python3 /opt/spark/bin/pyspark`.
