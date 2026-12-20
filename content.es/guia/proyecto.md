---
title: "Proyecto BiciTuria"
weight: 5
bookToc: true
---

# Proyecto transversal: BiciTuria

## Qué es BiciTuria

**BiciTuria** es un servicio **ficticio** de bicicleta compartida de una ciudad mediterránea: 60 estaciones repartidas por 12 barrios, unas 700 bicis, 6 000 personas abonadas y unos 90 000 viajes al año. Todo lo que verás de BiciTuria es inventado, pero se comporta como un servicio real: hay más viajes en hora punta que de madrugada, menos cuando llueve y casi ninguno a mediodía en agosto; las estaciones del centro se vacían por la mañana y se llenan por la tarde; y la gente escribe las quejas como escribe la gente, con mayúsculas, faltas y emojis.

Las cinco preguntas que BiciTuria quiere responder con aprendizaje automático, y que recorren todos los módulos del curso:

| Pregunta | Tipo de problema | Dónde se trabaja |
|---|---|---|
| ¿Cuántas bicis se van a pedir mañana en cada estación? | regresión, serie temporal | Modelos (5134) y Analítica (5172) |
| ¿Se quedará vacía esta estación en la próxima hora? | clasificación | Modelos (5134) y Componentes (5149) |
| ¿De qué tipo es esta avería, a partir del texto del aviso? | clasificación de texto | Componentes (5149) y Analítica (5172) |
| ¿Qué grupos de personas usan el servicio de forma parecida? | agrupamiento (*clustering*) | Depuración (5109) y Componentes (5149) |
| ¿Puede un asistente resolver las dudas más frecuentes? | asistente conversacional | Analítica (5172) |

Antes de responder a nada hay que **reunir** los datos (están en sitios distintos y en formatos distintos), **limpiarlos** (vienen con errores) y **comprobar que no discriminan** a nadie. Por eso el curso empieza por los datos y termina por los modelos y los servicios.

## Los datos

Los datos se generan con un programa en Python que solo usa la biblioteca estándar, así que no tienes que descargar nada pesado: lo ejecutas y en dos segundos tienes un año entero.

{{< descarga "recursos/bicituria/bicituria.py" >}}

```bash
python3 bicituria.py                    # carpeta datos/ con un año de datos
python3 bicituria.py --limpio           # los mismos datos sin errores introducidos
python3 bicituria.py --viajes 2000000 --salida grande/   # para las prácticas de datos masivos
```

| Fichero | Formato | Contenido |
|---|---|---|
| `estaciones.csv` | CSV | estación, nombre, barrio, coordenadas, capacidad y fecha de alta |
| `catalogo.xml` | XML | las mismas estaciones, como las publica el ayuntamiento (ficticio) |
| `usuarios.csv` | CSV | persona abonada: alta, año de nacimiento, género, tipo de abono y código postal |
| `viajes.csv` | CSV | cada viaje: persona, bici, estación de origen y destino, inicio, fin, minutos y kilómetros |
| `tiempo.json` | JSON | temperatura, lluvia y viento hora a hora durante el año |
| `ocupacion.jsonl` | JSON Lines | lectura horaria de los sensores de 10 estaciones: bicis y anclajes libres |
| `incidencias.csv` | CSV | avisos de avería con el texto que escribió quien la vio y, a veces, su categoría |

> [!WARNING]
> Los datos **traen errores a propósito**: viajes duplicados, duraciones negativas, fechas en dos formatos, estaciones que no existen, años de nacimiento imposibles, géneros escritos de muchas maneras, códigos postales mal escritos (`46010.0`, con espacios o con un dígito menos), lecturas de sensores repetidas o vacías y textos en mayúsculas o con la codificación rota. Encontrarlos y decidir qué hacer con ellos es parte del trabajo. Si quieres concentrarte en otra cosa, genera los datos con `--limpio`.

Con la misma semilla (`--semilla 2026`, la de por defecto) todo el grupo tiene exactamente los mismos datos, así que los resultados se pueden comparar. Cambia la semilla para comprobar que tu solución no depende de la suerte.

## Cómo está organizado el trabajo

Cada unidad termina con una **tarea del proyecto** que añade una pieza a BiciTuria. Guarda todo en un único repositorio Git propio con esta estructura, que se mantiene en todos los módulos del curso:

```text
bicituria/
├── datos/            ← lo que genera bicituria.py (no se sube: está en .gitignore)
├── cuadernos/        ← Jupyter: exploración y experimentos (ud01-..., ud02-...)
├── src/bicituria/    ← código reutilizable (paquete de Python)
├── tests/            ← pruebas con pytest
├── informes/         ← informes en Markdown o PDF con sus gráficas
├── pyproject.toml    ← dependencias (uv)
└── README.md         ← cómo se instala y se ejecuta, y uso declarado de asistentes de IA
```

## El almacén de datos de BiciTuria

En este módulo los datos de BiciTuria dejan de estar en ficheros sueltos. Cada fuente se carga en el sistema que le corresponde, como en una empresa real, y desde ahí se extrae y se transforma hacia un **almacén de datos** común:

```mermaid
flowchart LR
    subgraph Fuentes
      O[(PostgreSQL<br/>operacional:<br/>usuarios, viajes)]
      M[(MongoDB:<br/>avisos)]
      F[Ficheros:<br/>catálogo XML,<br/>tiempo JSON]
      S[Sensores:<br/>OPC UA y MQTT]
      W[Wikidata:<br/>barrios]
    end
    O --> E((ETL<br/>Python))
    M --> E
    F --> E
    S --> E
    W --> E
    E --> A[(Almacén PostgreSQL<br/>esquema en estrella)]
    E --> P[Parquet<br/>particionado]
    A --> R[Modelos y<br/>cuadros de mando]
```

