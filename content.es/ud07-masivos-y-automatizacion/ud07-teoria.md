---
title: "UD07 · Teoría"
weight: 1
bookToc: true
---

# UD07 · Datos masivos en paralelo y automatización

## Resumen del tema

Con un año de viajes de BiciTuria, todo lo que has hecho hasta ahora cabe en un portátil. Con cinco años, cien ciudades y lecturas por segundo, ya no. En esta unidad aprendes a **repartir el trabajo**: conoces las arquitecturas que permiten procesar en paralelo (SMP, MPP y sistemas distribuidos), llevas el cálculo al sitio donde están los datos, paralelizas la extracción, la transformación y la carga en cada tipo de fuente de las unidades anteriores y, al final, **automatizas** el flujo completo para que se ejecute solo cada noche y se pueda relanzar sin miedo.

{{< ra "RA1:g,h" "RA2:g" "RA3:g" "RA4:e" "RA5:f" "RA6:e" "RA7:f" "RA8:g" >}}

> [!TIP]
> **Desde cero.** Si tienes que corregir 600 exámenes, puedes pedir ayuda a tres compañeros y repartirlos (paralelizar). Funciona si cada uno tiene su montón y su bolígrafo; si los cuatro tenéis que consultar el mismo solucionario, os estorbaréis. Y si los exámenes están en otro edificio, es mejor ir allí a corregirlos que traerlos todos en brazos: eso es **llevar el cálculo a los datos**.

### Objetivos de aprendizaje

- Describir plataformas locales y en la nube, monolíticas y distribuidas, para el procesamiento masivo: SMP y MPP.
- Mejorar los tiempos procesando cerca de las fuentes.
- Paralelizar la extracción, la transformación y la carga en bases relacionales y NoSQL.
- Paralelizar el tratamiento de ficheros y de fuentes externas con Python, Polars, DuckDB y Spark.
- Automatizar un flujo ETL repetible, vigilado y programado.

---

## 1. Por qué y cuándo paralelizar

Antes de paralelizar hay que **medir** dónde se va el tiempo. Un proceso puede estar limitado por:

| Limitado por | Síntoma | Qué ayuda |
|---|---|---|
| **CPU** (cálculo) | un núcleo al 100 % y los demás parados | varios procesos o un motor que use todos los núcleos |
| **E/S de disco** | CPU baja, disco al máximo | leer menos (columnas, particiones, Parquet), discos más rápidos, repartir entre discos |
| **Red o espera** | CPU baja, esperando respuestas de un servidor | varias peticiones a la vez (hilos o `asyncio`), filtrar en el origen |
| **Memoria** | el sistema empieza a usar *swap* o el proceso muere | procesar por trozos, motores *out-of-core* o repartir entre máquinas |

La **ley de Amdahl** pone un límite: si el 20 % del proceso no se puede paralelizar (leer un único fichero comprimido, escribir el resultado final), por muchos núcleos que añadas nunca irá más de 5 veces más rápido. Además, repartir tiene costes: arrancar procesos, copiar datos entre ellos y juntar resultados. Con datos pequeños, la versión paralela suele ser **más lenta**.

```python
import time
t0 = time.perf_counter()
resultado = transformar(datos)
print(f"{time.perf_counter() - t0:.2f} s")
```

Medir con tiempos de reloj (`perf_counter`), con el mismo volumen de datos, varias veces y anotando el número de núcleos es la base de cualquier mejora.

> [!TIP]
> **Mide antes de paralelizar.** Muchas veces el problema es una consulta sin índice. Arreglarla sale mejor que repartirla entre diez máquinas.

## 2. Arquitecturas para datos masivos: SMP, MPP y distribuidas

| Arquitectura | Cómo es | Ejemplos | Límite |
|---|---|---|---|
| **{{< g "smp" "SMP" >}}** (multiprocesamiento simétrico) | un servidor con muchos núcleos que comparten memoria y discos | PostgreSQL en un servidor de 64 núcleos, DuckDB o Polars en un portátil | lo que quepa en una máquina; los núcleos compiten por la memoria |
| **{{< g "mpp" "MPP" >}}** (masivamente paralelo) | muchos nodos, cada uno con su CPU, memoria y disco (*shared nothing*); cada nodo guarda y procesa una parte de las filas | Greenplum, Citus (PostgreSQL distribuido), Teradata, Amazon Redshift | mover datos entre nodos (uniones por columnas que no son la de reparto) |
| **Distribuida de propósito general** | un clúster de máquinas baratas que se reparte tareas sobre datos en un sistema de ficheros o de objetos compartido | Apache Spark, Dask, Ray, sobre HDFS o S3 | complejidad de gestión; latencia de arranque |

