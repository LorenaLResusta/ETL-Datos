---
title: "UD01 · Teoría"
weight: 1
bookToc: true
---

# UD01 · Fuentes de datos

## Resumen del tema

Antes de extraer un solo dato hay que hacer inventario: **dónde** está cada fuente (en local o en la nube, en un servidor o repartida entre muchos), **en qué formato** se guarda y **qué naturaleza** tiene (estructurada, semiestructurada o no estructurada). En esta unidad conoces el proceso **{{< g "etl" "ETL" >}}** que da nombre al módulo, aprendes a clasificar las fuentes de datos, comparas las bases de datos SQL y NoSQL y los formatos de intercambio, y te asomas a dos fuentes especiales: la web semántica y los sistemas industriales SCADA.

{{< ra "RA1:a,b,c,d,e,f" >}}

> [!TIP]
> **Desde cero.** Piensa en preparar una paella para cuarenta personas. El arroz está en la despensa, el pollo en el congelador, las verduras en el mercado y el azafrán en casa de tu abuela. Antes de cocinar tienes que saber qué hay en cada sitio, cómo viene (congelado, a granel, en sobres) y cuánto tardas en traerlo. Eso es el inventario de fuentes. **Extraer** es ir a por los ingredientes, **transformar** es limpiarlos y cortarlos, y **cargar** es ponerlos en la paella.

### Objetivos de aprendizaje

- Explicar el proceso ETL y su variante ELT.
- Determinar la ubicación, el formato y la distribución física de una fuente de datos.
- Clasificar las fuentes por su origen, su naturaleza y su formalidad.
- Diferenciar las bases de datos SQL y NoSQL y sus aplicaciones actuales.
- Analizar los formatos de texto para el intercambio: planos, CSV, XML y JSON.
- Reconocer la web semántica y los datos enlazados como fuente de información.
- Describir el formato y la utilidad de los datos de sistemas SCADA en IoT.

---

## 1. Extraer, transformar y cargar

**{{< g "etl" "ETL" >}}** (*Extract, Transform, Load*) es el proceso que lleva los datos desde donde se generan hasta donde se analizan:

{{< animacion titulo="El viaje de un dato de BiciTuria por un proceso ETL" alto="280" >}}
nodos:
  - {id: s1, x: 80, y: 60, t: "PostgreSQL", sub: "viajes", forma: cilindro, w: 110, h: 60, c: 1}
  - {id: s2, x: 80, y: 140, t: "MongoDB", sub: "avisos", forma: cilindro, w: 110, h: 60, c: 1}
  - {id: s3, x: 80, y: 220, t: "tiempo.json", sub: "fichero", forma: caja, w: 110, h: 44, c: 1}
  - {id: ex, x: 250, y: 140, t: "Extraer", sub: "solo lo necesario", forma: caja, w: 120, h: 54, c: 3}
  - {id: tr, x: 400, y: 140, t: "Transformar", sub: "limpiar, unir, agregar", forma: caja, w: 130, h: 54, c: 3}
  - {id: ca, x: 560, y: 140, t: "Almacén", sub: "listo para analizar", forma: cilindro, w: 120, h: 70, c: 2}
  - {id: m, x: 320, y: 265, t: "", forma: texto, w: 600, h: 20}
flechas:
  - {id: f1, de: s1, a: ex}
  - {id: f2, de: s2, a: ex}
  - {id: f3, de: s3, a: ex}
  - {id: f4, de: ex, a: tr}
  - {id: f5, de: tr, a: ca}