## Las tareas de este módulo

| Unidad | Tarea | Qué queda en el repositorio |
|---|---|---|
| UD01 | [Catálogo de fuentes](/ud01-fuentes-de-datos/ud01-practicas/#tarea-del-proyecto--catálogo-de-fuentes) | `docs/fuentes.md` y los servicios en marcha con `compose.yaml` |
| UD02 | [Extractor de la base operacional](/ud02-extraer-sql/ud02-practicas/#tarea-del-proyecto--extractor-de-la-base-operacional) | `src/bicituria/etl/extraer_sql.py` |
| UD03 | [El almacén en estrella](/ud03-cargar-sql/ud03-practicas/#tarea-del-proyecto--el-almacén-en-estrella) | `sql/almacen.sql` y `src/bicituria/etl/cargar.py` |
| UD04 | [Los avisos en MongoDB](/ud04-nosql/ud04-practicas/#tarea-del-proyecto--los-avisos-en-mongodb) | `src/bicituria/etl/avisos.py` |
| UD05 | [Ficheros de entrada y salida](/ud05-ficheros/ud05-practicas/#tarea-del-proyecto--ficheros-de-entrada-y-salida) | `src/bicituria/etl/ficheros.py` y los Parquet de salida |
| UD06 | [Barrios y sensores](/ud06-semantica-iot/ud06-practicas/#tarea-del-proyecto--barrios-y-sensores) | `src/bicituria/etl/barrios.py` y `sensores.py` |
| UD07 | [El flujo nocturno](/ud07-masivos-y-automatizacion/ud07-practicas/#tarea-del-proyecto--el-flujo-nocturno) | `src/bicituria/etl/flujo.py` programado y documentado |

## Los cursos de especialización

Hay **tres cursos de especialización** relacionados con la inteligencia artificial. Son títulos distintos, cada uno con su real decreto, y se pueden cursar por separado. Este sitio forma parte de una serie de apuntes que cubre **solo los módulos que imparte el profesorado de Informática**.

| Curso de especialización | Real decreto | Familia profesional | Horas | ¿Incluye este módulo? |
|---|---|---|--:|:-:|
| Aprendizaje automático: gestión de datos y entrenamiento | [RD 183/2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-5869) | Inteligencia Artificial y Data | 800 | **Sí** |
| Aprendizaje automático: instalación, despliegue y explotación de sistemas | [RD 184/2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-5870) | Inteligencia Artificial y Data | 540 | No |
| Inteligencia artificial y big data | [RD 279/2021](https://www.boe.es/buscar/act.php?id=BOE-A-2021-7686) | Informática y Comunicaciones | 600 | No |

Las horas son las del real decreto, con la formación en empresa incluida.

### Aprendizaje automático: gestión de datos y entrenamiento

[RD 183/2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-5869), 800 h en total.

| Código | Módulo | Horas | Apuntes |
|---|---|--:|---|
| 5144 | Inteligencia artificial y aprendizaje automático | 45 | [abrir](https://lorenalresusta.github.io/IA-Aprendizaje-Automatico/) |
| 5104 | Extracción, transformación y carga de datos desde fuentes múltiples | 115 | **estás aquí** |
| 5109 | Depuración, limpieza y clasificación de datos | 75 | [abrir](https://lorenalresusta.github.io/Depuracion-Datos/) |
| 5134 | Diseño y evaluación de modelos basados en aprendizaje automático | 75 | [abrir](https://lorenalresusta.github.io/Modelos-AA/) |
| 5149 | Desarrollo de componentes software para sistemas de aprendizaje automático | 90 | [abrir](https://lorenalresusta.github.io/Componentes-AA/) |

### Aprendizaje automático: instalación, despliegue y explotación de sistemas

[RD 184/2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-5870), 540 h en total.

| Código | Módulo | Horas | Apuntes |
|---|---|--:|---|
| 5144 | Inteligencia artificial y aprendizaje automático | 45 | [abrir](https://lorenalresusta.github.io/IA-Aprendizaje-Automatico/) |
| 5170 | Instalación y mantenimiento de sistemas de aprendizaje automático | 65 | sin apuntes (Sistemas y Aplicaciones Informáticas) |
| 5171 | Despliegue de sistemas de aprendizaje automático | 70 | sin apuntes (Sistemas y Aplicaciones Informáticas) |
| 5172 | Explotación de servicios de procesamiento y analítica de datos | 90 | [abrir](https://lorenalresusta.github.io/Analitica-Datos/) |

### Inteligencia artificial y big data

[RD 279/2021](https://www.boe.es/buscar/act.php?id=BOE-A-2021-7686), 600 h en total (en la Comunitat Valenciana, el Decreto 95/2026 amplía los módulos a 90, 90, 210, 90 y 120 horas).

| Código | Módulo | Horas | Apuntes |
|---|---|--:|---|
| 5071 | Modelos de inteligencia artificial | 40 | [abrir](https://lorenalresusta.github.io/Modelos-IA/) |
| 5072 | Sistemas de aprendizaje automático | 50 | [abrir](https://lorenalresusta.github.io/Sistemas-AA/) |
| 5073 | Programación de inteligencia artificial | 110 | [abrir](https://lorenalresusta.github.io/Programacion-IA/) |
| 5074 | Sistemas de big data | 55 | sin apuntes (Sistemas y Aplicaciones Informáticas) |
| 5075 | Big data aplicado | 75 | sin apuntes (Sistemas y Aplicaciones Informáticas) |

