---
title: "UD02 · Teoría"
weight: 1
bookToc: true
---

# UD02 · Extraer y transformar con SQL

## Resumen del tema

Las bases de datos relacionales son la fuente más común de una organización. Para extraer de ellas hay que **conectarse** con el {{< g "conector" "conector" >}} adecuado, **localizar** los datos (qué servidor, qué esquema, qué tabla, qué réplica) y **consultar** con SQL, idealmente filtrando, combinando y agregando **en el origen** para traer solo lo necesario. En esta unidad aprendes a hacerlo con consultas ad hoc, con SQL embebido en Python y con herramientas de extracción, y a completar con pandas las transformaciones que SQL no resuelve bien.

{{< ra "RA2:a,b,c,d,e,f" >}}

> [!TIP]
> **Desde cero.** Si quieres saber cuántos viajes salieron ayer de cada estación, puedes pedirle a la base de datos los 90 000 viajes del año y contarlos tú en Python, o puedes pedirle que los cuente ella y te mande 60 números. La segunda opción es cientos de veces más rápida y no satura la red. Casi todo este tema es aprender a pedir los 60 números.

### Objetivos de aprendizaje

- Configurar conectores para acceder a bases de datos relacionales desde Python.
- Determinar la ubicación y la estructura de una fuente relacional.
- Extraer datos con consultas ad hoc, SQL embebido y herramientas de extracción.
- Aplicar en origen proyecciones, selecciones, agregaciones y ordenaciones.
- Usar JOIN, subconsultas, operaciones de conjuntos, funciones y ventanas.
- Hacer transformaciones programáticas complejas en el lenguaje huésped.
- Diseñar extracciones incrementales.

---

## 1. Conectores y pasarelas

Un programa no habla directamente con PostgreSQL: usa un **{{< g "conector" "conector" >}}** (controlador o *driver*) que implementa el protocolo del gestor. Hay conectores nativos de cada lenguaje y pasarelas genéricas:

| Tipo | Ejemplos | Cuándo |
|---|---|---|
| Nativo de Python | **psycopg 3** (PostgreSQL), mysql-connector, oracledb | lo más directo y rápido |
| Capa de abstracción | **SQLAlchemy** | mismo código para varios gestores; lo usa pandas |
| Pasarela genérica | ODBC (`pyodbc`), JDBC | gestores sin conector nativo, herramientas gráficas |
| Herramientas de extracción | `psql`, `pg_dump`, DBeaver, Apache NiFi, Airbyte | volcados completos, integraciones sin programar |

Una conexión necesita: servidor, puerto, base de datos, usuario, contraseña y, en la nube, opciones de cifrado (SSL). **Las credenciales nunca van en el código**: se leen del entorno.

```python
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()                                     # lee el fichero .env
dsn = f"host=localhost port=5432 dbname=bicituria user={os.environ['PG_USER']} password={os.environ['PG_PASSWORD']}"
with psycopg.connect(dsn) as con:                 # se cierra sola al salir del bloque
    with con.cursor() as cur:
        cur.execute("SELECT count(*) FROM viajes")
        print(cur.fetchone()[0])
```

Con SQLAlchemy, la conexión se describe con una URL y la puede usar pandas:

```python
from sqlalchemy import create_engine
motor = create_engine(f"postgresql+psycopg://{os.environ['PG_USER']}:{os.environ['PG_PASSWORD']}@localhost:5432/bicituria")
import pandas as pd
df = pd.read_sql("SELECT * FROM estaciones", motor)
```

En una base de datos en la nube (Amazon RDS, Azure Database, Cloud SQL) el código es el mismo, cambiando el servidor y añadiendo `sslmode=require`. Lo que cambia es la **red**: hay que abrir el acceso solo a las IP necesarias o conectarse a través de una red privada.

**Automatizar la captura** significa que el programa de extracción se pueda ejecutar sin intervención: credenciales en el entorno, parámetros (fechas) en la línea de órdenes, errores registrados en un *log* y código de salida distinto de cero si falla, para que un programador de tareas lo detecte.

{{< practicas "2.1" >}}

## 2. Localizar los datos