pasos:
  - texto: "Los datos de BiciTuria están **repartidos**: los viajes en una base relacional, los avisos en una documental y el tiempo en un fichero JSON que llega cada hora."
    mostrar: [s1, s2, s3, m]
    cambiar: {m: "Tres fuentes, tres formatos"}
  - texto: "**Extraer**: leer de cada fuente solo lo que hace falta (los viajes de ayer, no los de cinco años), con el conector adecuado a cada sistema."
    mostrar: [ex, f1, f2, f3]
    cambiar: {m: "1 · Extraer"}
    viaje: [{de: s1, a: ex, t: "viajes de ayer", c: 1}]
  - texto: "**Transformar**: convertir formatos y fechas, quitar duplicados, unir los viajes con el tiempo que hacía, agregar por estación y hora."
    mostrar: [tr, f4]
    cambiar: {m: "2 · Transformar"}
    viaje: [{de: ex, a: tr, t: "filas en bruto", c: 3}]
  - texto: "**Cargar**: guardar el resultado en el almacén de datos, con una estructura pensada para analizar, de forma que repetir la carga no duplique nada."
    mostrar: [ca, f5]
    cambiar: {m: "3 · Cargar"}
    viaje: [{de: tr, a: ca, t: "datos limpios", c: 2}]
  - texto: "En la variante **ELT** se cargan los datos en bruto en el almacén y se transforman dentro de él con SQL. Es lo habitual con almacenes en la nube muy potentes."
    cambiar: {m: "ETL o ELT: dónde se transforma"}
    resaltar: [ca]
{{< /animacion >}}

| | ETL | {{< g "elt" "ELT" >}} |
|---|---|---|
| Dónde se transforma | en un servidor o programa intermedio | dentro del destino (almacén) |
| Qué se guarda | solo los datos ya transformados | también los datos en bruto |
| Ventajas | el destino recibe datos limpios; se pueden quitar datos sensibles antes de cargar | flexible: se puede volver a transformar sin volver a extraer |
| Herramientas típicas | Python, Apache NiFi, Talend, Pentaho | SQL en el almacén, dbt |

En este módulo harás las dos cosas: transformar en Python (ETL) y transformar dentro de PostgreSQL con SQL (ELT).

## 2. Dónde están los datos

De cada fuente hay que **determinar** tres cosas:

| Pregunta | Posibles respuestas | Por qué importa |
|---|---|---|
| **Ubicación** | en local (un servidor de la empresa, un portátil), en la nube (un servicio gestionado, un almacenamiento de objetos), en un tercero (una API) | red, latencia, permisos, coste de transferencia, normativa (¿salen los datos de la UE?) |
| **Formato de almacenamiento** | tablas de un SGBD, documentos, ficheros CSV/XML/JSON/Parquet, binarios propietarios, mensajes de un flujo | qué conector y qué biblioteca hacen falta |
| **Distribución física** | centralizada (un solo servidor), replicada (copias idénticas en varios), particionada o fragmentada (cada nodo tiene una parte) | de dónde leer para no cargar el sistema de producción y cómo paralelizar |

Un truco que usan todos los equipos de datos: **no extraer de la base de datos de producción** en horas de trabajo. Si hay una **réplica de lectura**, se extrae de ella; si no, se extrae de noche o de forma incremental.

{{< practicas "1.2" >}}

## 3. Clasificar las fuentes de datos

El currículo pide clasificarlas de tres maneras.

**Según su origen:**

| Origen | Ejemplos | Cómo se accede |
|---|---|---|
| Sistemas gestores de datos | PostgreSQL, Oracle, MongoDB | {{< g "conector" "conector" >}} del gestor y lenguaje de consulta |
| Sistemas IoT | sensores de anclajes, contadores, estaciones meteorológicas | protocolos como MQTT u OPC UA, pasarelas |
| Plataformas de {{< g "streaming" "streaming" >}} | Apache Kafka, colas de mensajes | suscripción a un tema y lectura continua |
| Integración con {{< g "api" "API" >}} | API del tiempo, de un banco, de redes sociales | peticiones HTTP, normalmente REST con JSON |
| Ficheros | exportaciones, datos abiertos, hojas de cálculo | lectura con bibliotecas de cada formato |
| Otros | web (páginas, datos enlazados), correo, documentos | rastreo, SPARQL, procesado de texto |

**Según su naturaleza:**

| Naturaleza | Qué es | Ejemplos en BiciTuria |
|---|---|---|
| **{{< g "estructurado" "Estructurados" >}}** | esquema fijo de filas y columnas | tablas de viajes y estaciones |
| **{{< g "semiestructurado" "Semiestructurados" >}}** | etiquetas o claves, sin esquema rígido | `tiempo.json`, `catalogo.xml`, avisos en MongoDB |
| **{{< g "no_estructurado" "No estructurados" >}}** | sin organización interna | texto libre de los avisos, fotos de bicis dañadas, grabaciones de llamadas |

