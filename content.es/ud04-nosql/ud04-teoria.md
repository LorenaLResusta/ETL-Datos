---
title: "UD04 · Teoría"
weight: 1
bookToc: true
---

# UD04 · Bases de datos NoSQL: extraer y cargar

## Resumen del tema

Hay datos que encajan mal en tablas: avisos con campos que cambian, lecturas de sensores a millones, el estado en tiempo real de cada estación. Para ellos existen las bases de datos **{{< g "nosql" "NoSQL" >}}**. En esta unidad trabajas con las dos más usadas: **MongoDB**, documental, y **Redis**, clave-valor. Aprendes a conectarte, a consultar y agregar en el origen con sus propios lenguajes, a definir estructuras con validación e índices, a cargar de forma ordinaria y masiva y a protegerlas.

{{< ra "RA4:a,b,c,d" "RA5:a,b,c,d,e" >}}

> [!TIP]
> **Desde cero.** Una tabla es como un formulario de papel: todas las fichas tienen las mismas casillas. Un **documento** es como una carpeta: cada aviso puede llevar dentro lo que haga falta (una foto, tres comentarios, la respuesta del taller) sin tener que añadir casillas a todos los demás.

### Objetivos de aprendizaje

- Configurar conectores para MongoDB y Redis y determinar la ubicación de los datos.
- Consultar documentos con filtros, proyecciones y ordenaciones.
- Transformar y resumir en el origen con canalizaciones de agregación.
- Crear colecciones con validación de esquema e índices.
- Cargar, actualizar y borrar documentos de forma ordinaria y masiva.
- Aplicar las medidas de seguridad propias de las bases NoSQL.
- Usar Redis para datos clave-valor en tiempo real.

---

## 1. Qué base NoSQL para qué dato

En la [UD01](/ud01-fuentes-de-datos/) viste las cuatro familias NoSQL. En BiciTuria tienen sitio dos:

| Dato | Por qué no encaja bien en una tabla | Base elegida |
|---|---|---|
| Avisos de avería | campos variables (foto, respuesta del taller, comentarios), texto libre, crecen con el tiempo | **MongoDB** (documentos) |
| Lecturas de sensores | millones de filas, consultas por rango de tiempo | **MongoDB** con colección de series temporales |
| Bicis libres ahora en cada estación | se lee y escribe miles de veces por segundo, solo importa el valor actual | **Redis** (clave-valor en memoria) |

Las bases NoSQL distribuidas tienen que elegir qué sacrificar cuando la red falla. El **teorema CAP** dice que un sistema distribuido no puede garantizar a la vez consistencia (todos ven el mismo dato), disponibilidad (siempre responde) y tolerancia a particiones de red: ante un corte, hay que elegir entre las dos primeras. MongoDB, por defecto, prima la consistencia; otras, como Cassandra, la disponibilidad.

{{< practicas "4.1" >}}

## 2. Conectarse y localizar los datos

MongoDB organiza los datos en **bases de datos**, que contienen **colecciones**, que contienen **{{< g "documento" "documentos" >}}** guardados en {{< g "bson" "BSON" >}}. El conector oficial de Python es **pymongo**:

```python
import os
from pymongo import MongoClient
from dotenv import load_dotenv
load_dotenv()

cliente = MongoClient(f"mongodb://{os.environ['MONGO_USER']}:{os.environ['MONGO_PASSWORD']}@localhost:27017/?authSource=admin",
                      serverSelectionTimeoutMS=3000)
db = cliente["bicituria"]
avisos = db["avisos"]
print(cliente.server_info()["version"], db.list_collection_names())
```

Para **determinar la ubicación, el formato y la distribución** de los datos en MongoDB:

| Pregunta | Cómo |
|---|---|
| ¿Qué bases y colecciones hay? | `cliente.list_database_names()`, `db.list_collection_names()` |
| ¿Qué forma tienen los documentos? | `avisos.find_one()`; no hay esquema fijo, así que conviene muestrear varios |
| ¿Cuánto ocupa? | `db.command("collStats", "avisos")` |
| ¿Es un servidor suelto, un conjunto de réplicas o un clúster fragmentado? | `cliente.admin.command("hello")` muestra si hay réplicas (`setName`) o si es un enrutador `mongos` de un clúster con fragmentos (*sharding*) |
| ¿En local o en la nube? | la cadena de conexión: `mongodb+srv://…` suele indicar un servicio gestionado como MongoDB Atlas |

En un **conjunto de réplicas**, las extracciones pesadas se dirigen a los secundarios con `readPreference=secondaryPreferred` para no cargar el primario.

{{< practicas "4.2" >}}

## 3. Consultar documentos

El lenguaje de consulta de MongoDB usa **documentos como filtros**. La equivalencia con SQL ayuda:

| SQL | MongoDB (pymongo) |
|---|---|
| `SELECT * FROM avisos WHERE canal = 'app'` | `avisos.find({"canal": "app"})` |
| `… WHERE estacion > 30 AND categoria = 'frenos'` | `find({"estacion": {"$gt": 30}, "categoria": "frenos"})` |
| `… WHERE canal IN ('web', 'redes')` | `find({"canal": {"$in": ["web", "redes"]}})` |
| `… WHERE texto LIKE '%freno%'` | `find({"texto": {"$regex": "freno", "$options": "i"}})` |
| `SELECT fecha, texto` (proyección) | `find({}, {"fecha": 1, "texto": 1, "_id": 0})` |
| `ORDER BY fecha DESC LIMIT 10` | `find().sort("fecha", -1).limit(10)` |
| `SELECT count(*) …` | `count_documents({...})` |

Los documentos pueden anidarse; se accede a los campos interiores con la notación de punto:

```python
avisos.find({"respuesta.taller": "Norte", "comentarios.0": {"$exists": True}})   # con respuesta del taller Norte y al menos un comentario
```

{{< practicas "4.3" >}}

## 4. Transformar en el origen: la canalización de agregación

Para filtrar, transformar y resumir **dentro** de MongoDB se usa la **{{< g "agregacion_mongo" "canalización de agregación" >}}** (*aggregation pipeline*): una lista de etapas por las que pasan los documentos, una tras otra.

{{< animacion titulo="Una canalización de agregación paso a paso" alto="270" >}}
nodos:
  - {id: c, x: 70, y: 110, t: "avisos", sub: "2 500 documentos", forma: cilindro, w: 110, h: 70, c: 1}
  - {id: s1, x: 210, y: 110, t: "$match", sub: "canal = app", forma: caja, w: 100, h: 54, c: 3}
  - {id: s2, x: 330, y: 110, t: "$group", sub: "por categoría", forma: caja, w: 100, h: 54, c: 3}
  - {id: s3, x: 450, y: 110, t: "$sort", sub: "más avisos primero", forma: caja, w: 110, h: 54, c: 3}
  - {id: r, x: 580, y: 110, t: "Resultado", sub: "6 documentos", forma: caja, w: 100, h: 54, c: 2}
  - {id: m, x: 320, y: 230, t: "", forma: texto, w: 600, h: 20}
flechas:
  - {id: f1, de: c, a: s1}
  - {id: f2, de: s1, a: s2}
  - {id: f3, de: s2, a: s3}
  - {id: f4, de: s3, a: r}
pasos:
  - texto: "Queremos saber **cuántos avisos de la app hay de cada categoría**, de más a menos. Empezamos con toda la colección."
    mostrar: [c, m]
    cambiar: {m: "2 500 documentos"}
  - texto: "**$match** filtra como un WHERE: solo pasan los avisos del canal app. Va primero para que las demás etapas trabajen con menos documentos y pueda usar índices."
    mostrar: [s1, f1]
    cambiar: {m: "Tras $match: unos 1 400"}
    viaje: [{de: c, a: s1, t: "todos", c: 1}]
  - texto: "**$group** agrupa como un GROUP BY: un documento por categoría con `{$sum: 1}` para contar."
    mostrar: [s2, f2]
    cambiar: {m: "Tras $group: 7 (6 categorías y las vacías)"}
    viaje: [{de: s1, a: s2, t: "1 400", c: 3}]
  - texto: "**$sort** ordena por el total descendente. Podríamos añadir **$project** para renombrar campos o **$limit** para quedarnos con los primeros."
    mostrar: [s3, f3]
    cambiar: {m: "Tras $sort: ordenados"}
    viaje: [{de: s2, a: s3, t: "7", c: 3}]
  - texto: "Solo los resultados salen de la base de datos. Todo el trabajo se ha hecho **en el origen**."
    mostrar: [r, f4]
    cambiar: {m: "Al cliente llegan solo los totales"}
    viaje: [{de: s3, a: r, t: "totales", c: 2}]
{{< /animacion >}}

```python
resultado = avisos.aggregate([
    {"$match": {"canal": "app"}},
    {"$group": {"_id": "$categoria", "total": {"$sum": 1}, "ultima": {"$max": "$fecha"}}},
    {"$sort": {"total": -1}},
    {"$project": {"_id": 0, "categoria": "$_id", "total": 1, "ultima": 1}},
])
```

Etapas más usadas:

| Etapa | Equivalente SQL | Para qué |
|---|---|---|
| `$match` | `WHERE` | filtrar (selección) |
| `$project`, `$set` | `SELECT` con expresiones | elegir y calcular campos (proyección) |
| `$group` | `GROUP BY` | agregar |
| `$sort`, `$limit` | `ORDER BY`, `LIMIT` | ordenar y recortar |
| `$unwind` | — | convertir un array en un documento por elemento |
| `$lookup` | `LEFT JOIN` | traer documentos de otra colección |
| `$bucket`, `$facet` | `CASE` + `GROUP BY` | agrupar por rangos, varias agregaciones a la vez |
| `$out`, `$merge` | `CREATE TABLE AS`, `INSERT … SELECT` | escribir el resultado en otra colección |

Las consultas funcionan igual en local o en un servicio en la nube como MongoDB Atlas, que además ofrece una interfaz gráfica para construir canalizaciones.

{{< ilustra id="ud04-agregacion" alt="Canalización de MongoDB en cuatro etapas. De 1000 viajes, match deja 300 de marzo, group los junta en 8 estaciones, sort los ordena y limit se queda con 3." pie="Filtrar primero: las etapas siguientes trabajan con menos." >}}

{{< practicas "4.4" >}}

## 5. Definir estructuras

Que MongoDB no exija esquema no significa que no convenga tenerlo. Para garantizar la calidad, las colecciones se crean con métodos de definición de datos:

```python
db.create_collection("avisos", validator={
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["fecha", "estacion", "canal", "texto"],
        "properties": {
            "fecha":    {"bsonType": "date"},
            "estacion": {"bsonType": "int", "minimum": 1},
            "canal":    {"enum": ["app", "web", "teléfono", "redes"]},
            "texto":    {"bsonType": "string"},
            "categoria": {"bsonType": ["string", "null"]},
        },
    }},
    validationAction="error")             # "warn" solo avisa en el registro

avisos.create_index([("estacion", 1), ("fecha", -1)])     # índice compuesto
avisos.create_index([("texto", "text")], default_language="spanish")   # índice de texto en español
```

Un **{{< g "indice" "índice" >}}** es imprescindible para que las consultas y los `$match` no recorran toda la colección. Para datos de sensores, MongoDB tiene **colecciones de series temporales**, que guardan las lecturas agrupadas por intervalos y ocupan mucho menos:

```python
db.create_collection("lecturas", timeseries={"timeField": "ts", "metaField": "estacion", "granularity": "hours"})
```

{{< ilustra id="embebido-referenciado" alt="Embebido: el documento del alumno contiene dentro sus direcciones; se lee todo de una vez. Referenciado: el documento del alumno guarda solo el identificador del módulo, que es otro documento compartido por muchos alumnos." pie="Embebido si se lee junto y es solo suyo; referenciado si lo comparten muchos." >}}

{{< practicas "4.5" >}}

## 6. Cargar, actualizar y borrar

| Operación | Ordinaria | Masiva |
|---|---|---|
| Insertar | `insert_one(doc)` | `insert_many(lista, ordered=False)` |
| Actualizar | `update_one(filtro, {"$set": {...}})` | `update_many(filtro, cambio)` |
| Actualizar o insertar | `update_one(filtro, cambio, upsert=True)` | `bulk_write([UpdateOne(..., upsert=True), ...])` |
| Reemplazar | `replace_one(filtro, doc)` | `bulk_write([ReplaceOne(...)])` |
| Borrar | `delete_one(filtro)` | `delete_many(filtro)` |

```python
from pymongo import UpdateOne
ops = [UpdateOne({"_id": a["id"]}, {"$set": a}, upsert=True) for a in lote]   # carga repetible: no duplica
res = avisos.bulk_write(ops, ordered=False)                                     # ordered=False sigue si falla uno
print(res.upserted_count, res.modified_count)
```

`ordered=False` permite que la carga continúe aunque un documento falle la validación, y además MongoDB puede paralelizar las escrituras. Para cargas desde ficheros sin programar, la herramienta **`mongoimport`** lee CSV, TSV y JSON directamente.

Los operadores de actualización permiten transformar sin leer y reescribir el documento: `$set`, `$unset`, `$inc` (sumar), `$push` (añadir a un array), `$currentDate`.

{{< practicas "4.6" >}}

## 7. Seguridad en bases NoSQL

Muchas filtraciones masivas han venido de bases NoSQL **abiertas a internet sin contraseña**. Las medidas básicas:

| Medida | En MongoDB | En Redis |
|---|---|---|
| Autenticación obligatoria | usuarios con SCRAM; `--auth` (activo en Docker con usuario raíz) | `requirepass` o, mejor, usuarios con ACL |
| Mínimo privilegio | roles: `read`, `readWrite`, `dbAdmin` por base de datos; roles a medida | `ACL SETUSER etl on >clave ~bicituria:* +get +set` |
| Red | escuchar solo en interfaces internas (`bindIp`), cortafuegos | `bind 127.0.0.1`, `protected-mode yes` |
| Cifrado en tránsito | TLS | TLS |
| Cifrado de datos | cifrado en reposo; cifrado de campos en el cliente para datos sensibles | — |
| Auditoría | registro de auditoría (en las ediciones que lo incluyen) | `ACL LOG` |