Y dos ejes más para clasificar una plataforma:

- **Local o en la nube.** En local controlas el hardware y el coste es fijo; en la nube pagas por uso y escalas en minutos. Los almacenes de datos en la nube (BigQuery, Snowflake, Redshift, Synapse) son MPP gestionados en los que, además, el almacenamiento y el cálculo se separan: puedes añadir nodos solo durante la carga nocturna.
- **Monolítica o distribuida.** Una base de datos en un servidor es monolítica aunque use muchos núcleos (SMP). Un clúster de MongoDB con fragmentos o un Spark con veinte nodos es distribuido.

La tendencia actual es aprovechar mucho más una sola máquina antes de montar un clúster: un portátil moderno con DuckDB o Polars procesa cientos de millones de filas en segundos. Spark y los MPP tienen sentido cuando los datos ya no caben en el disco de una máquina, o están repartidos de origen.

{{< practicas "7.2" >}}

## 3. Llevar el cálculo a los datos

Mover datos por la red es lo más caro de un proceso masivo. Por eso los sistemas distribuidos intentan **procesar cerca de las fuentes** y mover solo resultados:

- **Empujar los filtros al origen** (*predicate pushdown*): en lugar de traer la tabla y filtrar en Python, se envía el `WHERE` a la base de datos. Spark, DuckDB y Polars lo hacen solos cuando leen Parquet o una base de datos: solo leen las filas y las columnas necesarias.
- **Agregar en origen**: en un MPP, cada nodo calcula su suma parcial y solo viajan las sumas. Es lo que hacías en la [UD02](/ud02-extraer-sql/) y la [UD04](/ud04-nosql/) con `GROUP BY` y `$group`, ahora en cada nodo.
- **{{< g "particion" "Particionar" >}}** por la columna con la que se filtra (fecha, ciudad): si los viajes están en `viajes/año=2026/mes=03/`, una consulta de marzo ni siquiera abre los demás meses (*partition pruning*).
- **Localidad**: en Hadoop y Spark sobre HDFS, el planificador intenta ejecutar cada tarea en la máquina que ya tiene ese bloque de datos.
- **Procesar en el borde**: lo que viste con los sensores en la [UD06](/ud06-semantica-iot/).

{{< ilustra id="ud07-mapreduce" alt="Contar viajes por estación en tres máquinas. Cada una cuenta su trozo. Luego se juntan los parciales de cada estación y se suman: P 6 y N 5. Solo viajan los recuentos, no los datos." pie="Cada máquina cuenta lo suyo; por la red solo van los recuentos." >}}

{{< animacion titulo="Traer los datos o llevar el cálculo" alto="280" >}}
nodos:
  - {id: n1, x: 90, y: 60, t: "Nodo 1", sub: "enero-abril", forma: cilindro, w: 110, h: 60, c: 1}
  - {id: n2, x: 90, y: 150, t: "Nodo 2", sub: "mayo-agosto", forma: cilindro, w: 110, h: 60, c: 1}
  - {id: n3, x: 90, y: 240, t: "Nodo 3", sub: "sept.-dic.", forma: cilindro, w: 110, h: 60, c: 1}
  - {id: c, x: 520, y: 150, t: "Coordinador", sub: "minutos por estación", forma: caja, w: 140, h: 60, c: 3}
  - {id: m, x: 330, y: 270, t: "", forma: texto, w: 360, h: 20}
flechas:
  - {id: f1, de: n1, a: c}
  - {id: f2, de: n2, a: c}
  - {id: f3, de: n3, a: c}
