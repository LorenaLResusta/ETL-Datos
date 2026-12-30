---
title: "UD03 · Teoría"
weight: 1
bookToc: true
---

# UD03 · Cargar en bases de datos relacionales

## Resumen del tema

Cargar es la última letra de ETL y la que más se descuida. Hay que **crear las estructuras** de destino con {{< g "ddl" "DDL" >}}, **llenarlas y mantenerlas** con {{< g "dml" "DML" >}}, elegir el **modelo** adecuado al uso (no se diseña igual una base para la app que un almacén para analizar), **controlar quién accede** con {{< g "dcl" "DCL" >}} y **cargar mucho y rápido** con las herramientas de carga masiva del gestor. En esta unidad diseñas y cargas el almacén de datos de BiciTuria en PostgreSQL con un esquema en estrella.

{{< ra "RA3:a,b,c,d,e,f" >}}

> [!TIP]
> **Desde cero.** La base de datos de la app de BiciTuria está pensada para apuntar viajes uno a uno, muy rápido y sin errores. El almacén está pensado para preguntar «¿cuántos viajes hubo por barrio y mes los días de lluvia?». Son dos muebles distintos: un archivador con cajones pequeños bien etiquetados (OLTP) y una mesa grande donde extiendes todo para mirarlo de un vistazo (OLAP).

### Objetivos de aprendizaje

- Crear tablas, relaciones, vistas e índices con DDL de forma ad hoc, embebida y gráfica.
- Cargar, actualizar y borrar datos con DML, incluida la actualización o inserción (*upsert*).
- Diferenciar los modelos OLTP y OLAP y diseñar un esquema en estrella.
- Combinar consulta, transformación y carga dentro de una misma base de datos.
- Configurar roles y permisos para garantizar la confidencialidad.
- Usar las herramientas de carga masiva del gestor.

---

## 1. Crear las estructuras con DDL

El **{{< g "ddl" "DDL" >}}** crea, modifica y borra estructuras. Las piezas que vas a usar:

```sql
CREATE SCHEMA almacen;                                   -- un espacio de nombres aparte del operacional

CREATE TABLE almacen.dim_estacion (
    estacion_sk  integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,   -- clave subrogada
    estacion_id  integer NOT NULL UNIQUE,                            -- clave del sistema origen
    nombre       text    NOT NULL,
    barrio       text    NOT NULL,
    capacidad    smallint CHECK (capacidad > 0),
    lat          numeric(9, 6),
    lon          numeric(9, 6)
);

CREATE INDEX ix_dim_estacion_barrio ON almacen.dim_estacion (barrio);

CREATE VIEW almacen.v_estaciones_grandes AS
    SELECT * FROM almacen.dim_estacion WHERE capacidad >= 25;

ALTER TABLE almacen.dim_estacion ADD COLUMN activa boolean NOT NULL DEFAULT true;
```