Antes de consultar hay que confirmar **dónde** están y **cómo** están organizados. Toda base de datos relacional describe su propia estructura en el catálogo `information_schema`:

```sql
-- qué tablas hay en el esquema public
SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';

-- qué columnas y tipos tiene viajes
SELECT column_name, data_type, is_nullable
FROM information_schema.columns WHERE table_name = 'viajes' ORDER BY ordinal_position;

-- cuánto ocupa cada tabla y cuántas filas aproximadas tiene (PostgreSQL)
SELECT relname, pg_size_pretty(pg_total_relation_size(oid)), reltuples::bigint
FROM pg_class WHERE relkind = 'r' AND relnamespace = 'public'::regnamespace;
```

Y en cuanto a la **distribución física y lógica**:

| Pregunta | Cómo se averigua |
|---|---|
| ¿Es el servidor principal o una réplica? | `SELECT pg_is_in_recovery();` devuelve `true` en una réplica de solo lectura |
| ¿Está la tabla particionada? | `\d+ viajes` en psql muestra sus particiones |
| ¿En qué esquema está? | `information_schema.tables.table_schema` |
| ¿En local o en la nube? | por el nombre del servidor y la documentación de la infraestructura |

{{< practicas "2.2" >}}

## 3. Tres maneras de extraer

| Manera | Cómo | Ejemplo |
|---|---|---|
| **Instrucciones ad hoc** | escribir SQL a mano en una consola o herramienta | `psql` o Adminer para explorar y para extracciones puntuales |
| **SQL embebido en un lenguaje huésped** | el programa construye y ejecuta las consultas | Python con psycopg o SQLAlchemy |
| **Herramientas de extracción** | volcado o copia en bloque | `\copy (SELECT …) TO 'fichero.csv' CSV HEADER`, `pg_dump`, Airbyte |

En el SQL embebido, los valores variables se pasan **siempre** como parámetros, nunca pegándolos al texto de la consulta. Una **{{< g "parametrizada" "consulta parametrizada" >}}** evita la inyección de SQL y además es más eficiente:

```python
# MAL: si desde viene de fuera, alguien puede inyectar SQL
cur.execute(f"SELECT * FROM viajes WHERE inicio >= '{desde}'")
# BIEN: el conector envía el valor por separado
cur.execute("SELECT * FROM viajes WHERE inicio >= %s AND inicio < %s", (desde, hasta))
```

Con resultados grandes, no hay que traer todo a memoria de golpe. Un **cursor de servidor** va pidiendo filas por bloques:

```python
with con.cursor(name="extraccion") as cur:          # con nombre = cursor de servidor
    cur.itersize = 10_000
    cur.execute("SELECT * FROM viajes")
    for fila in cur:                                 # llegan de 10 000 en 10 000
        procesar(fila)
```

Y con pandas, `pd.read_sql(..., chunksize=50_000)` devuelve un iterador de *DataFrames*.

{{< practicas "2.3" >}}

## 4. Filtrar y transformar en el origen

Las cuatro operaciones básicas de transformación se pueden hacer en SQL, dentro de la base de datos:

| Operación | SQL | Qué reduce |
|---|---|---|
| **Proyección** | `SELECT col1, col2` | columnas |
| **Selección** | `WHERE condición` | filas |
| **Agregación** | `GROUP BY` con `count`, `sum`, `avg`… | filas: muchas se resumen en una |
| **Ordenación** | `ORDER BY` | nada, pero entrega en el orden útil |

{{< animacion titulo="Filtrar en el origen o traerlo todo" alto="270" >}}
nodos:
  - {id: db, x: 90, y: 120, t: "PostgreSQL", sub: "90 000 viajes", forma: cilindro, w: 130, h: 80, c: 1}
  - {id: py, x: 540, y: 120, t: "Python", sub: "proceso ETL", forma: pc, w: 140, h: 70, c: 3}
  - {id: red, x: 320, y: 120, t: "red", forma: etiqueta, w: 60, h: 24, c: 5}
  - {id: m, x: 320, y: 235, t: "", forma: texto, w: 600, h: 20}
flechas:
  - {id: f1, de: db, a: py, sin: true, discont: true}