```python
db.command("createUser", "etl_avisos", pwd=os.environ["ETL_AVISOS_PASSWORD"],
           roles=[{"role": "readWrite", "db": "bicituria"}])
db.command("createUser", "analista", pwd=os.environ["ANALISTA_PASSWORD"],
           roles=[{"role": "read", "db": "bicituria"}])
```

Para la **confidencialidad**, además, no conviene guardar en claro datos que no hacen falta: si un aviso contiene un teléfono, se puede enmascarar antes de cargarlo, o guardar solo su resumen criptográfico si únicamente hace falta comparar.

{{< practicas "4.7" >}}

## 8. Redis: clave-valor en memoria

**{{< g "clave_valor" "Redis" >}}** guarda todo en memoria y responde en microsegundos. No tiene tablas ni consultas: cada valor se guarda y se recupera por su **clave**. Las claves se nombran con una convención jerárquica, como `estacion:12:bicis`.

| Tipo | Para qué | Órdenes |
|---|---|---|
| Cadena | un valor | `SET`, `GET`, `INCR`, `EXPIRE` |
| Hash | un objeto con campos | `HSET estacion:12 bicis 7 anclajes 13`, `HGETALL` |
| Lista | cola de mensajes | `LPUSH`, `RPOP` |
| Conjunto ordenado | ranking | `ZADD ranking 340 estacion:12`, `ZREVRANGE ranking 0 9` |
| Stream | registro de eventos | `XADD`, `XREAD` |

```python
import redis
r = redis.Redis(host="localhost", port=6379, password=os.environ["REDIS_PASSWORD"], decode_responses=True)
with r.pipeline() as p:                                  # envía muchas órdenes de una vez (carga masiva)
    for e in estaciones:
        p.hset(f"estacion:{e['id']}", mapping={"bicis": e["bicis"], "anclajes": e["anclajes"]})
        p.expire(f"estacion:{e['id']}", 3600)            # caduca en una hora si no se actualiza
    p.execute()
r.hgetall("estacion:12")
```

Redis es ideal como **destino** del estado actual (la app lee las bicis libres) y como **fuente** de eventos recientes, pero no como almacén histórico: la memoria es cara y limitada.

{{< practicas "4.8" >}}

## Autoevaluación

{{< quiz >}}
- q: "¿Cómo se escribe en pymongo el equivalente de `WHERE estacion > 30 AND categoria = 'frenos'`?"
  options: ["find(\"estacion > 30 AND categoria = 'frenos'\")", "find({\"estacion\": {\"$gt\": 30}, \"categoria\": \"frenos\"})", "find({\"$where\": \"estacion > 30\"})", "aggregate(\"frenos\")"]
  answer: 1
  explain: "Los filtros son documentos; varias condiciones en el mismo documento se combinan con Y."
- q: "¿Por qué conviene poner $match al principio de una canalización de agregación?"
  options: ["Porque es obligatorio", "Para que las etapas siguientes procesen menos documentos y pueda usar índices", "Para ordenar", "Para cifrar"]
  answer: 1
  explain: "Filtrar pronto reduce el trabajo de todas las etapas posteriores."
- q: "¿Qué etapa de agregación equivale a un LEFT JOIN?"
  options: ["$group", "$unwind", "$lookup", "$project"]
  answer: 2
  explain: "$lookup trae los documentos relacionados de otra colección."
- q: "Una carga masiva de avisos debe seguir aunque algún documento no pase la validación. ¿Qué opción usas?"
  options: ["ordered=True", "ordered=False", "validationAction=\"error\"", "upsert=False"]
  answer: 1
  explain: "Con ordered=False MongoDB intenta todas las operaciones y devuelve los errores al final."
- q: "¿Cuál fue la causa principal del secuestro masivo de bases MongoDB de 2017?"
  options: ["Un fallo de cifrado", "Bases expuestas a internet sin autenticación", "Contraseñas cortas", "Un error de Python"]
  answer: 1
  explain: "Escuchaban en todas las interfaces sin contraseña; autenticación y red cerrada lo evitan."
- q: "¿Para qué es más adecuado Redis en BiciTuria?"
  options: ["Guardar cinco años de viajes", "El estado actual de bicis libres de cada estación", "Los documentos de avisos con fotos", "El esquema en estrella"]
  answer: 1
  explain: "Redis es una base clave-valor en memoria, perfecta para valores actuales leídos muy a menudo."
{{< /quiz >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud04-nosql/ud04-juego/): quiz, parejas y caza de errores.
