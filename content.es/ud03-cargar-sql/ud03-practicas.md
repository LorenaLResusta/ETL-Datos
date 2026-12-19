---
title: "UD03 · Prácticas"
weight: 2
bookToc: true
---

# UD03 · Prácticas

{{< ra "RA3:a,b,c,d,e,f" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [3.1 Diseñar el almacén de BiciTuria](#práctica-31--diseñar-el-almacén-de-bicituria) | Guiada | ●●○ | 1,5 | RA3: c |
| [3.2 Crear el almacén con DDL de tres maneras](#práctica-32--crear-el-almacén-con-ddl-de-tres-maneras) | Guiada | ●●○ | 2 | RA3: a |
| [3.3 Cargar las dimensiones con DML](#práctica-33--cargar-las-dimensiones-con-dml) | Guiada | ●●○ | 1,5 | RA3: b |
| [3.4 Transformar y cargar dentro de la base de datos](#práctica-34--transformar-y-cargar-dentro-de-la-base-de-datos) | Guiada | ●●○ | 1,5 | RA3: d |
| [3.5 Carga masiva contra reloj](#práctica-35--carga-masiva-contra-reloj) | Guiada | ●●○ | 1,5 | RA3: f |
| [3.6 Roles y permisos del almacén](#práctica-36--roles-y-permisos-del-almacén) | Guiada | ●●○ | 1,5 | RA3: e |
| [Tarea del proyecto · El almacén en estrella](#tarea-del-proyecto--el-almacén-en-estrella) | Proyecto | ●●○ | 0,5 | RA3: a, b, c, d, e, f |
| **Total** | | | **10 h** | |

---

## Práctica 3.1 · Diseñar el almacén de BiciTuria

{{< practica num="3.1" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA3: c" teo="3.3 3.4" entorno="Mermaid · papel" entrega="docs/p3_1-modelo.md" >}}

{{< teoria "3.1" >}}

#### Objetivo

Describir el modelo de datos de destino en función de su uso, diferenciando una base OLTP de un almacén OLAP, y diseñar un esquema en estrella.

#### Desarrollo

{{% steps %}}

1. **Preguntas de negocio.** Escribe diez preguntas que el equipo de BiciTuria querrá responder con el almacén (por ejemplo, «viajes por barrio y mes los días de lluvia» o «duración media por tramo de edad y tipo de abono»).
2. **Comparación.** Dibuja con Mermaid (`erDiagram`) el modelo normalizado de la base operacional y explica, con una de las preguntas, cuántos JOIN harían falta en él.
3. **Granularidad.** Decide la granularidad de la tabla de hechos principal y justifícala. Diseña además una segunda tabla de hechos agregada (por estación y hora) y explica para qué la usarías.
4. **Dimensiones.** Diseña las dimensiones con sus atributos: fecha, hora, estación (con dos papeles), usuario (sin datos que identifiquen) y meteorología. Indica en cada una la clave subrogada y la clave del origen.
5. **Cambios.** Decide para cada dimensión si los cambios se tratan como tipo 1 o tipo 2 y por qué.
6. **Comprueba** que las diez preguntas se responden con tu modelo: para tres de ellas escribe ya la consulta.

{{% /steps %}}

#### Lista de comprobación

- [ ] Diez preguntas de negocio.
- [ ] Modelo OLTP y modelo en estrella dibujados.
- [ ] Granularidad justificada y tabla agregada.
- [ ] Dimensiones con claves y tratamiento de cambios.
- [ ] Tres consultas de comprobación.

---

## Práctica 3.2 · Crear el almacén con DDL de tres maneras

{{< practica num="3.2" tipo="Guiada" duracion="2 h" nivel="2" ra="RA3: a" teo="3.1" entorno="PostgreSQL 17 · psql · Adminer · SQLAlchemy" entrega="sql/almacen.sql + src/bicituria/etl/esquema.py" >}}

{{< teoria "3.2" >}}

#### Objetivo

Crear con DDL las estructuras del almacén, sus relaciones e índices, con instrucciones ad hoc, desde Python y con una herramienta gráfica.

#### Desarrollo

{{% steps %}}

1. **Fichero ad hoc.** Escribe `sql/almacen.sql` con el esquema `almacen`, las dimensiones y la tabla de hechos de tu diseño: tipos adecuados, claves primarias, claves ajenas, `NOT NULL` y `CHECK`. Hazlo idempotente y ejecútalo dos veces seguidas con `psql -f` sin errores.
2. **Dimensión fecha.** Rellena `dim_fecha` para 2026 con una sola sentencia `INSERT … SELECT` sobre `generate_series`, calculando día de la semana, mes, trimestre, fin de semana y festivo (marca a mano los festivos de tu localidad).
3. **Índices.** Crea índices en las claves ajenas de la tabla de hechos. Justifica cada uno con la consulta que acelera.
4. **Embebido.** Define en `src/bicituria/etl/esquema.py` las tablas de preparación (`staging.viajes`, `staging.avisos`) con `sqlalchemy.Table` y créalas con `metadata.create_all(motor)`.
5. **Gráfico.** Crea con Adminer una vista `almacen.v_viajes_completos` que una hechos y dimensiones. Exporta su DDL y añádelo a `almacen.sql`.
6. **Modificar.** Añade con `ALTER TABLE` una columna `es_ida_y_vuelta` a la tabla de hechos con valor por defecto, y una restricción `CHECK (minutos > 0)`.

{{% /steps %}}

#### Lista de comprobación

- [ ] DDL idempotente con claves y restricciones.
- [ ] Dimensión fecha generada con SQL.
- [ ] Índices justificados.
- [ ] Tablas de preparación creadas desde Python.
- [ ] Vista creada con herramienta gráfica e incorporada al fichero.

---

## Práctica 3.3 · Cargar las dimensiones con DML

{{< practica num="3.3" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA3: b" teo="3.2" entorno="Python 3.12 · psycopg · PostgreSQL 17" entrega="src/bicituria/etl/dimensiones.py" >}}

{{< teoria "3.3" >}}

#### Objetivo

Usar DML para cargar, actualizar y borrar datos de forma repetible, con instrucciones ad hoc, embebidas y herramientas gráficas.

#### Desarrollo

{{% steps %}}

1. **Ad hoc.** Inserta a mano tres estaciones con un `INSERT` de varias filas. Actualiza la capacidad de una y borra otra. Comprueba el resultado.
2. **Upsert embebido.** Programa `cargar_estaciones()` que lea las estaciones de la base operacional y las cargue en `dim_estacion` con `INSERT … ON CONFLICT DO UPDATE`. Ejecútala dos veces: la segunda no debe duplicar nada.
3. **Cambio de tipo 2.** Cambia en el operacional la capacidad de una estación. Programa la carga de forma que en `dim_estacion` se cierre la versión anterior (`valido_hasta = hoy`) y se inserte una nueva. Comprueba con una consulta que hay dos versiones.
4. **Usuarios minimizados.** Carga `dim_usuario` transformando por el camino: tramo de edad en lugar de año de nacimiento, tipo de abono y zona (centro o periferia) en lugar de código postal.
5. **MERGE.** Reescribe la carga de estaciones con `MERGE` de forma que también **borre** (o marque como inactivas) las estaciones que ya no existen en el origen.
6. **Gráfico.** Corrige a mano con Adminer el nombre de una estación con una errata. ¿Qué pasará en la siguiente carga? ¿Dónde debería corregirse?

{{% /steps %}}

#### Lista de comprobación

- [ ] INSERT, UPDATE y DELETE ad hoc.
- [ ] Upsert repetible desde Python.
- [ ] Versionado de tipo 2 funcionando.
- [ ] Dimensión de usuarios sin datos identificativos.
- [ ] MERGE con altas, cambios y bajas.

---

## Práctica 3.4 · Transformar y cargar dentro de la base de datos

{{< practica num="3.4" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA3: d" teo="3.5" entorno="PostgreSQL 17" entrega="sql/p3_4-elt.sql" >}}

{{< teoria "3.4" >}}

#### Objetivo

Combinar en una misma base de datos consulta, transformación y carga, sin sacar los datos a un programa externo.

#### Desarrollo

{{% steps %}}

1. **Hechos.** Carga `hecho_viaje` desde `public.viajes` con un solo `INSERT … SELECT` que una con las dimensiones y descarte los viajes de duración imposible. Mide el tiempo con `\timing`.
2. **Comprueba** que el número de filas cargadas más las descartadas coincide con el origen. Guarda las descartadas en `almacen.rechazos` con el motivo, con otro `INSERT … SELECT`.
3. **Agregado.** Crea con `CREATE TABLE … AS SELECT` la tabla de hechos agregada por estación y hora.
4. **Vista materializada.** Crea `almacen.mv_viajes_barrio_mes` y refréscala. Compara el tiempo de consultarla con el de calcularla.
5. **Comparación.** Haz la misma carga de hechos extrayendo a Python, transformando con pandas y cargando con `to_sql`. ¿Cuánto tarda cada una? ¿Cuándo tendría sentido la vía de Python?

{{% /steps %}}

#### Lista de comprobación

- [ ] Carga de hechos con INSERT … SELECT.
- [ ] Cuadre de filas y tabla de rechazos.
- [ ] Tabla agregada y vista materializada.
- [ ] Comparación de tiempos con la vía de Python.

---

## Práctica 3.5 · Carga masiva contra reloj

{{< practica num="3.5" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA3: f" teo="3.7" entorno="Python 3.12 · psycopg · PostgreSQL 17" entrega="cuadernos/p3_5-carga-masiva.ipynb" >}}

{{< teoria "3.5" >}}

#### Objetivo

Usar las herramientas de carga masiva del gestor desde ficheros planos y otras fuentes externas, y medir su ventaja.

#### Desarrollo

{{% steps %}}

1. **Datos grandes.** Genera 500 000 viajes con `python3 bicituria.py --viajes 500000 --salida grande`.
2. **Cuatro métodos.** Carga `viajes.csv` en `staging.viajes` (vaciándola antes con `TRUNCATE`) con: (a) `INSERT` uno a uno con *commit* en cada fila (para solo 5 000 filas y extrapola), (b) `executemany` en una transacción, (c) `to_sql(method="multi")`, (d) `\copy`, y (e) `cur.copy()` de psycopg desde el *DataFrame*. Mide cada uno.
3. **UNLOGGED e índices.** Repite (d) con la tabla `UNLOGGED` y sin índices, y crea después los índices. Compara con cargar en una tabla con índices.
4. **Errores en la carga masiva.** Los datos sucios tienen filas con fechas en otro formato. ¿Qué hace `COPY` al encontrar una? Carga todo como texto en una tabla de preparación y convierte después con `INSERT … SELECT` y `CASE`.
5. **Tabla de resultados** con método, filas por segundo y observaciones.

{{% /steps %}}

#### Lista de comprobación

- [ ] Cinco métodos medidos con los mismos datos.
- [ ] Efecto de UNLOGGED y de los índices.
- [ ] Estrategia para filas con errores.
- [ ] Tabla de resultados con conclusiones.

---

## Práctica 3.6 · Roles y permisos del almacén

{{< practica num="3.6" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA3: e" teo="3.6" entorno="PostgreSQL 17 · psql" entrega="sql/p3_6-permisos.sql" >}}

{{< teoria "3.6" >}}

#### Objetivo

Configurar con DCL roles y permisos que garanticen la confidencialidad de la información en el acceso y la manipulación de los datos.

#### Desarrollo

{{% steps %}}

1. **Roles.** Crea los roles `etl_carga` (escribe en `almacen` y `staging`), `analista` (solo lee `almacen`), `ciencia_datos` (lee `almacen` y las vistas de entrenamiento) y `responsable_barrio` (solo ve su barrio). Crea un usuario de cada tipo.
2. **Permisos.** Concede con `GRANT` lo mínimo a cada uno. Comprueba con `SET ROLE` que cada usuario puede hacer lo que debe y **no puede** hacer lo demás: intenta leer `public.usuarios` como analista y borrar hechos como ciencia de datos.
3. **Columnas.** Haz que `analista` vea de `dim_usuario` solo la clave, el tramo de edad y el abono.
4. **Filas.** Activa la seguridad a nivel de fila en la tabla de hechos para `responsable_barrio`, de forma que solo vea los viajes que salen de su barrio.
5. **Privilegios por defecto.** Usa `ALTER DEFAULT PRIVILEGES` para que las tablas que cree en el futuro `etl_carga` sean legibles por `analista`.
6. **Auditoría.** Consulta `information_schema.role_table_grants` para listar quién puede hacer qué y documenta la matriz de permisos.

{{% /steps %}}

#### Lista de comprobación

- [ ] Cuatro roles con usuarios.
- [ ] Pruebas positivas y negativas con SET ROLE.
- [ ] Permisos por columna y seguridad por filas.
- [ ] Privilegios por defecto.
- [ ] Matriz de permisos documentada.

---

## Tarea del proyecto · El almacén en estrella

{{< practica etiqueta="Proyecto" num="UD03" tipo="Proyecto" duracion="0,5 h" nivel="2" ra="RA3: a, b, c, d, e, f" teo="3.4 3.7" entorno="PostgreSQL 17 · Python 3.12" entrega="sql/almacen.sql + src/bicituria/etl/cargar.py" >}}

{{< teoria "3.P" >}}

Deja en el repositorio el almacén completo: `sql/almacen.sql` (estructuras, índices, vistas y permisos) y `src/bicituria/etl/cargar.py` con una función por tabla que cargue de forma repetible (masiva a *staging* y después `INSERT … SELECT` o *upsert*). Añade al `README.md` el diagrama de la estrella y tres consultas de ejemplo que respondan preguntas de negocio.