pasos:
  - texto: "Queremos los **viajes por estación de ayer**. La base de datos tiene 90 000 viajes del año."
    mostrar: [db, py, red, f1, m]
    cambiar: {m: "Objetivo: 60 números"}
  - texto: "**Opción A, traerlo todo:** `SELECT * FROM viajes`. Viajan 90 000 filas con 9 columnas por la red y Python las filtra y cuenta."
    cambiar: {m: "A · 90 000 filas × 9 columnas por la red"}
    viaje: [{de: db, a: py, t: "90 000 filas", c: 4}]
  - texto: "Python tiene que guardar todo en memoria, descartar el 99,7 % y agrupar. Lento y desperdiciado."
    cambiar: {m: "A · se descarta casi todo al llegar"}
    resaltar: [py]
  - texto: "**Opción B, filtrar en el origen:** `SELECT origen, count(*) FROM viajes WHERE inicio::date = current_date - 1 GROUP BY origen`. La base de datos usa sus índices, filtra y cuenta."
    cambiar: {m: "B · la base de datos filtra y agrega"}
    resaltar: [db]
  - texto: "Solo viajan **60 filas de 2 columnas**. Menos red, menos memoria y la base de datos hace lo que mejor sabe hacer."
    cambiar: {m: "B · 60 filas × 2 columnas por la red"}
    viaje: [{de: db, a: py, t: "60 filas", c: 2}]
{{< /animacion >}}

Ejemplos con la base operacional de BiciTuria:

```sql
-- viajes por estación de origen y hora en marzo, solo de abono anual, de más a menos
SELECT v.origen, extract(hour FROM v.inicio) AS hora, count(*) AS viajes, round(avg(v.minutos), 1) AS min_medios
FROM viajes v
WHERE v.inicio >= '2026-03-01' AND v.inicio < '2026-04-01'
  AND v.usuario IN (SELECT id FROM usuarios WHERE abono = 'anual')
GROUP BY v.origen, hora
HAVING count(*) >= 5
ORDER BY viajes DESC;
```

> [!NOTE]
> Fíjate en el filtro de fechas: `inicio >= '2026-03-01' AND inicio < '2026-04-01'` y no `extract(month FROM inicio) = 3`. La primera forma puede usar un índice sobre `inicio`; la segunda obliga a calcular la función en cada fila.

{{< practicas "2.4" >}}

## 5. Operaciones complejas de transformación

{{< ilustra id="group-by" alt="Siete alumnos de los grupos 1DAM, 1DAW y sin grupo se reparten en tres montones según cod_grupo. COUNT cuenta cada montón y el resultado tiene una fila por grupo: 1DAM 3, 1DAW 2 y nulo 2." pie="Primero se hacen los montones y después se cuenta cada uno. Los nulos forman su propio montón." >}}

### Cruce de datos

Un **{{< g "join" "JOIN" >}}** combina filas de varias tablas:

| JOIN | Qué devuelve | Ejemplo |
|---|---|---|
| `INNER JOIN` | solo las filas con pareja en las dos tablas | viajes con su estación de origen |
| `LEFT JOIN` | todas las de la izquierda, con nulos si no hay pareja | todas las estaciones, aunque no tengan viajes |
| `FULL JOIN` | todas las de las dos | conciliar dos listados |
| `CROSS JOIN` | todas las combinaciones | todas las estaciones × todas las horas, para rellenar huecos |

```sql
-- estaciones sin ningún viaje en diciembre (LEFT JOIN + IS NULL = antijoin)
SELECT e.id, e.nombre
FROM estaciones e
LEFT JOIN viajes v ON v.origen = e.id AND v.inicio >= '2026-12-01'
WHERE v.id IS NULL;
```

### Subconsultas, uniones y diferencias

```sql
-- personas que viajaron en enero pero no en febrero (diferencia)
SELECT usuario FROM viajes WHERE inicio >= '2026-01-01' AND inicio < '2026-02-01'
EXCEPT
SELECT usuario FROM viajes WHERE inicio >= '2026-02-01' AND inicio < '2026-03-01';

-- estaciones con más salidas que la media (subconsulta escalar)
SELECT origen, count(*) FROM viajes GROUP BY origen
HAVING count(*) > (SELECT count(*)::numeric / count(DISTINCT origen) FROM viajes);
```