**Según su formalidad:** las fuentes **formales** son las que la organización genera con un proceso controlado (sus bases de datos, sus sensores); las **no formales** son las que produce la gente sin un formato pensado para procesarse: audios, imágenes o textos de redes sociales. Las no formales son las más ricas y las más difíciles: hay que transcribir, reconocer y limpiar antes de poder usarlas.

{{< ilustra id="ud01-tipos-datos" alt="Tres tipos de datos. Estructurados: una tabla con columnas fijas. Semiestructurados: JSON o XML, con etiquetas y campos que pueden faltar. No estructurados: fotos, audio y texto libre." pie="De la tabla fija al texto libre: cada vez cuesta más extraer." >}}

> [!NOTE]
> Se calcula que la mayor parte de los datos que generan las organizaciones (las estimaciones habituales hablan del 80 % o más) son no estructurados. Por eso el procesamiento de texto, imagen y audio es tan importante en IA.

{{< practicas "1.3" >}}

## 4. Bases de datos SQL y NoSQL

| | SQL (relacionales) | {{< g "nosql" "NoSQL" >}} |
|---|---|---|
| Modelo | tablas con filas y columnas, relaciones por claves | documentos, clave-valor, columnas anchas, grafos |
| Esquema | fijo, definido antes de insertar | flexible: cada registro puede tener campos distintos |
| Lenguaje | SQL estándar | API o lenguaje propio de cada sistema |
| Consistencia | transacciones ACID fuertes | a menudo consistencia eventual a cambio de disponibilidad |
| Escalado | sobre todo vertical (un servidor más potente) | sobre todo horizontal (más servidores) |
| Ejemplos | PostgreSQL, MySQL, MariaDB, Oracle, SQL Server | MongoDB, Redis, Cassandra, Neo4j |

Las cuatro familias NoSQL y sus aplicaciones actuales:

| Familia | Estructura | Aplicaciones | Ejemplos |
|---|---|---|---|
| **Documentos** | documentos JSON/BSON anidados | catálogos de productos, perfiles, contenidos, avisos | MongoDB, Couchbase |
| **Clave-valor** | diccionario clave → valor | cachés, sesiones, estado en tiempo real, colas | Redis, Valkey, DynamoDB |
| **Columnas anchas** | filas con columnas variables agrupadas en familias | series temporales enormes, registros de IoT | Cassandra, HBase, ScyllaDB |
| **Grafos** | nodos y relaciones con propiedades | redes sociales, rutas, recomendaciones, fraude | Neo4j, ArangoDB |

Hoy la frontera es borrosa: PostgreSQL guarda documentos JSON con índices (tipo `jsonb`), y muchas bases NoSQL ofrecen lenguajes parecidos a SQL. La pregunta útil no es «¿SQL o NoSQL?», sino **qué forma tienen los datos y qué consultas se van a hacer**.

{{< practicas "1.4" >}}

## 5. Formatos de texto para el intercambio

Un mismo registro de estación en los cuatro formatos de texto más habituales:

**Fichero plano de ancho fijo** (cada campo ocupa siempre las mismas columnas; típico de sistemas antiguos y de la banca):

```text
0001Plaza Mayor          Ruzafa        20
0002Calle del Río        Cabanyal      15
```

**CSV** (valores separados por comas; la primera línea suele ser la cabecera):

```text
id,nombre,barrio,capacidad
1,Plaza Mayor,Ruzafa,20
2,"Calle del Río, 4",Cabanyal,15
```

**XML** (etiquetas anidadas, con atributos, espacios de nombres y posibilidad de validar con un esquema XSD):

```xml
<estacion id="1" capacidad="20">
  <nombre>Plaza Mayor</nombre>
  <barrio>Ruzafa</barrio>
</estacion>
```

**JSON** (objetos con claves y valores, listas y anidamiento; el idioma de las API):

