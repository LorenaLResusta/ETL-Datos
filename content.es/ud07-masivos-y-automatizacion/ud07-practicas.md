---
title: "UD07 · Prácticas"
weight: 2
bookToc: true
---

# UD07 · Prácticas

{{< ra "RA1:g,h" "RA2:g" "RA3:g" "RA4:e" "RA5:f" "RA6:e" "RA7:f" "RA8:g" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [7.1 Medir y paralelizar la extracción relacional](#práctica-71--medir-y-paralelizar-la-extracción-relacional) | Guiada | ●●○ | 2 | RA1: g, h; RA2: g |
| [7.2 Carga paralela y tablas particionadas](#práctica-72--carga-paralela-y-tablas-particionadas) | Guiada | ●●● | 1,5 | RA3: g |
| [7.3 MongoDB y Redis en paralelo](#práctica-73--mongodb-y-redis-en-paralelo) | Guiada | ●●○ | 1,5 | RA4: e; RA5: f |
| [7.4 Ficheros en paralelo con Polars y DuckDB](#práctica-74--ficheros-en-paralelo-con-polars-y-duckdb) | Guiada | ●●○ | 1,5 | RA6: e; RA7: f |
| [7.5 Fuentes externas concurrentes](#práctica-75--fuentes-externas-concurrentes) | Autónoma | ●●● | 1 | RA8: g |
| [7.6 Spark con dos millones de viajes](#práctica-76--spark-con-dos-millones-de-viajes) | Guiada | ●●● | 2 | RA1: g; RA2: g; RA6: e; RA7: f |
| [Tarea del proyecto · El flujo nocturno](#tarea-del-proyecto--el-flujo-nocturno) | Proyecto | ●●● | 1,5 | RA1: g, h; RA2: g; RA3: g; RA4: e; RA5: f; RA6: e; RA7: f; RA8: g |
| **Total** | | | **11 h** | |

---

## Práctica 7.1 · Medir y paralelizar la extracción relacional

{{< practica num="7.1" tipo="Guiada" duracion="2 h" nivel="2" ra="RA1: g, h; RA2: g" teo="7.2 7.3 7.4" entorno="Python 3.12 · psycopg · PostgreSQL 17" entrega="src/bicituria/etl/paralelo_pg.py + docs/p7_1-medidas.md" >}}

{{< teoria "7.1" >}}

#### Objetivo

Describir las plataformas de procesamiento masivo y paralelizar el acceso, el filtro y la transformación en una base de datos relacional.

#### Desarrollo

{{% steps %}}

1. **Más datos.** Genera un BiciTuria de dos millones de viajes (`python bicituria.py --viajes 2000000 --salida datos/grande`) y cárgalo en una tabla `viajes_grande` con `COPY`.
2. **Tu plataforma.** Anota núcleos, memoria y disco de tu equipo y clasifícalo (local, monolítico, SMP). Haz lo mismo con dos servicios en la nube de la teoría (un almacén MPP y un Spark gestionado).
3. **Paralelismo interno.** Ejecuta con `EXPLAIN ANALYZE` la agregación de minutos por estación con `max_parallel_workers_per_gather` a 0, 2 y 4. Copia los planes y los tiempos.
4. **Traer o agregar.** Mide el tiempo y los bytes recibidos de (a) traer la tabla entera a pandas y agregar en Python y (b) agregar en PostgreSQL y traer solo el resultado.
5. **Extracción por rangos.** Extrae la tabla en 12 ficheros (uno por mes) con 1, 2, 4 y 8 hilos, cada uno con su conexión y `COPY … TO STDOUT`. Haz una gráfica tiempo-hilos y explica dónde deja de mejorar.
6. **Informe** en `docs/p7_1-medidas.md` con las medidas y las conclusiones.

{{% /steps %}}

#### Lista de comprobación

- [ ] Clasificación de la plataforma local y de dos de la nube.
- [ ] Planes paralelos de PostgreSQL comparados.
- [ ] Comparación de traer los datos frente a agregar en origen.
- [ ] Extracción por rangos medida con distinto número de hilos.

---

## Práctica 7.2 · Carga paralela y tablas particionadas

{{< practica num="7.2" tipo="Guiada" duracion="1,5 h" nivel="3" ra="RA3: g" teo="7.4" entorno="Python 3.12 · psycopg · PostgreSQL 17" entrega="sql/p7_2-particiones.sql + src/bicituria/etl/carga_paralela.py" >}}

{{< teoria "7.2" >}}

#### Objetivo

Paralelizar las operaciones de carga, actualización y borrado en una base de datos relacional.

#### Desarrollo

{{% steps %}}

1. **Tabla particionada.** Crea `h_viajes_part` particionada por rango de `inicio`, con una partición por mes y una partición `DEFAULT` para las fechas raras.
2. **Carga en paralelo.** Carga los 12 ficheros de la práctica anterior, cada uno en su partición, con 1 y con 4 procesos. Crea los índices después de la carga y mide la diferencia con crearlos antes.
3. **Actualización en paralelo.** Recalcula los kilómetros de todos los viajes con un `UPDATE` por partición desde 4 conexiones. Compáralo con un único `UPDATE`.
4. **Borrado.** Elimina el mes de enero con `DELETE` en la tabla sin particionar y con `DETACH PARTITION` + `DROP TABLE` en la particionada. Anota los tiempos.
5. **Comprueba** que el número de filas final coincide y que una consulta de marzo solo lee su partición (`EXPLAIN`).

{{% /steps %}}

#### Lista de comprobación

- [ ] Tabla particionada por mes con partición por defecto.
- [ ] Carga paralela por partición medida.
- [ ] Actualización y borrado por partición comparados.
- [ ] Poda de particiones comprobada con EXPLAIN.

---

## Práctica 7.3 · MongoDB y Redis en paralelo

{{< practica num="7.3" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA4: e; RA5: f" teo="7.5" entorno="Python 3.12 · pymongo · redis-py" entrega="src/bicituria/etl/paralelo_nosql.py" >}}

{{< teoria "7.3" >}}

#### Objetivo

Paralelizar la extracción, la transformación y la carga en bases de datos NoSQL.

#### Desarrollo

{{% steps %}}

1. **Carga paralela.** Carga las lecturas de `ocupacion.jsonl` en MongoDB en trozos de 10 000 documentos con 1, 2 y 4 procesos y `ordered=False`. Mide cada caso.
2. **Transformar dentro.** Calcula la ocupación media por estación y día con una canalización que termine en `$merge` sobre la colección `ocupacion_diaria`. Vuelve a ejecutarla y comprueba que no duplica.
3. **Extracción repartida.** Extrae las lecturas por estación con un hilo por estación y compáralo con una única consulta.
4. **Redis.** Carga el estado de las estaciones hora a hora con y sin `pipeline`, y con 4 procesos con su propio cliente. ¿Mejora? Explica por qué Redis se comporta así.
5. **Fragmentación (ampliación).** Con el ejemplo oficial de MongoDB en Docker de un clúster con fragmentos, fragmenta `lecturas` por `{estacion: "hashed"}` y mira con `explain` cuántos fragmentos participan en una consulta de una estación y en una de todas.

{{% /steps %}}

#### Lista de comprobación

- [ ] Carga paralela en MongoDB medida.
- [ ] Agregación con $merge repetible.
- [ ] Extracción repartida comparada.
- [ ] Redis con pipeline y varios clientes, con explicación.

---

## Práctica 7.4 · Ficheros en paralelo con Polars y DuckDB

{{< practica num="7.4" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA6: e; RA7: f" teo="7.6" entorno="Python 3.12 · Polars · DuckDB · pandas" entrega="cuadernos/p7_4-ficheros.ipynb" >}}

{{< teoria "7.4" >}}

#### Objetivo

Paralelizar el acceso, el filtro y la transformación de ficheros, y la creación, modificación y borrado de datos en ellos.

#### Desarrollo

{{% steps %}}

1. **Trocea** el CSV de dos millones de viajes en 24 ficheros.
2. **Tres formas.** Calcula los viajes y la media de minutos por estación y mes con (a) pandas leyendo los ficheros uno detrás de otro; (b) `ProcessPoolExecutor` con pandas, un fichero por proceso, y juntando los parciales; (c) Polars con `scan_csv`; (d) DuckDB con `read_csv('…/*.csv')`. Mide tiempo y memoria.
3. **Escribe particionado.** Guarda los viajes en Parquet particionado por mes con Polars y con DuckDB y compara el tamaño con el CSV.
4. **Modifica y borra por partición.** Recalcula y reescribe solo la partición de marzo en paralelo con la de abril (dos procesos) y borra la de enero. Comprueba que las demás no se han tocado (fechas de modificación).
5. **Plan perezoso.** Muestra con `.explain()` el plan de Polars de la consulta del apartado 2 y localiza dónde ha empujado el filtro.

{{% /steps %}}

#### Lista de comprobación

- [ ] Cuatro estrategias comparadas con tiempos y memoria.
- [ ] Parquet particionado escrito con dos motores.
- [ ] Modificación y borrado por partición en paralelo.
- [ ] Plan perezoso explicado.

---

## Práctica 7.5 · Fuentes externas concurrentes

{{< practica num="7.5" tipo="Autónoma" duracion="1 h" nivel="3" ra="RA8: g" teo="7.6" entorno="Python 3.12 · asyncio · asyncua · SPARQLWrapper · paho-mqtt" entrega="src/bicituria/etl/concurrente.py" >}}

{{< teoria "7.5" >}}

#### Objetivo

Paralelizar la extracción y la transformación de datos de fuentes semánticas e IoT.

#### Desarrollo

{{% steps %}}

1. **OPC UA.** Arranca dos simuladores OPC UA en puertos distintos y lee los valores de los dos a la vez con `asyncio.gather`. Compara con leerlos uno detrás de otro.
2. **SPARQL.** Lanza 6 consultas a Wikidata (una por tipo de lugar) con un máximo de 2 simultáneas y reintentos con espera si el servidor responde 429. Compara con lanzarlas en serie.
3. **MQTT.** Arranca tres pasarelas con la suscripción compartida `$share/pasarelas/bicituria/estacion/+/ocupacion` y comprueba que cada mensaje llega a una sola y que entre las tres reciben todos.
4. **Conclusión.** Explica en el código qué tipo de cuello de botella tiene cada fuente y por qué no has usado procesos.

{{% /steps %}}

#### Lista de comprobación

- [ ] Lectura concurrente de dos servidores OPC UA.
- [ ] Consultas SPARQL con concurrencia limitada y reintentos.
- [ ] Reparto de mensajes MQTT entre pasarelas.

---

## Práctica 7.6 · Spark con dos millones de viajes

{{< practica num="7.6" tipo="Guiada" duracion="2 h" nivel="3" ra="RA1: g; RA2: g; RA6: e; RA7: f" teo="7.7" entorno="Python 3.12 · PySpark (local o imagen Docker spark:python3) · PostgreSQL 17" entrega="src/bicituria/etl/spark_viajes.py + docs/p7_6-spark.md" >}}

{{< teoria "7.6" >}}

#### Objetivo

Usar un motor de procesamiento distribuido para extraer, transformar y cargar grandes cantidades de datos.

#### Desarrollo

{{% steps %}}

1. **Arranca** una sesión con `local[*]` y abre la interfaz web de Spark (`http://localhost:4040`) durante toda la práctica.
2. **Lee** el CSV grande con un esquema explícito (sin `inferSchema`) y anota cuántas particiones crea.
3. **Transforma**: fechas a marca de tiempo, filtra viajes imposibles, añade mes y día de la semana. Une con las estaciones usando `broadcast` y sin él, y compara en la interfaz los *shuffles* de cada caso.
4. **Agrega** viajes y minutos por estación de origen, mes y día de la semana.
5. **Escribe** los viajes limpios en Parquet particionado por mes y el agregado en PostgreSQL con `write.jdbc`.
6. **Lee de PostgreSQL en paralelo** la tabla `viajes_grande` con `numPartitions=8` y compáralo con una sola partición.
7. **Mide** el tiempo total con `local[1]`, `local[2]` y `local[*]` y explica los resultados en `docs/p7_6-spark.md`.

{{% /steps %}}

#### Lista de comprobación

- [ ] Lectura con esquema explícito y particiones anotadas.
- [ ] Unión con y sin broadcast comparada en la interfaz de Spark.
- [ ] Parquet particionado y carga JDBC.
- [ ] Lectura JDBC paralela y escalado con núcleos medido.

---

## Tarea del proyecto · El flujo nocturno

{{< practica etiqueta="Proyecto" num="UD07" tipo="Proyecto" duracion="1,5 h" nivel="3" ra="RA1: g, h; RA2: g; RA3: g; RA4: e; RA5: f; RA6: e; RA7: f; RA8: g" teo="7.8" entorno="Python 3.12 · Prefect (o cron) · Docker" entrega="src/bicituria/etl/flujo.py programado y documentado" >}}

{{< teoria "7.P" >}}

Une todos los extractores y cargadores del módulo en `src/bicituria/etl/flujo.py`, un flujo que recibe la fecha que procesa, ejecuta **en paralelo** las extracciones independientes (base operacional, ficheros del banco y del taller, avisos de MongoDB, sensores y Wikidata), carga después las dimensiones y los hechos del almacén y termina con consultas de control (filas cargadas por tabla, días sin liquidación, horas sin sensores). Debe ser **idempotente** (relanzarlo no duplica nada), reintentar los fallos pasajeros, registrar cada ejecución y poder rellenar una semana pasada. Prográmalo a las 2:30 con Prefect o con cron y explica en el `README.md` cómo se arranca, cómo se relanza un día y dónde se ven los registros.