`UNION` junta resultados quitando duplicados (`UNION ALL` los mantiene y es más rápida), `INTERSECT` da los comunes y `EXCEPT` los que están en el primero y no en el segundo.

### Funciones de cálculo y transformación

SQL tiene funciones para casi todo: `CASE` para reglas, funciones de texto (`lower`, `trim`, `regexp_replace`), de fecha (`date_trunc`, `extract`, `age`), de conversión (`::int`, `to_date`) y de nulos (`coalesce`, `nullif`).

```sql
SELECT id,
       date_trunc('hour', inicio) AS hora,
       CASE WHEN minutos < 10 THEN 'corto' WHEN minutos < 30 THEN 'medio' ELSE 'largo' END AS tipo,
       coalesce(km, 0) AS km
FROM viajes;
```

### Funciones de ventana y expresiones comunes

Las **{{< g "ventana" "funciones de ventana" >}}** calculan sobre un grupo de filas sin juntarlas: rankings, acumulados, medias móviles, comparar con la fila anterior. Las **CTE** (`WITH`) ponen nombre a pasos intermedios y hacen legibles las consultas largas:

```sql
WITH diarios AS (
    SELECT origen, inicio::date AS dia, count(*) AS viajes
    FROM viajes GROUP BY origen, dia
)
SELECT origen, dia, viajes,
       round(avg(viajes) OVER (PARTITION BY origen ORDER BY dia ROWS 6 PRECEDING), 1) AS media_7_dias,
       viajes - lag(viajes) OVER (PARTITION BY origen ORDER BY dia) AS cambio_vs_ayer,
       rank() OVER (PARTITION BY dia ORDER BY viajes DESC) AS puesto_del_dia
FROM diarios;
```

{{< practicas "2.5" >}}

## 6. Transformaciones programáticas en el lenguaje huésped

Hay transformaciones que SQL no resuelve bien o que necesitan datos de varias fuentes a la vez. Entonces se extrae lo justo y se transforma en el **lenguaje huésped** con un **{{< g "dataframe" "DataFrame" >}}**:

```python
viajes = pd.read_sql("SELECT origen, date_trunc('hour', inicio) AS hora, count(*) AS n FROM viajes GROUP BY 1, 2", motor)
tiempo = pd.json_normalize(json.load(open("datos/tiempo.json"))["datos"])     # otra fuente: un fichero
tiempo["hora"] = pd.to_datetime(tiempo["hora"])
tabla = viajes.merge(tiempo, on="hora", how="left")                          # cruce entre fuentes distintas
tabla["lluvia"] = tabla["lluvia_mm"] > 0
pivot = tabla.pivot_table(index="hora", columns="origen", values="n", fill_value=0)   # una columna por estación
```

Situaciones típicas que piden programación:

| Situación | Técnica |
|---|---|
| Leer de varias fuentes y escribir en varios destinos a la vez | un *DataFrame* intermedio por fuente y `merge`; escribir cada salida |
| Datos que caben en memoria y se reutilizan | carga directa en memoria y transformaciones encadenadas |
| Estructuras jerárquicas (categorías, organigramas) | **árbol**: diccionarios anidados o consultas recursivas `WITH RECURSIVE` |
| Relaciones entre elementos (viajes entre estaciones) | **grafo** con NetworkX: nodos = estaciones, aristas = viajes |
| Resultados intermedios grandes | **tablas intermedias** (temporales o de *staging*) en la propia base de datos |
| Pasos que se pueden hacer sin programar | herramientas gráficas como Apache Hop o KNIME, que dibujan el flujo |

```python
import networkx as nx
flujos = pd.read_sql("SELECT origen, destino, count(*) AS n FROM viajes GROUP BY 1, 2", motor)
G = nx.from_pandas_edgelist(flujos, "origen", "destino", edge_attr="n", create_using=nx.DiGraph)
nx.pagerank(G, weight="n")       # qué estaciones son más «centrales» en la red de viajes
```

{{< practicas "2.6" >}}

## 7. Extracciones incrementales