pasos:
  - texto: "Los viajes del año están repartidos entre tres nodos. Queremos los **minutos totales por estación**."
    mostrar: [n1, n2, n3, c, m]
    cambiar: {m: "90 000 viajes repartidos"}
  - texto: "**Opción 1: traer los datos.** Cada nodo envía todas sus filas al coordinador, que suma. Viajan 90 000 filas por la red."
    mostrar: [f1, f2, f3]
    cambiar: {m: "Viajan 90 000 filas"}
    viaje: [{de: n1, a: c, t: "30 000", c: 1}, {de: n2, a: c, t: "30 000", c: 1}, {de: n3, a: c, t: "30 000", c: 1}]
  - texto: "**Opción 2: llevar el cálculo.** El coordinador envía la consulta; cada nodo suma **sus** viajes por estación, a la vez que los demás."
    resaltar: [n1, n2, n3]
    cambiar: {m: "Cada nodo agrega lo suyo en paralelo"}
  - texto: "Solo viajan las sumas parciales: 60 estaciones por nodo. El coordinador las junta. Menos red y tres veces más cálculo simultáneo."
    cambiar: {m: "Viajan 180 filas"}
    viaje: [{de: n1, a: c, t: "60", c: 2}, {de: n2, a: c, t: "60", c: 2}, {de: n3, a: c, t: "60", c: 2}]
{{< /animacion >}}

{{< practicas "7.3" >}}

## 4. Paralelizar en bases de datos relacionales

**Extracción.** PostgreSQL ya paraleliza por sí solo las consultas grandes en un servidor SMP: varios procesos trabajadores leen trozos de la tabla y un nodo *Gather* junta los resultados. Se ve en el plan:

```sql
SET max_parallel_workers_per_gather = 4;
EXPLAIN ANALYZE
SELECT origen, count(*), avg(minutos) FROM viajes GROUP BY origen;
--  Finalize GroupAggregate
--    -> Gather Merge  (Workers Planned: 4)
--         -> Partial HashAggregate
--              -> Parallel Seq Scan on viajes
```

Desde fuera también se puede paralelizar la extracción de una tabla enorme **por rangos**: varios clientes, cada uno con su conexión, piden un trozo distinto (`WHERE id BETWEEN …` o por mes). Es lo que hace Spark con las opciones `partitionColumn`, `numPartitions`, `lowerBound` y `upperBound` de su lector JDBC.

```python
from concurrent.futures import ThreadPoolExecutor

def extraer_mes(mes: int) -> int:
    with psycopg.connect(DSN) as con, con.cursor() as cur, \
         open(f"datos/extraido/viajes_{mes:02d}.csv", "wb") as f:
        with cur.copy(f"COPY (SELECT * FROM viajes WHERE extract(month FROM inicio) = {mes}) "
                      "TO STDOUT WITH CSV HEADER") as copia:
            for bloque in copia:
                f.write(bloque)
    return mes

with ThreadPoolExecutor(max_workers=4) as pool:      # esperar a la red: bastan hilos
    list(pool.map(extraer_mes, range(1, 13)))
```

**Carga, actualización y borrado.** Las tablas **particionadas** (`PARTITION BY RANGE (inicio)`) permiten cargar cada mes en su partición desde un proceso distinto, crear índices por partición y **borrar** un mes entero al instante con `DETACH PARTITION` + `DROP TABLE` en lugar de un `DELETE` de millones de filas. Otras técnicas: varios `COPY` simultáneos sobre tablas sin índices (los índices se crean al final), tablas `UNLOGGED` para datos intermedios y `CREATE INDEX` en paralelo (`max_parallel_maintenance_workers`). En un MPP como Citus, la tabla se **distribuye** por una columna (`create_distributed_table('viajes', 'origen')`) y cada nodo carga y consulta su parte.

El límite está en el servidor: más conexiones de las que admite el disco o la CPU empeoran el tiempo. Hay que medir con 2, 4 y 8 procesos.

{{< practicas "7.4" >}}

## 5. Paralelizar en bases NoSQL

Las bases NoSQL nacieron para repartirse entre máquinas, así que el paralelismo está en su diseño:

- **Fragmentación** (*sharding*) en MongoDB: una colección se reparte entre varios fragmentos según una **clave de fragmentación** (por ejemplo, `{estacion: "hashed"}`). Un enrutador `mongos` envía cada consulta solo a los fragmentos que tienen datos y la canalización de agregación se ejecuta en paralelo en cada uno; solo las etapas finales se juntan.
- **Agregar sin sacar los datos**: las etapas `$out` y `$merge` escriben el resultado de una agregación en otra colección dentro del propio servidor. Así se transforma en el origen sin pasar por Python, y `$merge` permite actualizar resultados de forma incremental.
- **Carga en paralelo**: varios procesos con su propio `MongoClient`, cada uno con un trozo de los documentos, usando `insert_many(..., ordered=False)` o `bulk_write`. Con `ordered=False`, el servidor también reparte las operaciones de un mismo lote.
- **Lectura desde réplicas**: con `readPreference=secondaryPreferred`, las extracciones pesadas se reparten entre los secundarios.
- **Redis**: un único hilo por servidor, así que se paraleliza con **pipelines** (muchas órdenes en un solo viaje) y con **Redis Cluster**, que reparte las claves entre nodos.

```python
from concurrent.futures import ProcessPoolExecutor

def cargar_trozo(docs):
    cliente = MongoClient(URI)                     # cada proceso, su conexión
    r = cliente.bicituria.lecturas.insert_many(docs, ordered=False)
    return len(r.inserted_ids)

trozos = [docs[i:i + 10_000] for i in range(0, len(docs), 10_000)]
with ProcessPoolExecutor(max_workers=4) as pool:
    print(sum(pool.map(cargar_trozo, trozos)))
```

{{< practicas "7.5" >}}

## 6. Paralelizar en Python: ficheros y fuentes externas

**Procesos o hilos.** En Python, un solo proceso ejecuta código Python en un núcleo cada vez (el GIL; las versiones de Python sin GIL todavía son experimentales en muchas bibliotecas). De ahí la regla práctica:

| Tarea | Herramienta |
|---|---|
| Esperar a la red o al disco (descargas, consultas SPARQL, peticiones a una API, varias bases a la vez) | hilos (`ThreadPoolExecutor`) o `asyncio` |
| Cálculo en Python puro sobre muchos ficheros | procesos (`ProcessPoolExecutor`, `multiprocessing`) |
| Transformar tablas grandes | un motor que ya paraleliza por dentro: **Polars**, **DuckDB**, **pyarrow** |

**Polars** y **DuckDB** son motores en columnas escritos en Rust y C++ que usan todos los núcleos sin que hagas nada, leen y escriben Parquet, CSV y JSON y empujan los filtros a la lectura. Polars tiene **{{< g "lazy" "evaluación perezosa" >}}**: con `scan_csv` o `scan_parquet` se construye el plan completo y se optimiza antes de ejecutarlo; con el modo *streaming* procesa ficheros más grandes que la memoria.

```python
import polars as pl

resumen = (pl.scan_csv("datos/bruto/viajes_*.csv")          # varios ficheros a la vez
             .filter(pl.col("minutos") > 0)
             .group_by("origen")
             .agg(pl.len().alias("viajes"), pl.col("minutos").mean())
             .collect())                                       # aquí se ejecuta, en paralelo

pl.read_csv("datos/bruto/viajes.csv").with_columns(
    pl.col("inicio").str.to_datetime(strict=False).dt.month().alias("mes")
).write_parquet("datos/procesado/viajes", partition_by="mes")  # un fichero por mes
```

```python
import duckdb
duckdb.sql("""
    COPY (SELECT *, month(inicio) AS mes FROM read_csv('datos/bruto/viajes.csv'))
    TO 'datos/procesado/viajes' (FORMAT parquet, PARTITION_BY (mes))
""")
```

Escribir **particionado** (una carpeta por mes) es la forma de paralelizar también la **creación, modificación y borrado** de ficheros: cada proceso escribe su partición, y rehacer o borrar un mes es sustituir o borrar su carpeta, sin tocar las demás.

**Fuentes externas.** Para la web semántica y los sensores el cuello de botella es la espera:

- Varias consultas **SPARQL** a la vez con un límite de concurrencia (dos o tres) y reintentos con espera, para respetar los límites del servidor público.
- Leer muchos servidores **OPC UA** a la vez con `asyncio.gather`, y pedir muchos nodos en una sola llamada (`read_values`).
- Repartir los mensajes **MQTT** entre varias pasarelas con **suscripciones compartidas** (`$share/pasarelas/bicituria/estacion/+/ocupacion`): el intermediario entrega cada mensaje a una sola de ellas, y añadir pasarelas multiplica la capacidad.

{{< practicas "7.6" >}}

## 7. Apache Spark: un clúster para DataFrames

**{{< g "spark" "Apache Spark" >}}** reparte el trabajo sobre {{< g "dataframe" "DataFrames" >}} entre muchos núcleos o máquinas. Un programa (el *driver*) define las transformaciones; Spark las convierte en un plan, lo divide en **tareas** (una por partición de datos) y las reparte entre los **ejecutores**. Como Polars, es perezoso: nada se ejecuta hasta una **acción** (`count`, `show`, `write`).

```python
from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("bicituria").master("local[*]").getOrCreate()

viajes = (spark.read.csv("datos/bruto/viajes.csv", header=True, inferSchema=True)
               .withColumn("inicio", F.to_timestamp("inicio"))
               .filter(F.col("minutos") > 0)
               .withColumn("mes", F.month("inicio")))
print(viajes.rdd.getNumPartitions())

por_estacion = viajes.groupBy("origen").agg(F.count("*").alias("viajes"),
                                             F.avg("minutos").alias("media"))
viajes.write.mode("overwrite").partitionBy("mes").parquet("datos/procesado/viajes_spark")
```

Lo esencial para que Spark vaya rápido:

- **Particiones** del tamaño adecuado (de 100 a 200 MB en un clúster): pocas dejan núcleos parados; muchas añaden sobrecarga. `repartition(n)` y `coalesce(n)` las ajustan.
- Evitar los **barajados** (*shuffles*): `groupBy` y `join` mueven datos entre ejecutores. Si una tabla es pequeña (las estaciones), `F.broadcast(estaciones)` la copia a todos y evita mover la grande.
- Leer **Parquet particionado** y filtrar por la columna de partición.
- **Leer de bases de datos en paralelo** con `spark.read.jdbc(..., column="id", lowerBound=1, upperBound=2_000_000, numPartitions=8)`, y escribir con `write.jdbc` desde todas las particiones a la vez; con MongoDB, el conector oficial de Spark hace lo mismo.

`local[*]` usa todos los núcleos de tu ordenador: el mismo código funciona en un clúster cambiando solo el `master`, o en servicios gestionados en la nube como Amazon EMR, Databricks o Google Dataproc.

{{< practicas "7.7" >}}

## 8. Automatizar el flujo ETL

Un proceso ETL de verdad se ejecuta solo, cada noche, y alguien tiene que enterarse si falla. Los principios de un flujo automatizado:

- **{{< g "idempotente" "Idempotencia" >}}**: ejecutarlo dos veces con los mismos datos da el mismo resultado. Se consigue con cargas por partición que **sustituyen** (borrar la partición del día y volver a cargarla), con *upserts* y con registros de ficheros ya procesados. Así, tras un fallo, basta con relanzar.
- **Dependencias explícitas**: el flujo es un grafo dirigido sin ciclos (DAG). Las dimensiones se cargan antes que los hechos; los extractores independientes (banco, taller, sensores, Wikidata) pueden ir **en paralelo**.
- **Reintentos** con espera creciente para los fallos pasajeros (red, servidor ocupado) y **fallo claro** para los permanentes (fichero corrupto).
- **Parámetros** en vez de fechas fijas: el flujo recibe la fecha que procesa, lo que permite **rellenar** días pasados (*backfill*).
- **Registro y alertas**: cada ejecución deja constancia de qué hizo, cuántas filas, cuánto tardó y cómo acabó; si falla, avisa.
- **Configuración y secretos** fuera del código, en variables de entorno o un gestor de secretos.

{{< ilustra id="ud07-dag" alt="Flujo automático de cada noche como un grafo. Extraer viajes y extraer el tiempo van a la vez, luego se transforma, se valida y se carga. Si validar falla, no se carga y se avisa." pie="Cada tarea espera a las de su izquierda. Si validar falla, no se carga." >}}