```json
{"id": 1, "nombre": "Plaza Mayor", "barrio": "Ruzafa", "capacidad": 20, "servicios": ["recarga", "taller"]}
```

| | Ancho fijo | CSV | XML | JSON |
|---|---|---|---|---|
| Legible por personas | regular | sí | sí, verboso | sí |
| Tamaño | pequeño | pequeño | grande | medio |
| Anidamiento | no | no | sí | sí |
| Tipos de datos | no (todo texto) | no (todo texto) | con esquema XSD | números, texto, booleanos, nulos |
| Validación | por posiciones | no | XSD, DTD | JSON Schema |
| Uso típico | banca, sistemas heredados | exportaciones, datos abiertos | administración, documentos, servicios SOAP | API web, configuración, NoSQL |

Los peligros clásicos de los ficheros de texto: la **{{< g "codificacion" "codificación" >}}** (UTF-8 frente a Latin-1), el separador (coma, punto y coma, tabulador), el separador decimal (punto o coma), los formatos de fecha (`03/04/2026` ¿es 3 de abril o 4 de marzo?) y los campos que contienen el separador o saltos de línea.

{{< practicas "1.5" >}}

## 6. Datos no estructurados y la web semántica

Internet es la mayor fuente de información que existe, pero la mayoría está pensada para personas: páginas HTML, vídeos, textos. Hay dos formas de aprovecharla:

- **Extraer de páginas pensadas para personas** (*web scraping*): descargar el HTML y sacar los datos con selectores. Es frágil (cualquier cambio de diseño lo rompe) y tiene límites legales y éticos: condiciones de uso, `robots.txt`, propiedad intelectual y datos personales.
- **Usar datos pensados para máquinas**: API, portales de datos abiertos y la **web semántica**.

La **web semántica** propone que los datos de la web tengan significado para las máquinas. Su idea central son los **{{< g "linked_data" "datos enlazados" >}}**: cada cosa (una ciudad, un barrio, una persona) tiene un identificador único en forma de URI, y los datos se publican como afirmaciones que enlazan unas cosas con otras:

```text
<wd:Q8818>   <rdfs:label>     "Valencia"@es .
<wd:Q8818>   <wdt:P1082>      "807693" .        # población
<wd:Q8818>   <wdt:P17>        <wd:Q29> .        # país: España
```

La organización interna de estos datos es muy **diversa**: cada fuente usa su propio vocabulario, aunque comparten estándares (RDF, ontologías OWL) que permiten combinarlos. Wikidata, DBpedia o los portales de datos abiertos de las administraciones son ejemplos que consultarás en la [UD06](/ud06-semantica-iot/) con el lenguaje SPARQL.

{{< practicas "1.6" >}}

## 7. Datos de sistemas SCADA e IoT

Un sistema **{{< g "scada" "SCADA" >}}** (*Supervisory Control and Data Acquisition*) supervisa una instalación industrial: una depuradora, una red eléctrica, una fábrica o, en BiciTuria, la red de anclajes y sus cargadores. Recoge datos de sensores y autómatas (PLC), los muestra a las personas operadoras y permite actuar sobre la instalación.

Con el **{{< g "iot" "IoT" >}}**, los sensores se han abaratado y conectado a internet, y los SCADA se han convertido en una fuente de datos muy valiosa para el aprendizaje automático (mantenimiento predictivo, detección de anomalías, previsión de demanda).

El formato típico de un dato SCADA es una **variable** (*tag*) con cuatro elementos:

| Elemento | Ejemplo | Para qué sirve |
|---|---|---|
| Identificador de la variable | `Estacion01.Anclajes.Libres` | saber qué se mide |
| Marca de tiempo | `2026-03-14T08:15:00Z` | ordenar y alinear series |
| Valor | `7` | el dato en sí |
| Calidad | `Good`, `Bad`, `Uncertain` | saber si fiarse: un sensor desconectado da valores, pero de calidad mala |

