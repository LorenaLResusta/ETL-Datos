---
title: "Extracción, transformación y carga de datos"
weight: 1
bookToc: true
---

# Extracción, transformación y carga de datos

> [!NOTE]
> **Este módulo pertenece al curso de especialización** **Aprendizaje automático: gestión de datos y entrenamiento** ([RD 183/2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-5869)). No confundir con los otros dos cursos de IA: los tienes [más abajo](#los-cursos-de-especialización).

Apuntes y prácticas del módulo **5104 · Extracción, transformación y carga de datos desde fuentes múltiples**, del curso de especialización de grado superior **Aprendizaje automático: gestión de datos y entrenamiento** (familia profesional Inteligencia Artificial y Data), establecido por el [Real Decreto 183/2026](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2026-5869). 115 horas, 13 ECTS. Curso **2026/27**.

Un modelo de aprendizaje automático solo es tan bueno como los datos con que se entrena, y esos datos casi nunca están en un único sitio ni en el formato que hace falta. Este módulo te enseña a **extraer** datos de bases relacionales, bases NoSQL, ficheros, APIs, la web semántica y sensores industriales; a **transformarlos** filtrando, combinando y agregando lo más cerca posible del origen; y a **cargarlos** en un almacén preparado para el análisis, de forma segura, masiva, paralela y automatizada. Es lo que en la industria se llama **{{< g "etl" "ETL" >}}**.

| Característica | Valor |
|---|---|
| **Duración** | **115 horas** · 45 h de teoría y 70 h de prácticas |
| **Resultados de aprendizaje** | 8 (RA1 a RA8). Consulta la [guía](/guia/ra-ce/) |
| **Acceso al curso** | Técnico Superior en ASIR, DAM o DAW |
| **Profesorado** | Informática |
| **Lenguajes y herramientas** | Python 3.12 · SQL · pandas · Polars · DuckDB · Docker |
| **Gestores y servicios** | PostgreSQL 17 · MongoDB 8 · Redis 8 · Mosquitto (MQTT) · OPC UA · Apache Spark |
| **Proyecto común** | [BiciTuria](/guia/proyecto/): reunir en un almacén todos los datos del servicio de bicicleta compartida |

> [!NOTE]
> Este módulo da por sabido SQL básico (SELECT, WHERE, GROUP BY) y Python. Si vienes de ASIR, los apuntes de [Bases de datos](https://lorenalresusta.github.io/BBDD/) y [Gestión de bases de datos](https://lorenalresusta.github.io/GBD/) te sirven de repaso; si vienes de DAM, [Acceso a datos](https://lorenalresusta.github.io/Acceso--Datos/) trata los mismos formatos desde Java.

## El hilo del módulo

```mermaid
flowchart LR
    A[Fuentes<br/>dónde y cómo<br/>están · UD01] --> B[Extraer<br/>de SQL · UD02]
    B --> C[Cargar<br/>en un almacén<br/>SQL · UD03]
    A --> D[NoSQL<br/>MongoDB y<br/>Redis · UD04]
    A --> E[Ficheros<br/>CSV, XML,<br/>JSON · UD05]
    A --> F[Web semántica<br/>e IoT · UD06]
    D --> C
    E --> C
    F --> C
    C --> G[En paralelo<br/>y automático · UD07]
```

## Unidades didácticas

<div class="sad-cards">
  <div class="sad-card"><span class="sad-card-ra">RA1 · 14 h</span><h3>UD01 · Fuentes de datos</h3><p>Dónde están los datos y en qué formato: local o nube, estructurados o no, bases SQL y NoSQL, APIs, streaming, IoT y SCADA, ficheros planos, XML y JSON, web semántica.</p><div class="sad-card-links"><a href="ud01-fuentes-de-datos/ud01-teoria/">Teoría</a> · <a href="ud01-fuentes-de-datos/ud01-practicas/">Prácticas</a> · <a href="ud01-fuentes-de-datos/ud01-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA2 · 18 h</span><h3>UD02 · Extraer y transformar con SQL</h3><p>Conectores y controladores, consultas DQL ad hoc y embebidas en Python, filtros y agregaciones en origen, JOIN, subconsultas, uniones, funciones de ventana y transformaciones programáticas con pandas.</p><div class="sad-card-links"><a href="ud02-extraer-sql/ud02-teoria/">Teoría</a> · <a href="ud02-extraer-sql/ud02-practicas/">Prácticas</a> · <a href="ud02-extraer-sql/ud02-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA3 · 16 h</span><h3>UD03 · Cargar en bases de datos relacionales</h3><p>DDL de tablas, vistas e índices, DML de carga, actualización y borrado, modelos OLTP y OLAP, esquema en estrella, ELT dentro de la base de datos, roles y permisos y carga masiva con COPY.</p><div class="sad-card-links"><a href="ud03-cargar-sql/ud03-teoria/">Teoría</a> · <a href="ud03-cargar-sql/ud03-practicas/">Prácticas</a> · <a href="ud03-cargar-sql/ud03-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA4, RA5 · 18 h</span><h3>UD04 · Bases de datos NoSQL: extraer y cargar</h3><p>Familias NoSQL, MongoDB con pymongo: consultas, proyecciones, agregaciones, esquemas de validación, índices, inserción masiva y seguridad; Redis como almacén clave-valor.</p><div class="sad-card-links"><a href="ud04-nosql/ud04-teoria/">Teoría</a> · <a href="ud04-nosql/ud04-practicas/">Prácticas</a> · <a href="ud04-nosql/ud04-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA6, RA7 · 18 h</span><h3>UD05 · Ficheros de intercambio: CSV, XML y JSON</h3><p>Leer y escribir CSV, ancho fijo, XML (ElementTree, lxml, XPath) y JSON con Python y pandas; transformaciones, uniones y diferencias; Parquet; almacenamiento de objetos; cifrado de ficheros.</p><div class="sad-card-links"><a href="ud05-ficheros/ud05-teoria/">Teoría</a> · <a href="ud05-ficheros/ud05-practicas/">Prácticas</a> · <a href="ud05-ficheros/ud05-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA8 · 14 h</span><h3>UD06 · Web semántica e IoT</h3><p>Datos enlazados, RDF, ontologías OWL, consultas SPARQL a Wikidata y datos abiertos; sistemas SCADA, OPC UA y MQTT para leer datos de sensores y filtrarlos en origen.</p><div class="sad-card-links"><a href="ud06-semantica-iot/ud06-teoria/">Teoría</a> · <a href="ud06-semantica-iot/ud06-practicas/">Prácticas</a> · <a href="ud06-semantica-iot/ud06-juego/">Juego</a></div></div>
  <div class="sad-card"><span class="sad-card-ra">RA1, RA2, RA3, RA4, RA5, RA6, RA7, RA8 · 17 h</span><h3>UD07 · Datos masivos en paralelo y automatización</h3><p>SMP, MPP y sistemas distribuidos, procesar cerca de los datos, consultas paralelas en PostgreSQL, multiprocessing, Polars y DuckDB, Spark, particionado y orquestación de flujos ETL.</p><div class="sad-card-links"><a href="ud07-masivos-y-automatizacion/ud07-teoria/">Teoría</a> · <a href="ud07-masivos-y-automatizacion/ud07-practicas/">Prácticas</a> · <a href="ud07-masivos-y-automatizacion/ud07-juego/">Juego</a></div></div>
</div>

## Tu progreso

Cada unidad tiene un **juego** con tres retos: quiz, parejas y caza de errores. Complétalos para ganar su medalla y subir de nivel. Las marcas se guardan solo en este navegador.

{{< progreso >}}

## Relación entre unidades y resultados de aprendizaje

| Unidad | RA1 | RA2 | RA3 | RA4 | RA5 | RA6 | RA7 | RA8 | Horas |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|--:|
| UD01 · Fuentes de datos | ● |  |  |  |  |  |  |  | 14 |
| UD02 · Extraer y transformar con SQL |  | ● |  |  |  |  |  |  | 18 |
| UD03 · Cargar en bases de datos relacionales |  |  | ● |  |  |  |  |  | 16 |
| UD04 · Bases de datos NoSQL: extraer y cargar |  |  |  | ● | ● |  |  |  | 18 |
| UD05 · Ficheros de intercambio: CSV, XML y JSON |  |  |  |  |  | ● | ● |  | 18 |
| UD06 · Web semántica e IoT |  |  |  |  |  |  |  | ● | 14 |
| UD07 · Datos masivos en paralelo y automatización | ● | ● | ● | ● | ● | ● | ● | ● | 17 |

## Los cursos de especialización

Este módulo es el segundo paso del curso: después de entender qué es la IA en [Inteligencia artificial y aprendizaje automático](https://lorenalresusta.github.io/IA-Aprendizaje-Automatico/), aquí reúnes los datos de BiciTuria de todas sus fuentes en un almacén. En [Depuración, limpieza y clasificación](https://lorenalresusta.github.io/Depuracion-Datos/) los limpiarás.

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