Para programarlo hay varias opciones, de menos a más:

| Herramienta | Qué aporta |
|---|---|
| **cron** o un temporizador de systemd | ejecutar un script a una hora; nada más |
| **GitHub Actions** con `schedule` | programación, registro y avisos sin servidor propio (para cargas pequeñas) |
| **{{< g "orquestador" "Orquestadores" >}}**: Apache Airflow, Dagster, Prefect | DAG con dependencias, reintentos, paralelismo, rellenado, interfaz web con el historial de cada tarea |
| Servicios en la nube: AWS Glue, Azure Data Factory, Google Cloud Composer | orquestación gestionada integrada con sus almacenes |

Un ejemplo con **Prefect**, que convierte funciones normales en tareas con reintentos y ejecuta en paralelo las que no dependen entre sí:

```python
from datetime import date
from prefect import flow, task

@task(retries=3, retry_delay_seconds=[10, 60, 300])
def extraer_banco(dia: date): ...

@task(retries=2)
def extraer_sensores(dia: date): ...

@task
def cargar_almacen(banco, sensores, dia: date): ...

@flow(log_prints=True)
def flujo_nocturno(dia: date | None = None):
    dia = dia or date.today()
    b = extraer_banco.submit(dia)            # submit: se lanzan a la vez
    s = extraer_sensores.submit(dia)
    cargar_almacen(b, s, dia)

if __name__ == "__main__":
    flujo_nocturno.serve(name="bicituria-nocturno", cron="30 2 * * *")
```

Con Airflow o Dagster el código cambia, pero las ideas son las mismas: tareas pequeñas e idempotentes, dependencias, reintentos, parámetros y registro.

{{< practicas "7.8" >}}

## Autoevaluación

{{< quiz >}}
- q: "¿Qué diferencia una arquitectura MPP de una SMP?"
  options: ["MPP solo existe en la nube", "En MPP cada nodo tiene su CPU, memoria y disco y procesa su parte de los datos; en SMP los núcleos comparten memoria en un servidor", "SMP es más moderna", "MPP no usa SQL"]
  answer: 1
  explain: "MPP es shared nothing entre nodos; SMP comparte memoria dentro de una máquina."
- q: "Un proceso pasa el 25 % del tiempo en una parte que no se puede paralelizar. ¿Cuánto puede acelerarse como máximo?"
  options: ["Sin límite con suficientes núcleos", "4 veces", "25 veces", "2 veces"]
  answer: 1
  explain: "Ley de Amdahl: el máximo es 1 / 0,25 = 4."
- q: "Tienes que lanzar 40 consultas SPARQL a un servidor público. ¿Qué es lo más adecuado?"
  options: ["40 procesos a la vez", "Hilos o asyncio con un límite de 2 o 3 consultas simultáneas y reintentos", "Spark", "Una sola consulta cada hora"]
  answer: 1
  explain: "La tarea espera a la red; con concurrencia limitada se respeta al servidor."
- q: "¿Por qué conviene escribir los viajes en Parquet particionado por mes?"
  options: ["Porque ocupa más", "Para que las consultas de un mes solo lean su carpeta y cada mes se pueda reescribir o borrar por separado y en paralelo", "Porque Spark no lee CSV", "Para cifrarlo"]
  answer: 1
  explain: "Partition pruning al leer y operaciones independientes por partición al escribir."
- q: "En Spark, ¿qué hace F.broadcast(estaciones) en un join con los viajes?"
  options: ["Envía los viajes a todos los nodos", "Copia la tabla pequeña a todos los ejecutores y evita barajar la grande", "Borra duplicados", "Guarda en disco"]
  answer: 1
  explain: "Con una tabla pequeña en cada ejecutor, el join se hace sin mover los viajes."
- q: "El flujo nocturno falla a mitad de la carga. ¿Qué propiedad permite simplemente relanzarlo?"
  options: ["Que sea paralelo", "Que sea idempotente", "Que use Spark", "Que esté en la nube"]
  answer: 1
  explain: "Una carga idempotente produce el mismo resultado aunque se ejecute varias veces."
{{< /quiz >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud07-masivos-y-automatizacion/ud07-juego/): quiz, parejas y caza de errores.