Los valores se guardan en un **histórico** (*historian*), una base de datos de series temporales, y se leen con protocolos industriales como **OPC UA** o **Modbus**, o se publican en un intermediario **MQTT**. Su utilidad para la IA es enorme, pero hay que tener en cuenta su volumen (una lectura por segundo de mil sensores son 86 millones de filas al día), los huecos y las lecturas de calidad mala.

> [!WARNING]
> Los sistemas SCADA controlan cosas físicas. Leer de ellos para analizar está bien; conectarles cualquier cosa sin permiso del responsable de la instalación, no. La extracción se hace siempre desde una copia o un histórico, nunca pidiendo datos sin control al autómata que mueve una máquina.

{{< practicas "1.7" >}}

## 8. Plataformas para datos masivos

Cuando el volumen crece, una sola máquina no basta. El currículo pide conocer plataformas locales o en la nube, **monolíticas y distribuidas**, que procesan datos masivos en paralelo:

- **{{< g "smp" "SMP" >}}**: un servidor con muchos núcleos que comparten memoria. PostgreSQL con consultas paralelas en un servidor grande.
- **{{< g "mpp" "MPP" >}}**: muchos nodos independientes, cada uno con su parte de los datos, que trabajan a la vez. Almacenes como Greenplum, Amazon Redshift, Azure Synapse o Citus sobre PostgreSQL.
- **Sistemas distribuidos de propósito general**: Apache Spark, Dask o Hadoop, que reparten cualquier cálculo entre un clúster.

Y una idea clave para mejorar los tiempos: **procesar cerca de las fuentes**. En vez de traer todos los datos y filtrarlos después, se envía el filtro o la agregación al sitio donde están los datos y solo viaja el resultado. Lo estudiarás a fondo, junto con la paralelización de cada tipo de fuente, en la [UD07](/ud07-masivos-y-automatizacion/).

## Autoevaluación

{{< quiz >}}
- q: "En un proceso ELT, ¿dónde se transforman los datos?"
  options: ["En el origen, antes de extraerlos", "En un servidor intermedio", "Dentro del destino, después de cargarlos en bruto", "No se transforman"]
  answer: 2
  explain: "ELT carga primero los datos en bruto en el almacén y los transforma dentro de él, normalmente con SQL."
- q: "¿Cómo clasificarías `tiempo.json` según su naturaleza?"
  options: ["Estructurado", "Semiestructurado", "No estructurado", "Binario"]
  answer: 1
  explain: "Tiene claves que lo organizan, pero sin un esquema rígido como el de una tabla."
- q: "Para guardar el estado en tiempo real de cada estación (bicis libres) y leerlo miles de veces por segundo, ¿qué familia NoSQL encaja mejor?"
  options: ["Grafos", "Clave-valor", "Columnas anchas", "Ninguna, solo SQL"]
  answer: 1
  explain: "Una base clave-valor en memoria como Redis lee y escribe valores por clave en microsegundos."
- q: "¿Qué formato de los vistos permite anidamiento y tiene un sistema de tipos para números, booleanos y nulos?"
  options: ["CSV", "Ancho fijo", "JSON", "Texto plano"]
  answer: 2
  explain: "CSV y ancho fijo tratan todo como texto y no anidan; XML anida pero sus tipos dependen de un esquema."
- q: "Una lectura SCADA llega con calidad «Bad». ¿Qué significa?"
  options: ["Que el valor es negativo", "Que no hay que fiarse del valor, por ejemplo porque el sensor está desconectado", "Que la variable no existe", "Que el dato está cifrado"]
  answer: 1
  explain: "La calidad indica si el valor es fiable; hay que tenerla en cuenta al limpiar los datos."
- q: "¿Qué significa «procesar cerca de las fuentes»?"
  options: ["Instalar el servidor en el mismo edificio", "Enviar el filtro o la agregación a donde están los datos para que solo viaje el resultado", "Copiar todos los datos antes de procesarlos", "Usar solo ficheros locales"]
  answer: 1
  explain: "Mover el cálculo a los datos reduce la transferencia y aprovecha la potencia de cada nodo."
{{< /quiz >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud01-fuentes-de-datos/ud01-juego/): quiz, parejas y caza de errores.
