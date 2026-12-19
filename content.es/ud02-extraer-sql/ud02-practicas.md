---
title: "UD02 · Prácticas"
weight: 2
bookToc: true
---

# UD02 · Prácticas

{{< ra "RA2:a,b,c,d,e,f" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [2.1 Conectar con la base operacional](#práctica-21--conectar-con-la-base-operacional) | Guiada | ●○○ | 1,5 | RA2: a |
| [2.2 Explorar el catálogo de la fuente](#práctica-22--explorar-el-catálogo-de-la-fuente) | Guiada | ●○○ | 1 | RA2: b |
| [2.3 Consultas en el origen](#práctica-23--consultas-en-el-origen) | Guiada | ●●○ | 2 | RA2: c, d |
| [2.4 Combinar tablas: JOIN, subconsultas y ventanas](#práctica-24--combinar-tablas-join-subconsultas-y-ventanas) | Guiada | ●●○ | 2,5 | RA2: e |
| [2.5 Varias fuentes, árboles y grafos](#práctica-25--varias-fuentes-árboles-y-grafos) | Guiada | ●●● | 2 | RA2: f |
| [2.6 Extracción incremental](#práctica-26--extracción-incremental) | Autónoma | ●●○ | 1,5 | RA2: a, c |
| [Tarea del proyecto · Extractor de la base operacional](#tarea-del-proyecto--extractor-de-la-base-operacional) | Proyecto | ●●○ | 0,5 | RA2: a, b, c, d |
| **Total** | | | **11 h** | |

---

## Práctica 2.1 · Conectar con la base operacional

{{< practica num="2.1" tipo="Guiada" duracion="1,5 h" nivel="1" ra="RA2: a" teo="2.1" entorno="Python 3.12 · psycopg 3 · SQLAlchemy · PostgreSQL 17" entrega="src/bicituria/etl/conexion.py + cuadernos/p2_1-conectar.ipynb" >}}

{{< teoria "2.1" >}}

#### Objetivo

Configurar varios conectores contra la base de datos operacional de BiciTuria y automatizar la conexión sin credenciales en el código.

#### Desarrollo

{{% steps %}}

1. **Credenciales.** Comprueba que tu `.env` tiene `PG_USER` y `PG_PASSWORD` y que `.env` está en `.gitignore` (`git check-ignore .env` debe responder con el nombre).
2. **psycopg.** Escribe en `src/bicituria/etl/conexion.py` una función `conectar()` que lea el entorno con `python-dotenv` y devuelva una conexión de psycopg. Si falta una variable, debe lanzar un error claro.
3. **SQLAlchemy.** Añade `motor()` que devuelva un `Engine` y úsalo con `pd.read_sql` para leer las estaciones.
4. **Herramienta gráfica.** Conéctate con Adminer (`http://localhost:8080`, servidor `postgres`) y con la consola `psql`. Anota qué te pide cada una.
5. **Errores.** Provoca tres fallos (contraseña mala, servidor parado con `docker compose stop postgres`, base de datos inexistente) y captura las excepciones de psycopg para mostrar un mensaje comprensible en cada caso.
6. **Automatización.** Haz que `python -m bicituria.etl.conexion` compruebe la conexión, escriba en un *log* la versión del servidor (`SELECT version()`) y termine con código 0 si va bien y 1 si falla. Comprueba el código con `echo $?`.
7. **Nube (lectura).** Busca en la documentación de un servicio gestionado de PostgreSQL en la nube qué cambiaría en tu cadena de conexión (servidor, `sslmode`, reglas de red) y anótalo.

{{% /steps %}}

#### Lista de comprobación

- [ ] Ninguna credencial en el código ni en el repositorio.
- [ ] Conexión con psycopg, SQLAlchemy, Adminer y psql.
- [ ] Tres errores capturados con mensaje claro.
- [ ] Comprobación automatizable con código de salida y *log*.
- [ ] Notas sobre la conexión a un servicio en la nube.

---

## Práctica 2.2 · Explorar el catálogo de la fuente

{{< practica num="2.2" tipo="Guiada" duracion="1 h" nivel="1" ra="RA2: b" teo="2.2" entorno="PostgreSQL 17 · psql" entrega="sql/p2_2-catalogo.sql + docs/p2_2-fuente.md" >}}

{{< teoria "2.2" >}}

#### Objetivo

Determinar la ubicación, el formato y la distribución física y lógica de una fuente relacional consultando su propio catálogo.

#### Desarrollo

{{% steps %}}

1. **Tablas y columnas.** Con `information_schema`, obtén la lista de tablas del esquema `public` y las columnas de cada una con su tipo y si admiten nulos.
2. **Claves.** Obtén las claves primarias y ajenas (`information_schema.table_constraints` y `key_column_usage`). Dibuja con Mermaid el diagrama de relaciones resultante.
3. **Tamaño.** Calcula el tamaño en disco y el número aproximado de filas de cada tabla con `pg_class`.
4. **Índices.** Lista los índices existentes (`pg_indexes`). ¿Hay alguno sobre `viajes.inicio`? Créalo si no.
5. **¿Principal o réplica?** Ejecuta `SELECT pg_is_in_recovery();`. Explica cómo lo usaría un script para negarse a extraer de la principal en horario de oficina.
6. **Ficha.** Redacta la ficha de la fuente en `docs/p2_2-fuente.md`: servidor, ubicación (local en Docker), esquema, tablas, volumen, índices y relaciones.

{{% /steps %}}

#### Lista de comprobación

- [ ] Consultas al catálogo guardadas en un fichero SQL.
- [ ] Diagrama de relaciones.
- [ ] Tamaños, filas e índices.
- [ ] Ficha de la fuente completa.

---

## Práctica 2.3 · Consultas en el origen

{{< practica num="2.3" tipo="Guiada" duracion="2 h" nivel="2" ra="RA2: c, d" teo="2.3 2.4" entorno="Python 3.12 · psycopg · pandas · PostgreSQL 17" entrega="sql/p2_3-consultas.sql + cuadernos/p2_3-origen.ipynb" >}}

{{< teoria "2.3" >}}

#### Objetivo

Extraer datos con consultas ad hoc, embebidas y con una herramienta de extracción, aplicando en el origen proyecciones, selecciones, agregaciones y ordenaciones, y medir la diferencia con hacerlo en Python.

#### Desarrollo

{{% steps %}}

1. **Ad hoc.** En `psql`, escribe consultas para: (a) los viajes de un día concreto con solo las columnas de origen, destino e inicio; (b) los viajes de más de 45 minutos; (c) el número de viajes por estación de origen ordenado de mayor a menor; (d) los minutos medios por hora del día; (e) las 10 personas con más kilómetros.
2. **Herramienta de extracción.** Exporta el resultado de (c) a CSV con `\copy (SELECT …) TO 'viajes_estacion.csv' CSV HEADER`.
3. **Embebidas.** Haz las mismas cinco consultas desde Python con psycopg, **parametrizando** el día y el umbral de minutos.
4. **Comparación.** Resuelve (c) y (d) de dos formas: (1) agregando en SQL; (2) trayendo todos los viajes con `SELECT *` y agregando con pandas. Mide en cada caso el tiempo (`time.perf_counter`), el número de filas transferidas y la memoria del *DataFrame* (`df.memory_usage(deep=True).sum()`).
5. **Cursor de servidor.** Recorre todos los viajes con un cursor con nombre y `itersize = 5000`, contando los de cada mes sin guardarlos en memoria.
6. **Índice.** Compara con `EXPLAIN ANALYZE` la consulta de viajes de un mes escrita con `WHERE inicio >= … AND inicio < …` y con `WHERE extract(month FROM inicio) = …`. ¿Cuál usa el índice?

{{% /steps %}}

#### Lista de comprobación

- [ ] Cinco consultas ad hoc y su versión embebida parametrizada.
- [ ] Exportación con `\copy`.
- [ ] Tabla comparativa de tiempo, filas y memoria.
- [ ] Recorrido con cursor de servidor.
- [ ] Planes de ejecución comparados.

---

## Práctica 2.4 · Combinar tablas: JOIN, subconsultas y ventanas

{{< practica num="2.4" tipo="Guiada" duracion="2,5 h" nivel="2" ra="RA2: e" teo="2.5" entorno="PostgreSQL 17 · psql o Adminer" entrega="sql/p2_4-transformaciones.sql" >}}

{{< teoria "2.4" >}}

#### Objetivo

Resolver extracciones que necesitan operaciones complejas de transformación en SQL.

#### Desarrollo

Escribe una consulta para cada enunciado. Antes de cada una, un comentario con lo que pide y la técnica que usas:

{{% steps %}}

1. **JOIN.** Viajes con el nombre y el barrio de la estación de origen **y** de destino (la misma tabla dos veces, con alias).
2. **LEFT JOIN.** Todas las estaciones con su número de salidas en agosto, incluidas las que tienen cero.
3. **CROSS JOIN.** Una fila por estación y hora del día (60 × 24) con los viajes de esa combinación, poniendo 0 donde no hay ninguno (`generate_series` + `LEFT JOIN` + `coalesce`).
4. **Subconsulta.** Personas cuyo trayecto medio es más largo que la media de su tipo de abono (subconsulta correlacionada).
5. **Operaciones de conjuntos.** Estaciones que fueron origen pero nunca destino en diciembre (`EXCEPT`), y estaciones que fueron las diez con más salidas tanto en enero como en julio (`INTERSECT`).
6. **Funciones.** Clasifica cada viaje en `corto`, `medio` o `largo` con `CASE`, extrae la franja horaria (`madrugada`, `mañana`, `tarde`, `noche`) y calcula la velocidad media en km/h evitando la división por cero con `nullif`.
7. **Ventanas.** Para cada estación y día: viajes, media móvil de 7 días, diferencia con el mismo día de la semana anterior (`lag(…, 7)`) y puesto del día entre todas las estaciones.
8. **CTE.** Reescribe la consulta más larga que hayas hecho con `WITH` para que se lea por pasos.

{{% /steps %}}

#### Lista de comprobación

- [ ] Ocho consultas comentadas que funcionan.
- [ ] Uso correcto de JOIN interno, externo y cruzado.
- [ ] Subconsulta correlacionada y operaciones de conjuntos.
- [ ] Funciones de transformación y de ventana.

---

## Práctica 2.5 · Varias fuentes, árboles y grafos

{{< practica num="2.5" tipo="Guiada" duracion="2 h" nivel="3" ra="RA2: f" teo="2.6" entorno="Python 3.12 · pandas · NetworkX · PostgreSQL 17" entrega="cuadernos/p2_5-programaticas.ipynb" >}}

{{< teoria "2.5" >}}

#### Objetivo

Aplicar transformaciones programáticas complejas en el lenguaje huésped: varias fuentes y destinos a la vez, carga en memoria, estructuras de árbol y de grafo y tablas intermedias.

#### Desarrollo

{{% steps %}}

1. **Varias fuentes.** Lee de PostgreSQL los viajes agregados por estación y hora, y del fichero `tiempo.json` la meteorología. Únelos por hora con `merge` y añade columnas calculadas: `lluvia` (sí/no), `temperatura_redondeada` y `fin_de_semana`.
2. **Varios destinos.** Escribe el resultado a la vez en una tabla de PostgreSQL (`to_sql`), en un CSV y en un Parquet, con una sola función que reciba la lista de destinos.
3. **Árbol.** Construye en memoria la jerarquía ciudad → barrio → estación como diccionario anidado con el total de viajes en cada nivel, y expórtala a JSON. Haz lo mismo en SQL con `GROUP BY ROLLUP (barrio, estacion)` y compara.
4. **Grafo.** Construye con NetworkX el grafo dirigido de viajes entre estaciones con peso igual al número de viajes. Calcula las 5 estaciones con más PageRank y los 10 trayectos más frecuentes. ¿Qué te dicen para el reequilibrado?
5. **Tabla intermedia.** Crea una tabla temporal (`CREATE TEMP TABLE`) con los viajes de una semana, crea un índice sobre ella y lanza tres consultas sobre esa tabla en lugar de sobre `viajes`. ¿Cuándo compensa?
6. **Sin programar.** Instala Apache Hop o KNIME y reproduce el paso 1 de forma gráfica (opcional para subir nota). Compara el esfuerzo con el código.

{{% /steps %}}

#### Lista de comprobación

- [ ] Unión de una base de datos y un fichero.
- [ ] Escritura simultánea en tres destinos.
- [ ] Jerarquía en árbol con totales, en Python y en SQL.
- [ ] Grafo de viajes con centralidad y trayectos frecuentes.
- [ ] Uso justificado de una tabla intermedia.

---

## Práctica 2.6 · Extracción incremental

{{< practica num="2.6" tipo="Autónoma" duracion="1,5 h" nivel="2" ra="RA2: a, c" teo="2.3 2.7" entorno="Python 3.12 · psycopg · PostgreSQL 17" entrega="src/bicituria/etl/incremental.py" >}}

{{< teoria "2.6" >}}

#### Objetivo

Diseñar y programar una extracción incremental repetible que solo traiga los viajes nuevos.

#### Desarrollo

{{% steps %}}

1. **Marca de agua.** Crea en PostgreSQL una tabla `control_extraccion(fuente text primary key, marca timestamptz, filas int, ejecutado timestamptz)`.
2. **Programa** `incremental.py`, que lea la marca de `viajes`, extraiga con una consulta parametrizada los viajes con `inicio` posterior, los guarde en un Parquet con la fecha en el nombre y actualice la marca **en la misma transacción** que registra la ejecución.
3. **Simula días.** Borra de la base los viajes de diciembre, ejecuta la extracción, vuelve a insertarlos por partes (una semana cada vez) y ejecuta tras cada inserción. Comprueba que no se pierde ni se duplica ningún viaje.
4. **Fallo a mitad.** Provoca un error después de escribir el Parquet y antes de actualizar la marca. ¿Qué pasa al relanzar? Haz que la extracción sea repetible sin duplicar.
5. **Modificaciones.** Explica qué pasaría si un viaje antiguo se corrigiera (por ejemplo, sus minutos). Propón cómo detectarlo con una columna `actualizado_en` y un disparador, y prográmalo.

{{% /steps %}}

#### Lista de comprobación

- [ ] Tabla de control y marca de agua.
- [ ] Extracción incremental sin pérdidas ni duplicados.
- [ ] Comportamiento correcto ante un fallo.
- [ ] Detección de modificaciones con disparador.

---

## Tarea del proyecto · Extractor de la base operacional

{{< practica etiqueta="Proyecto" num="UD02" tipo="Proyecto" duracion="0,5 h" nivel="2" ra="RA2: a, b, c, d" teo="2.1 2.7" entorno="Python 3.12 · psycopg" entrega="src/bicituria/etl/extraer_sql.py" >}}

{{< teoria "2.P" >}}

Reúne en `src/bicituria/etl/extraer_sql.py` lo mejor de la unidad: la conexión de la práctica 2.1, una función por cada extracción que necesitará el almacén (estaciones, usuarios, viajes incrementales y viajes agregados por estación y hora, filtrados y agregados en el origen) y una función `main()` que admita `--desde` y `--hasta` en la línea de órdenes. Documenta en el `README.md` cómo se ejecuta y qué produce.