Extraer todo cada noche funciona con 90 000 viajes, pero no con 90 millones. Una **{{< g "incremental" "extracción incremental" >}}** solo recoge lo nuevo desde la última vez, usando una **marca de agua**:

```python
ultima = leer_marca("viajes")                       # p. ej., la última fecha extraída, guardada en un fichero o tabla
cur.execute("SELECT * FROM viajes WHERE inicio > %s ORDER BY inicio", (ultima,))
filas = cur.fetchall()
if filas:
    guardar(filas)
    escribir_marca("viajes", filas[-1].inicio)      # solo si todo ha ido bien
```

| Marca de agua | Ventaja | Problema |
|---|---|---|
| Identificador creciente | sencilla | no detecta modificaciones |
| Fecha de modificación (`actualizado_en`) | detecta cambios | hay que mantenerla con un disparador; ojo con relojes y transacciones largas |
| Captura de cambios (CDC) | detecta altas, cambios y bajas leyendo el registro de la base de datos | más compleja (Debezium, replicación lógica) |

Y tres buenas prácticas para cualquier extracción:

- **No tocar producción** en hora punta: réplica de lectura, horario nocturno o extracción incremental.
- **Registrar** cada ejecución: cuándo, cuántas filas, cuánto tardó, si falló.
- **Hacerla repetible**: si falla a mitad, volver a lanzarla no debe duplicar ni perder datos.

> [!WARNING]
> **Error típico:** guardar la marca antes de terminar la carga. Si falla a mitad, esos datos no se volverán a leer nunca. Primero carga, después marca.

{{< ilustra id="ud02-incremental" alt="Extracción incremental. La carga completa copia todas las filas cada noche. La incremental recuerda la última marca, las 02:00 de ayer, y trae solo las filas posteriores." pie="Se guarda por dónde se iba y se trae solo lo nuevo." >}}

{{< practicas "2.7" >}}

## Autoevaluación

{{< quiz >}}
- q: "¿Dónde deben estar la contraseña y el usuario de la base de datos en un script de extracción?"
  options: ["En el código, en una constante", "En variables de entorno o un fichero .env fuera del repositorio", "En un comentario", "En la URL del repositorio"]
  answer: 1
  explain: "Las credenciales se leen del entorno; el repositorio solo lleva un .env.ejemplo sin valores reales."
- q: "¿Qué consulta devuelve `true` si estás conectado a una réplica de solo lectura de PostgreSQL?"
  options: ["SELECT version();", "SELECT pg_is_in_recovery();", "SELECT current_user;", "SHOW replicas;"]
  answer: 1
  explain: "Una réplica está en modo de recuperación continua y pg_is_in_recovery() lo indica."
- q: "¿Por qué hay que usar consultas parametrizadas?"
  options: ["Porque son más cortas", "Para evitar la inyección de SQL y reutilizar el plan de ejecución", "Porque pandas no admite otras", "Para cifrar los datos"]
  answer: 1
  explain: "Los valores viajan separados del texto SQL y no pueden alterar la consulta."
- q: "¿Qué JOIN usarías para obtener todas las estaciones, también las que no tienen ningún viaje?"
  options: ["INNER JOIN", "LEFT JOIN desde estaciones", "CROSS JOIN", "EXCEPT"]
  answer: 1
  explain: "LEFT JOIN conserva todas las filas de la tabla de la izquierda y rellena con nulos."
- q: "Quieres la media móvil de 7 días de los viajes de cada estación sin perder el detalle diario. ¿Qué usas?"
  options: ["GROUP BY", "Una función de ventana con PARTITION BY y ROWS 6 PRECEDING", "UNION ALL", "Una subconsulta escalar"]
  answer: 1
  explain: "Las funciones de ventana calculan sobre un grupo de filas sin agruparlas."
- q: "¿Qué problema tiene usar un identificador creciente como marca de agua de una extracción incremental?"
  options: ["Es lento", "No detecta las filas modificadas, solo las nuevas", "No se puede ordenar", "Duplica las filas"]
  answer: 1
  explain: "Una fila antigua que cambia conserva su identificador y no se vuelve a extraer."
{{< /quiz >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud02-extraer-sql/ud02-juego/): quiz, parejas y caza de errores.