Las **restricciones** (`PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, `NOT NULL`, `CHECK`) son la primera línea de defensa de la calidad: una carga que intenta meter una capacidad negativa falla en vez de ensuciar el almacén.

El currículo pide crear estructuras de tres maneras:

| Manera | Cómo | Cuándo |
|---|---|---|
| **Instrucciones ad hoc** | un fichero `almacen.sql` que se ejecuta con `psql -f` | lo habitual: el DDL se versiona en Git |
| **Embebido en el lenguaje huésped** | `cur.execute("CREATE TABLE IF NOT EXISTS …")` o SQLAlchemy `metadata.create_all()` | cuando el programa ETL crea sus propias tablas intermedias |
| **Herramientas gráficas** | Adminer, DBeaver, pgAdmin | explorar y prototipar; luego exportar el DDL a un fichero |

> [!NOTE]
> Escribe el DDL **idempotente** (`CREATE TABLE IF NOT EXISTS`, `CREATE OR REPLACE VIEW`) para poder ejecutar el mismo fichero en un entorno nuevo o ya creado. En proyectos grandes se usan herramientas de **migraciones** (Alembic, Flyway) que aplican los cambios en orden y recuerdan cuáles ya se aplicaron.

{{< practicas "3.1" >}}

## 2. Cargar, actualizar y borrar con DML

El **{{< g "dml" "DML" >}}** manipula las filas:

```sql
INSERT INTO almacen.dim_estacion (estacion_id, nombre, barrio, capacidad)
VALUES (1, 'Plaza Mayor', 'Ruzafa', 20), (2, 'Calle del Río', 'Cabanyal', 15);   -- varias filas de una vez

UPDATE almacen.dim_estacion SET capacidad = 25 WHERE estacion_id = 1;
DELETE FROM almacen.dim_estacion WHERE activa = false;
```

En una carga repetida, lo normal es que algunas filas ya existan. Un **{{< g "upsert" "upsert" >}}** inserta las nuevas y actualiza las existentes en una sola sentencia:

```sql
INSERT INTO almacen.dim_estacion (estacion_id, nombre, barrio, capacidad)
VALUES (%s, %s, %s, %s)
ON CONFLICT (estacion_id) DO UPDATE
    SET nombre = EXCLUDED.nombre, barrio = EXCLUDED.barrio, capacidad = EXCLUDED.capacidad;
```

PostgreSQL también tiene `MERGE` (estándar SQL), que permite insertar, actualizar **y borrar** según coincida o no cada fila con un origen.

Desde Python, las cargas se hacen en **transacciones**: o se carga todo, o nada.

```python
with psycopg.connect(dsn) as con:                     # al salir sin error hace COMMIT; con excepción, ROLLBACK
    with con.cursor() as cur:
        cur.executemany(SQL_UPSERT, filas)            # psycopg 3 agrupa las filas en lotes
```

Con pandas, `df.to_sql("tabla", motor, schema="almacen", if_exists="append", index=False, method="multi", chunksize=5000)` crea y llena tablas en una línea; es cómodo para prototipos, pero no hace *upsert* y es más lento que la carga masiva del apartado 7.

> [!TIP]
> **Lánzalo dos veces.** Ejecuta tu carga dos veces seguidas y cuenta las filas. Si se han duplicado, aún no está lista.

{{< practicas "3.2" >}}

## 3. OLTP y OLAP

| | {{< g "oltp" "OLTP" >}} (el BOE dice «OLAT») | {{< g "olap" "OLAP" >}} |
|---|---|---|
| Para qué | operar: la app registra viajes y altas | analizar: informes, cuadros de mando, entrenamiento de modelos |
| Operaciones | muchas y pequeñas: insertar un viaje, leer un usuario | pocas y enormes: recorrer millones de filas y agregar |
| Modelo | **normalizado** (3FN): sin redundancia, muchas tablas pequeñas | **desnormalizado**: esquema en estrella, menos JOIN |
| Historia | estado actual | historia completa, también lo que cambió |
| Usuarios | la aplicación, miles a la vez | analistas, científicos de datos, procesos de entrenamiento |
| Ejemplos | PostgreSQL de la app, MySQL de una tienda | almacén en PostgreSQL, BigQuery, Snowflake, Redshift, DuckDB |

El **modelo de datos de destino se decide según el objetivo de uso**: si el destino es una tabla para entrenar un modelo, lo mejor suele ser una tabla ancha con una fila por ejemplo y una columna por variable; si es un almacén para muchos análisis, un esquema en estrella.

{{< ilustra id="ud07-oltp-olap" alt="OLTP: muchas operaciones pequeñas, como vender una entrada, tocan pocas filas enteras. OLAP: pocas preguntas grandes, como la recaudación por mes, recorren una columna de millones de filas." pie="Uno toca una fila; el otro recorre una columna entera." >}}

{{< practicas "3.3" >}}

## 4. El esquema en estrella

Un **{{< g "estrella" "esquema en estrella" >}}** (Ralph Kimball) tiene una **{{< g "hecho" "tabla de hechos" >}}** en el centro, con las medidas de cada suceso, y **{{< g "dimension" "dimensiones" >}}** alrededor, con el contexto para filtrar y agrupar:

{{< animacion titulo="El almacén de BiciTuria en estrella" alto="300" >}}
nodos:
  - {id: h, x: 320, y: 150, t: "hecho_viaje", sub: "minutos · km · 1 fila = 1 viaje", forma: caja, w: 210, h: 60, c: 1}
  - {id: df, x: 110, y: 60, t: "dim_fecha", sub: "día, mes, festivo", forma: caja, w: 150, h: 48, c: 3}
  - {id: dh, x: 110, y: 240, t: "dim_hora", sub: "hora, franja", forma: caja, w: 150, h: 48, c: 3}
  - {id: deo, x: 540, y: 60, t: "dim_estacion", sub: "origen", forma: caja, w: 150, h: 48, c: 3}
  - {id: ded, x: 540, y: 240, t: "dim_estacion", sub: "destino (mismo papel)", forma: caja, w: 170, h: 48, c: 3}
  - {id: du, x: 320, y: 260, t: "dim_usuario", sub: "tramo de edad, abono", forma: caja, w: 170, h: 48, c: 3}
  - {id: dt, x: 320, y: 45, t: "dim_tiempo_met", sub: "temperatura, lluvia", forma: caja, w: 170, h: 48, c: 3}
  - {id: m, x: 320, y: 295, t: "", forma: texto, w: 600, h: 16}
flechas:
  - {id: f1, de: h, a: df}
  - {id: f2, de: h, a: dh}
  - {id: f3, de: h, a: deo}
  - {id: f4, de: h, a: ded}
  - {id: f5, de: h, a: du}
  - {id: f6, de: h, a: dt}
pasos:
  - texto: "En el centro, la **tabla de hechos**: una fila por viaje con sus **medidas** numéricas (minutos, kilómetros) y las claves de sus dimensiones. Es la tabla enorme."
    mostrar: [h, m]
    cambiar: {m: "Granularidad: un viaje"}
  - texto: "Las **dimensiones de calendario**: `dim_fecha` (día de la semana, mes, festivo) y `dim_hora` (hora, franja). Permiten agrupar sin calcular fechas en cada consulta."
    mostrar: [df, dh, f1, f2]
    cambiar: {m: "Cuándo"}
  - texto: "La dimensión **estación** aparece dos veces, con dos papeles: origen y destino. Es la misma tabla, referenciada por dos claves."
    mostrar: [deo, ded, f3, f4]
    cambiar: {m: "Dónde"}
  - texto: "Quién y en qué condiciones: `dim_usuario` (solo lo necesario: tramo de edad y abono, nunca el nombre) y la meteorología de esa hora."
    mostrar: [du, dt, f5, f6]
    cambiar: {m: "Quién y con qué tiempo"}
  - texto: "Una pregunta como «viajes por barrio de origen y mes los días de lluvia» es **un JOIN del hecho con tres dimensiones** y un GROUP BY. Fácil de escribir y rápido de ejecutar."
    cambiar: {m: "Consultas simples y rápidas"}
    resaltar: [h, deo, df, dt]
{{< /animacion >}}

{{< ilustra id="ud03-estrella" alt="Esquema en estrella. En el centro, la tabla de hechos viajes, con números y claves. Alrededor, las dimensiones que los describen: fecha, estación, usuario y bici." pie="En el centro, lo que se mide; alrededor, por qué se agrupa." >}}

Decisiones de diseño:

- **Granularidad**: qué representa una fila de hechos. Un viaje (máximo detalle) o viajes por estación y hora (agregado, mucho más pequeño). Se decide primero y no se mezcla.
- **Claves subrogadas**: las dimensiones tienen su propia clave entera (`estacion_sk`) además de la del origen (`estacion_id`). Así el almacén no depende de cómo numere el sistema origen y puede guardar versiones.
- **Dimensión fecha**: una fila por día con todos sus atributos precalculados (festivo, laborable, estación del año). Se genera una vez con `generate_series`.
- **Cambios en las dimensiones**: si una estación cambia de capacidad, ¿se sobrescribe (tipo 1, se pierde la historia) o se añade una versión nueva con fechas de validez (tipo 2, se conserva)? Para analizar la demanda conviene el tipo 2.

{{< practicas "3.4" >}}

## 5. Consultar, transformar y cargar dentro de la base de datos

Cuando el origen y el destino están en la **misma base de datos** (por ejemplo, el esquema operacional `public` y el esquema `almacen`), no hace falta sacar los datos a Python: una sola sentencia consulta, transforma y carga. Es ELT puro y es lo más rápido posible:

```sql
INSERT INTO almacen.hecho_viaje (fecha_sk, hora_sk, origen_sk, destino_sk, usuario_sk, minutos, km)
SELECT f.fecha_sk, extract(hour FROM v.inicio)::int, eo.estacion_sk, ed.estacion_sk, u.usuario_sk,
       v.minutos, v.km
FROM public.viajes v
JOIN almacen.dim_fecha f     ON f.fecha = v.inicio::date
JOIN almacen.dim_estacion eo ON eo.estacion_id = v.origen
JOIN almacen.dim_estacion ed ON ed.estacion_id = v.destino
JOIN almacen.dim_usuario u   ON u.usuario_id = v.usuario
WHERE v.minutos BETWEEN 1 AND 300                 -- transformación: se descartan duraciones imposibles
ON CONFLICT DO NOTHING;
```

Otras formas de combinar consulta y carga:

| Sentencia | Qué hace |
|---|---|
| `CREATE TABLE … AS SELECT …` | crea una tabla nueva con el resultado de una consulta |
| `INSERT … SELECT …` | añade el resultado a una tabla existente |
| `CREATE VIEW` | guarda la consulta; se recalcula cada vez que se lee |
| `CREATE MATERIALIZED VIEW` + `REFRESH` | guarda el resultado; se recalcula cuando se pide (ideal para agregados del almacén) |

{{< ilustra id="ud03-etl-elt" alt="ETL transforma antes de cargar, fuera de la base. ELT carga los datos tal cual en una zona de paso y los transforma dentro, con SQL." pie="Cambia el orden de la T: fuera o dentro de la base." >}}

{{< practicas "3.5" >}}

## 6. Roles y permisos con DCL

El almacén reúne datos de toda la organización, así que hay que controlar **quién ve qué**. El **{{< g "dcl" "DCL" >}}** concede y retira permisos. El principio es el **mínimo privilegio**: cada rol, solo lo que necesita.

```sql
CREATE ROLE etl_carga LOGIN PASSWORD '…';           -- el proceso ETL: escribe en almacen
CREATE ROLE analista  NOLOGIN;                      -- un rol de grupo
CREATE ROLE ana LOGIN PASSWORD '…' IN ROLE analista;

GRANT USAGE ON SCHEMA almacen TO etl_carga, analista;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA almacen TO etl_carga;
GRANT SELECT ON almacen.hecho_viaje, almacen.dim_fecha, almacen.dim_estacion TO analista;
REVOKE ALL ON public.usuarios FROM analista;        -- los datos personales del operacional, ni verlos
```

Tres técnicas para la **confidencialidad**:

- **Vistas que ocultan columnas**: el analista lee `v_usuarios` (tramo de edad, abono) y no la tabla con el año de nacimiento y el código postal.
- **Permisos por columna**: `GRANT SELECT (usuario_sk, abono) ON almacen.dim_usuario TO analista;`
- **{{< g "rls" "Seguridad a nivel de fila" >}}**: cada persona solo ve las filas que le corresponden.

```sql
ALTER TABLE almacen.hecho_viaje ENABLE ROW LEVEL SECURITY;
CREATE POLICY solo_su_barrio ON almacen.hecho_viaje FOR SELECT TO responsable_barrio
    USING (origen_sk IN (SELECT estacion_sk FROM almacen.dim_estacion WHERE barrio = current_setting('app.barrio')));
```

{{< practicas "3.6" >}}

## 7. Carga masiva

Insertar fila a fila es lento: cada `INSERT` es un viaje de ida y vuelta al servidor. Para cargar mucho, cada gestor tiene su herramienta de **carga masiva**: en PostgreSQL, **{{< g "copy" "COPY" >}}**.

| Método | 90 000 viajes (orientativo en un portátil) |
|---|---|
| `INSERT` uno a uno con *commit* cada vez | minutos |
| `executemany` en una transacción | decenas de segundos |
| `to_sql(method="multi")` | segundos |
| `COPY` | alrededor de un segundo |

```sql
-- desde un fichero del servidor (o montado en el contenedor)
COPY viajes FROM '/datos/viajes.csv' WITH (FORMAT csv, HEADER true);
-- desde un fichero del cliente, con psql
\copy viajes FROM 'datos/viajes.csv' WITH (FORMAT csv, HEADER true)
```

Desde Python, psycopg 3 permite `COPY` desde un *DataFrame* o cualquier iterador sin pasar por un fichero:

```python
with con.cursor() as cur, cur.copy("COPY staging.viajes (id, usuario, origen, destino, inicio, minutos, km) FROM STDIN") as copia:
    for fila in df.itertuples(index=False):
        copia.write_row(fila)
```

Técnicas para cargas grandes:

- Cargar primero en una **tabla de preparación** (*staging*), sin restricciones ni índices, incluso `UNLOGGED` (no escribe en el registro de transacciones: más rápida, pero se vacía si el servidor se cae). Después, transformar e insertar en la tabla final con `INSERT … SELECT`.
- **Crear los índices después** de la carga, no antes.
- Usar `ANALYZE` al terminar para que el planificador conozca los datos nuevos.
- Hacer la carga **idempotente**: borrar e insertar la partición del día, o *upsert*, para que relanzarla no duplique.

{{< practicas "3.7" >}}

## Autoevaluación

{{< quiz >}}
- q: "¿Qué grupo de sentencias SQL crea tablas, índices y vistas?"
  options: ["DML", "DDL", "DCL", "DQL"]
  answer: 1
  explain: "DDL (Data Definition Language): CREATE, ALTER, DROP."
- q: "Una carga diaria se relanza tras un fallo. ¿Qué sentencia evita duplicar las estaciones que ya se habían cargado?"
  options: ["INSERT simple", "INSERT … ON CONFLICT DO UPDATE", "DELETE", "GRANT"]
  answer: 1
  explain: "El upsert inserta las nuevas y actualiza las existentes."
- q: "¿Qué modelo conviene para el almacén que usarán los analistas de BiciTuria?"
  options: ["Normalizado en 3FN como la app", "Esquema en estrella con hechos y dimensiones", "Una tabla por día", "Ficheros CSV sueltos"]
  answer: 1
  explain: "El esquema en estrella reduce los JOIN y facilita las consultas analíticas."
- q: "En el esquema en estrella, ¿dónde van los minutos y los kilómetros de cada viaje?"
  options: ["En dim_estacion", "En la tabla de hechos", "En dim_fecha", "En una vista"]
  answer: 1
  explain: "Las medidas numéricas de cada suceso están en la tabla de hechos."
- q: "Quieres que el rol analista no pueda ver el año de nacimiento ni el código postal. ¿Qué haces?"
  options: ["Confiar en que no los mire", "Darle acceso solo a una vista o a ciertas columnas y retirarle la tabla original", "Borrar las columnas del operacional", "Darle permiso de superusuario"]
  answer: 1
  explain: "Vistas y permisos por columna aplican el mínimo privilegio sin perder los datos."
- q: "¿Cuál es la forma más rápida de cargar 2 millones de filas en PostgreSQL?"
  options: ["INSERT fila a fila", "COPY en una tabla de preparación y crear los índices después", "UPDATE masivo", "Un trigger por fila"]
  answer: 1
  explain: "COPY envía los datos en bloque; sin índices durante la carga va aún más rápido."
{{< /quiz >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud03-cargar-sql/ud03-juego/): quiz, parejas y caza de errores.
