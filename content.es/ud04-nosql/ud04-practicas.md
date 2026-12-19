---
title: "UD04 · Prácticas"
weight: 2
bookToc: true
---

# UD04 · Prácticas

{{< ra "RA4:a,b,c,d" "RA5:a,b,c,d,e" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [4.1 Conectar y explorar MongoDB](#práctica-41--conectar-y-explorar-mongodb) | Guiada | ●○○ | 1,5 | RA4: a, b; RA5: a, b |
| [4.2 Consultas y proyecciones](#práctica-42--consultas-y-proyecciones) | Guiada | ●○○ | 1,5 | RA4: c |
| [4.3 Agregaciones en el origen](#práctica-43--agregaciones-en-el-origen) | Guiada | ●●○ | 2,5 | RA4: d |
| [4.4 Colecciones con validación e índices](#práctica-44--colecciones-con-validación-e-índices) | Guiada | ●●○ | 1,5 | RA5: c |
| [4.5 Carga masiva de avisos y lecturas](#práctica-45--carga-masiva-de-avisos-y-lecturas) | Guiada | ●●○ | 1,5 | RA5: d |
| [4.6 Seguridad en MongoDB y Redis](#práctica-46--seguridad-en-mongodb-y-redis) | Guiada | ●●○ | 1 | RA5: e |
| [4.7 El estado en tiempo real con Redis](#práctica-47--el-estado-en-tiempo-real-con-redis) | Guiada | ●●○ | 1 | RA5: a, d |
| [Tarea del proyecto · Los avisos en MongoDB](#tarea-del-proyecto--los-avisos-en-mongodb) | Proyecto | ●●○ | 0,5 | RA4: a, b, c, d; RA5: a, c, d, e |
| **Total** | | | **11 h** | |

---

## Práctica 4.1 · Conectar y explorar MongoDB

{{< practica num="4.1" tipo="Guiada" duracion="1,5 h" nivel="1" ra="RA4: a, b; RA5: a, b" teo="4.1 4.2" entorno="Python 3.12 · pymongo · MongoDB 8 · mongosh" entrega="src/bicituria/etl/mongo.py + docs/p4_1-mongo.md" >}}

{{< teoria "4.1" >}}

#### Objetivo

Configurar el acceso a MongoDB desde Python y desde la consola, y determinar la ubicación, el formato y la distribución de sus datos.

#### Desarrollo

{{% steps %}}

1. **Conector.** Escribe en `src/bicituria/etl/mongo.py` una función `conectar()` que lea las credenciales del `.env`, use `serverSelectionTimeoutMS` y lance un error claro si el servidor no responde.
2. **Consola.** Entra con `mongosh` en el contenedor y lista las bases y colecciones. Repite desde Python.
3. **Forma de los documentos.** Toma una muestra de 200 avisos con `aggregate([{"$sample": {"size": 200}}])` y cuenta cuántas veces aparece cada campo y con qué tipos. ¿Son todos iguales? ¿Qué tipo tiene `fecha`?
4. **Tamaño y distribución.** Obtén el tamaño de la colección con `collStats` y comprueba con `hello` si el servidor es independiente, forma parte de un conjunto de réplicas o es un enrutador de un clúster fragmentado.
5. **En la nube (opcional).** Crea un clúster gratuito en MongoDB Atlas, carga 100 avisos y conéctate con la cadena `mongodb+srv://…`. Anota las diferencias (red, usuario, TLS).
6. **Ficha** de la fuente en `docs/p4_1-mongo.md`.

{{% /steps %}}

#### Lista de comprobación

- [ ] Conector con credenciales en el entorno y control de errores.
- [ ] Inventario de campos y tipos a partir de una muestra.
- [ ] Tamaño y topología del servidor.
- [ ] Ficha de la fuente.

---

## Práctica 4.2 · Consultas y proyecciones

{{< practica num="4.2" tipo="Guiada" duracion="1,5 h" nivel="1" ra="RA4: c" teo="4.3" entorno="Python 3.12 · pymongo · MongoDB 8" entrega="cuadernos/p4_2-consultas.ipynb" >}}

{{< teoria "4.2" >}}

#### Objetivo

Acceder a los datos de una base documental con su lenguaje de consulta y su API.

#### Desarrollo

{{% steps %}}

1. **Fechas de verdad.** Los avisos importados con `mongoimport` tienen la fecha como texto. Conviértela a tipo fecha con `update_many` y una canalización de actualización (`[{"$set": {"fecha": {"$toDate": "$fecha"}}}]`).
2. **Consultas.** Escribe en pymongo y en `mongosh`: (a) avisos de la estación 12; (b) avisos de frenos de los últimos tres meses del año; (c) avisos sin categoría; (d) avisos que contienen «urgente» sin distinguir mayúsculas; (e) los 10 avisos más recientes del canal redes con solo la fecha y el texto.
3. **Equivalencias.** Para cada consulta, escribe al lado su equivalente SQL.
4. **Documentos anidados.** Añade a 20 avisos un subdocumento `respuesta: {taller: …, fecha: …, resuelto: true/false}` y un array `comentarios`. Consulta los resueltos por el taller Norte y los que tienen más de un comentario.
5. **A DataFrame.** Convierte el resultado de (b) en un *DataFrame* con `pd.DataFrame(list(cursor))` y compáralo con hacer la consulta sin filtro y filtrar en pandas.

{{% /steps %}}

#### Lista de comprobación

- [ ] Fechas convertidas a tipo fecha.
- [ ] Cinco consultas en pymongo y mongosh con su equivalente SQL.
- [ ] Consultas sobre campos anidados y arrays.
- [ ] Comparación de filtrar en origen o en pandas.

---

## Práctica 4.3 · Agregaciones en el origen

{{< practica num="4.3" tipo="Guiada" duracion="2,5 h" nivel="2" ra="RA4: d" teo="4.4" entorno="Python 3.12 · pymongo · MongoDB 8 · MongoDB Compass (opcional)" entrega="src/bicituria/etl/agregaciones.py" >}}

{{< teoria "4.3" >}}

#### Objetivo

Aplicar transformaciones y filtros en el origen con la canalización de agregación: proyecciones, selecciones, agregaciones y ordenaciones.

#### Desarrollo

Programa una función por canalización. Cada una con un comentario de lo que resuelve:

{{% steps %}}

1. Número de avisos por categoría y canal, ordenado.
2. Avisos por mes y categoría (`$dateTrunc` o `$month`), solo de las categorías conocidas.
3. Las 10 estaciones con más avisos de frenos, con la fecha del primero y del último.
4. Longitud media del texto por canal (`$strLenCP`) y porcentaje de avisos en mayúsculas.
5. Carga las estaciones en una colección `estaciones` y une los avisos con su barrio usando `$lookup`. Avisos por barrio.
6. Avisos por franjas de hora (`$bucket` con límites 0, 7, 10, 14, 17, 21, 24).
7. Con `$facet`, en una sola consulta: totales por canal, totales por categoría y los 5 avisos más recientes.
8. Guarda el resultado del paso 5 en una colección nueva con `$merge`.
9. Con `explain()`, comprueba si la canalización 3 usa algún índice. Crea el índice adecuado y vuelve a mirarlo.

{{% /steps %}}

#### Lista de comprobación

- [ ] Nueve canalizaciones que funcionan, comentadas.
- [ ] Uso de $lookup, $bucket, $facet y $merge.
- [ ] Plan de ejecución antes y después del índice.

---

## Práctica 4.4 · Colecciones con validación e índices

{{< practica num="4.4" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA5: c" teo="4.5" entorno="Python 3.12 · pymongo · MongoDB 8" entrega="src/bicituria/etl/mongo_esquema.py" >}}

{{< teoria "4.4" >}}

#### Objetivo

Usar métodos de definición de datos para crear estructuras de almacenamiento en una base NoSQL.

#### Desarrollo

{{% steps %}}

1. **Esquema.** Crea con `create_collection` una colección `avisos_v2` con un validador `$jsonSchema`: campos obligatorios, tipos, valores permitidos del canal y longitud máxima del texto.
2. **Prueba** a insertar tres documentos válidos y tres que incumplan cada una de las reglas. Anota los mensajes de error. Cambia a `validationAction="warn"` y repite.
3. **Índices.** Crea un índice compuesto (estación, fecha), un índice de texto en español sobre el texto y un índice único sobre el identificador original. Comprueba con `list_indexes()`.
4. **Búsqueda de texto.** Busca avisos con `{"$text": {"$search": "freno roto"}}` y ordénalos por relevancia (`{"$meta": "textScore"}`).
5. **Series temporales.** Crea una colección de series temporales `lecturas` para los sensores, con `estacion` como metadato y granularidad horaria.
6. **Script idempotente.** Haz que `mongo_esquema.py` cree todo solo si no existe y se pueda ejecutar varias veces.

{{% /steps %}}

#### Lista de comprobación

- [ ] Colección con validación probada con casos buenos y malos.
- [ ] Índices compuesto, de texto y único.
- [ ] Búsqueda de texto con relevancia.
- [ ] Colección de series temporales.
- [ ] Script idempotente.

---

## Práctica 4.5 · Carga masiva de avisos y lecturas

{{< practica num="4.5" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA5: d" teo="4.6" entorno="Python 3.12 · pymongo · MongoDB 8" entrega="cuadernos/p4_5-carga.ipynb" >}}

{{< teoria "4.5" >}}

#### Objetivo

Usar métodos ordinarios y masivos para la carga, actualización y borrado de datos en una base NoSQL.

#### Desarrollo

{{% steps %}}

1. **Ordinaria frente a masiva.** Carga los avisos en `avisos_v2` de tres formas: `insert_one` en un bucle, `insert_many` y `mongoimport`. Mide los tiempos.
2. **Validación en carga masiva.** Los avisos sucios (texto vacío) no pasan la validación. Haz que `insert_many(ordered=False)` cargue el resto y guarda los rechazados en un fichero con su motivo (captura `BulkWriteError`).
3. **Repetible.** Reescribe la carga con `bulk_write` y `UpdateOne(..., upsert=True)` por identificador. Ejecútala dos veces y comprueba que no hay duplicados.
4. **Actualizar.** Con `update_many`: pasa a minúsculas los textos en mayúsculas (con una canalización de actualización), añade `revisado: false` a todos y marca como `prioridad: "alta"` los que contienen «urgente».
5. **Borrar.** Borra los avisos de prueba de la práctica 4.4 con `delete_many` y comprueba el recuento.
6. **Lecturas.** Carga `ocupacion.jsonl` en la colección de series temporales en lotes de 10 000 documentos y compara el espacio que ocupa (`collStats`) con una colección normal con los mismos datos.

{{% /steps %}}

#### Lista de comprobación

- [ ] Tres métodos de carga medidos.
- [ ] Rechazos capturados y guardados.
- [ ] Carga idempotente con bulk_write.
- [ ] Actualizaciones y borrados masivos.
- [ ] Comparación de espacio de la colección de series temporales.

---

## Práctica 4.6 · Seguridad en MongoDB y Redis

{{< practica num="4.6" tipo="Guiada" duracion="1 h" nivel="2" ra="RA5: e" teo="4.7" entorno="MongoDB 8 · Redis 8 · Python 3.12" entrega="docs/p4_6-seguridad.md + scripts" >}}

{{< teoria "4.6" >}}

#### Objetivo

Usar los métodos de seguridad de las bases NoSQL relativos a la confidencialidad de la información.

#### Desarrollo

{{% steps %}}

1. **Usuarios de MongoDB.** Crea `etl_avisos` (lectura y escritura en `bicituria`) y `analista` (solo lectura). Comprueba que el analista no puede insertar ni borrar.
2. **Rol a medida.** Crea un rol que solo permita `find` sobre la colección `avisos_v2` y una vista (`create_collection(..., viewOn=..., pipeline=...)`) que oculte el texto completo y muestre solo la categoría, la fecha y la estación. Asígnalo a un usuario `panel`.
3. **Datos sensibles.** Escribe un aviso con un número de teléfono. Antes de cargar, enmascáralo con una expresión regular (`6XX XXX X12`). Explica por qué es mejor no guardarlo que protegerlo.
4. **Redis con ACL.** Crea un usuario de Redis que solo pueda leer y escribir claves `estacion:*` y comprueba que no puede ejecutar `FLUSHALL` ni `KEYS *`.
5. **Red.** Comprueba con `docker compose port` que los servicios solo escuchan en `127.0.0.1`. Explica qué cambiarías para un servidor real (TLS, `bindIp`, cortafuegos).
6. **Informe** con una tabla de medidas aplicadas, cómo se ha comprobado y qué riesgo cubre cada una.

{{% /steps %}}

#### Lista de comprobación

- [ ] Usuarios y rol a medida en MongoDB, probados.
- [ ] Vista que oculta información.
- [ ] Enmascarado de datos sensibles.
- [ ] Usuario de Redis con ACL restringida.
- [ ] Informe de medidas.

---

## Práctica 4.7 · El estado en tiempo real con Redis

{{< practica num="4.7" tipo="Guiada" duracion="1 h" nivel="2" ra="RA5: a, d" teo="4.8" entorno="Python 3.12 · redis-py · Redis 8" entrega="src/bicituria/etl/estado_redis.py" >}}

{{< teoria "4.7" >}}

#### Objetivo

Configurar un conector a una base clave-valor y cargar en ella datos de forma ordinaria y masiva.

#### Desarrollo

{{% steps %}}

1. **Conecta** con `redis-py` leyendo la contraseña del entorno.
2. **Estado.** Para la última lectura de cada una de las 10 estaciones con sensor, guarda un hash `estacion:<id>` con bicis, anclajes y hora, con caducidad de una hora.
3. **Masiva.** Simula un día completo: recorre las lecturas hora a hora y actualiza los hashes con un `pipeline`. Compara el tiempo con y sin pipeline.
4. **Ranking.** Mantén un conjunto ordenado `ranking:vacias` con cuántas horas ha estado vacía cada estación y muestra las 3 peores.
5. **Lectura desde la app.** Escribe una función `bicis_libres(id)` que lea de Redis y, si la clave ha caducado, devuelva `None`. ¿Qué haría la app en ese caso?

{{% /steps %}}

#### Lista de comprobación

- [ ] Hashes con caducidad.
- [ ] Carga masiva con pipeline medida.
- [ ] Ranking con conjunto ordenado.
- [ ] Función de lectura con tratamiento de claves caducadas.

---

## Tarea del proyecto · Los avisos en MongoDB

{{< practica etiqueta="Proyecto" num="UD04" tipo="Proyecto" duracion="0,5 h" nivel="2" ra="RA4: a, b, c, d; RA5: a, c, d, e" teo="4.5 4.6" entorno="Python 3.12 · pymongo" entrega="src/bicituria/etl/avisos.py" >}}

{{< teoria "4.P" >}}

Reúne en `src/bicituria/etl/avisos.py` el flujo completo de los avisos: crear la colección con validación e índices si no existe, cargar de forma repetible desde `incidencias.csv` (con fechas convertidas, textos normalizados, teléfonos enmascarados y rechazos registrados), y extraer hacia el almacén relacional los avisos agregados por estación, día y categoría con una canalización de agregación. Documenta en el `README.md` los usuarios y permisos que usa.
