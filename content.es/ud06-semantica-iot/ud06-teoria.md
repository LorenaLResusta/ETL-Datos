---
title: "UD06 · Teoría"
weight: 1
bookToc: true
---

# UD06 · Web semántica e IoT

## Resumen del tema

Dos fuentes muy distintas cierran el recorrido por los orígenes de datos. La **web semántica** publica datos en internet descritos con ontologías, de modo que se pueden combinar y consultar como si fueran una única base de datos mundial con el lenguaje SPARQL. Los **sistemas SCADA e IoT** recogen datos de sensores físicos y los ofrecen por protocolos industriales como OPC UA o MQTT. En esta unidad enriqueces BiciTuria con datos de Wikidata y lees sus sensores de anclajes, filtrando y transformando en el origen en los dos casos.

{{< ra "RA8:a,b,c,d,e,f" >}}

> [!TIP]
> **Desde cero.** En una tabla, el significado de la columna `pob` solo lo sabe quien la creó. En la web semántica cada dato dice qué es con una dirección web única: «la población (`wdt:P1082`) de Valencia (`wd:Q8818`) es…». Así un programa puede juntar datos de mil fuentes sin que nadie le explique las columnas. Y un sensor IoT es un aparato que, cada pocos segundos, «grita» su lectura a un intermediario que la reparte a quien quiera escucharla.

### Objetivos de aprendizaje

- Determinar la ubicación, el formato y la distribución de datos semánticos y de sensores.
- Describir datos con RDF y reconocer vocabularios y ontologías OWL.
- Consultar y filtrar en el origen datos enlazados con SPARQL.
- Describir la arquitectura de un sistema SCADA y sus fuentes de datos.
- Conectarse a un servidor OPC UA y consultar valores actuales e históricos.
- Suscribirse a sensores por MQTT y filtrar y transformar los datos en el borde.

---

## 1. Otras fuentes: dónde están y cómo son

| | Web semántica | SCADA e IoT |
|---|---|---|
| Dónde | Puntos de consulta SPARQL públicos (Wikidata, DBpedia, portales de datos abiertos) o ficheros RDF descargables | Autómatas y sensores en la instalación, un servidor SCADA con su histórico y, a veces, una plataforma en la nube |
| Formato | RDF en Turtle, RDF/XML, JSON-LD o N-Triples | Variables con valor, marca de tiempo y calidad; mensajes JSON o binarios |
| Distribución lógica | Un grafo de tripletas, enlazado con otros grafos mediante URI | Un árbol de variables (OPC UA) o una jerarquía de temas (MQTT) |
| Distribución física | Cada organización publica sus datos en su servidor; los enlaces los unen | Repartida entre la planta (borde), la red de control y el centro de datos |
| Cómo se accede | HTTP con consultas SPARQL o descarga de ficheros | Conectores de protocolo: OPC UA, MQTT, Modbus, API del fabricante |
| Ritmo | Cambia poco: se consulta cuando hace falta | Llega continuamente: miles de lecturas por segundo |

En los dos casos el principio de la [UD01](/ud01-fuentes-de-datos/) se aplica con más fuerza que nunca: **filtrar en el origen**. Nadie descarga Wikidata entera (más de cien millones de elementos) para buscar los barrios de Valencia, ni guarda cada lectura por segundo de mil sensores si solo necesita la media por hora.

## 2. Datos enlazados y RDF

Los **{{< g "linked_data" "datos enlazados" >}}** siguen cuatro principios que formuló Tim Berners-Lee en 2006: usar URI como nombres de las cosas, que sean URI HTTP para poder consultarlas, que al consultarlas devuelvan información útil en formatos estándar y que incluyan enlaces a otras URI para descubrir más.

El modelo de datos es **{{< g "rdf" "RDF" >}}**: todo se expresa como **tripletas** sujeto, predicado y objeto. El sujeto es un recurso (una URI), el predicado es una propiedad (otra URI) y el objeto es otro recurso o un valor literal con su tipo.

| Sujeto | Predicado | Objeto |
|---|---|---|
| `bt:estacion/12` | `rdf:type` | `schema:BikeStation` |
| `bt:estacion/12` | `schema:name` | `"Plaza de la Seda"` |
| `bt:estacion/12` | `geo:lat` | `"39.4815"^^xsd:decimal` |
| `bt:estacion/12` | `bt:barrio` | `wd:Q…` (el elemento de su barrio en Wikidata) |

El conjunto de tripletas forma un **grafo**. La última fila es la clave de todo: en vez de guardar el barrio como texto, se **enlaza** con su elemento de Wikidata, y de ahí se puede llegar a su población, su superficie o sus coordenadas. Se suele escribir en **Turtle**, el formato más legible:

```turtle
@prefix bt:     <https://bicituria.example/> .
@prefix schema: <https://schema.org/> .
@prefix geo:    <http://www.w3.org/2003/01/geo/wgs84_pos#> .
@prefix xsd:    <http://www.w3.org/2001/XMLSchema#> .

<https://bicituria.example/estacion/12> a schema:BikeStation ;
    schema:name "Plaza de la Seda"@es ;
    geo:lat "39.4815"^^xsd:decimal ;
    geo:long "-0.3802"^^xsd:decimal .
```

Otros formatos del mismo modelo: **RDF/XML** (el original, muy verboso), **N-Triples** (una tripleta por línea, bueno para ficheros enormes) y **JSON-LD** (JSON con un `@context` que asigna URI a las claves; muchas webs lo incrustan en su HTML para los buscadores).

En Python, **rdflib** lee, crea y consulta grafos RDF:

```python
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, XSD

BT = Namespace("https://bicituria.example/")
SCHEMA = Namespace("https://schema.org/")
g = Graph()
g.bind("schema", SCHEMA)
g.bind("bt", BT)
e = URIRef(BT["estacion/12"])
g.add((e, RDF.type, SCHEMA.BikeStation))
g.add((e, SCHEMA.name, Literal("Plaza de la Seda", lang="es")))
g.add((e, BT.capacidad, Literal(25, datatype=XSD.integer)))
print(g.serialize(format="turtle"))
```

{{< ilustra id="ud06-tripleta" alt="RDF cuenta el mundo en frases de tres partes, sujeto, predicado y objeto: Puerto está en Alicante; Puerto tiene 20 anclajes; Alicante es una ciudad. Unidas forman un grafo." pie="Cada flecha es una frase; juntas forman un grafo." >}}

{{< practicas "6.2" >}}

## 3. Vocabularios, ontologías y metadatos

Para que dos fuentes se entiendan tienen que usar **los mismos predicados**. Por eso existen vocabularios compartidos, publicados con sus propias URI:

| Vocabulario | Para qué |
|---|---|
| **RDFS** | lo básico: `rdfs:Class`, `rdfs:subClassOf`, `rdfs:label`, `rdfs:domain`, `rdfs:range` |
| **OWL** | ontologías ricas: clases disjuntas, propiedades inversas o transitivas, cardinalidades, equivalencias (`owl:sameAs`) |
| **schema.org** | vocabulario general de los buscadores: personas, lugares, productos, eventos |
| **WGS84 Geo**, **GeoSPARQL** | coordenadas y geometrías |
| **DCAT** | describir catálogos de datos abiertos: conjuntos, distribuciones, formatos, licencias |
| **SOSA/SSN** | sensores, observaciones y lo que miden; une la web semántica y el IoT |

Una **{{< g "ontologia" "ontología" >}}** describe formalmente los conceptos de un dominio y sus relaciones. Por ejemplo, una ontología de movilidad diría que `EstacionBici` es una subclase de `Lugar`, que `tieneAnclajes` relaciona una estación con un número entero y que cada `Viaje` tiene exactamente un origen y un destino. Con esa descripción, un programa razonador puede **deducir** tripletas: si la estación 12 es una `EstacionBici`, también es un `Lugar`.

Los **metadatos** son, precisamente, lo que permite encontrar y acceder a los datos: los portales de datos abiertos de las administraciones describen cada conjunto con **DCAT** (título, organismo, licencia, frecuencia de actualización y una **distribución** por formato con su URL de descarga). Consultar esos metadatos es el primer paso para localizar una fuente.

{{< practicas "6.3" >}}

## 4. SPARQL: consultar la web de datos

**{{< g "sparql" "SPARQL" >}}** es a RDF lo que SQL a las tablas. Una consulta describe un **patrón de tripletas** con variables (que empiezan por `?`), y el motor devuelve todas las combinaciones que encajan en el grafo:

```sparql
PREFIX wd:   <http://www.wikidata.org/entity/>
PREFIX wdt:  <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?lugar ?nombre ?poblacion WHERE {
  ?lugar wdt:P131 wd:Q8818 ;             # situado en la entidad territorial Valencia
         rdfs:label ?nombre .
  OPTIONAL { ?lugar wdt:P1082 ?poblacion . }
  FILTER (lang(?nombre) = "es")
}
ORDER BY DESC(?poblacion)
LIMIT 50
```

Las partes, y su equivalente en SQL:

| SPARQL | Qué hace | Se parece a |
|---|---|---|
| `SELECT ?a ?b` | variables que se devuelven | `SELECT a, b` |
| `WHERE { patrón }` | tripletas que deben cumplirse; las variables repetidas unen | `FROM … JOIN … ON` |
| `OPTIONAL { … }` | parte que puede no existir | `LEFT JOIN` |
| `FILTER (…)` | condición sobre valores | `WHERE` |
| `GROUP BY`, `COUNT`, `AVG` | agregaciones | igual |
| `ORDER BY`, `LIMIT` | ordenar y limitar | igual |

En Wikidata, `wd:` son elementos (Q…) y `wdt:` propiedades directas (P…): `P31` es «instancia de», `P131` «situado en la entidad territorial», `P625` «coordenadas» y `P1082` «población». Se buscan en la propia web de Wikidata o con el asistente del servicio de consultas.

Desde Python, **SPARQLWrapper** envía la consulta por HTTP y devuelve JSON. Todo el filtrado, la unión y la ordenación se hacen **en el servidor**: solo viajan las filas pedidas. Wikidata pide que los programas se identifiquen con un *User-Agent* descriptivo y limita el tiempo de cada consulta a 60 segundos:

```python
from SPARQLWrapper import SPARQLWrapper, JSON

sparql = SPARQLWrapper("https://query.wikidata.org/sparql",
                       agent="bicituria-aula/1.0 (proyecto educativo)")
sparql.setQuery(consulta)
sparql.setReturnFormat(JSON)
filas = sparql.query().convert()["results"]["bindings"]
datos = [{k: v["value"] for k, v in f.items()} for f in filas]
```

El mismo lenguaje sirve para un grafo propio: `g.query("SELECT …")` en rdflib ejecuta SPARQL sobre las tripletas que tengas en memoria, y triplestores como Apache Jena Fuseki o GraphDB ofrecen un punto de consulta SPARQL propio.

{{< practicas "6.4" >}}

## 5. Datos abiertos de las administraciones

Además de Wikidata, las administraciones publican datos abiertos reutilizables: el catálogo nacional **datos.gob.es**, el portal europeo **data.europa.eu** y los portales autonómicos y municipales. Cada conjunto lleva su licencia (normalmente CC BY: se puede reutilizar citando la fuente) y suele ofrecerse en varias distribuciones: CSV, JSON, GeoJSON, a veces RDF o un punto de consulta SPARQL.

Para un proceso ETL lo importante es:

- **Localizar** el conjunto por sus metadatos DCAT, no por la página web, porque la URL de descarga de la distribución es la que no cambia.
- **Comprobar la licencia** y la frecuencia de actualización.
- **Enlazar** por identificadores estables (códigos INE de municipio, identificadores de Wikidata) en vez de por nombres, que se escriben de mil maneras («València», «Valencia», «VALENCIA»).

{{< practicas "6.5" >}}

## 6. Sistemas SCADA: datos que salen de las máquinas

Un sistema **{{< g "scada" "SCADA" >}}** supervisa y controla una instalación: una red de agua, una planta de energía o, en BiciTuria, las 60 estaciones con sus anclajes. Su arquitectura tiene capas:

| Capa | Qué hay | Datos |
|---|---|---|
| Campo | sensores (anclaje ocupado, batería, temperatura) y actuadores (bloquear un anclaje) | señales eléctricas |
| Control | autómatas programables (PLC) o unidades remotas (RTU) que leen los sensores | variables con valor y marca de tiempo |
| Supervisión | servidor SCADA, pantallas de operador (HMI), alarmas | estado actual de toda la instalación |
| Histórico | base de datos de series temporales (*historian*) | años de lecturas comprimidas |
| Empresa | sistemas de gestión, análisis, IA | agregados que llegan por pasarelas |

Para un proceso ETL, el SCADA es una fuente con dos caras: el **valor actual** de cada variable (para cuadros de mando en tiempo real) y el **histórico** (para entrenar modelos). Cada lectura lleva, además del valor, una **calidad** (buena, incierta, mala) que hay que conservar: una lectura «mala» de un sensor sin batería no es un cero.

Las redes industriales no deben estar expuestas a internet. La extracción se hace desde una zona intermedia (DMZ industrial) con usuarios de solo lectura; la norma IEC 62443 recoge estas buenas prácticas.

{{< practicas "6.6" >}}

## 7. OPC UA: leer variables de una instalación

**{{< g "opcua" "OPC UA" >}}** es el estándar abierto que usan los SCADA y autómatas modernos para comunicarse, sea cual sea el fabricante. Organiza la información en un **espacio de direcciones**: un árbol de **nodos** (carpetas, objetos y variables), cada uno con un identificador (`ns=2;i=5`) y un nombre de navegación. Ofrece servicios para **navegar** el árbol, **leer** y escribir valores, **suscribirse** a cambios y consultar el **historial**.

En Python, la biblioteca **asyncua** hace de cliente (y de servidor, para simular). En el aula usarás un servidor simulado que reproduce los sensores de BiciTuria:

{{< descarga "recursos/sensores_opcua.py" "python" >}}

```python
import asyncio
from datetime import datetime, timedelta, timezone
from asyncua import Client

async def main():
    async with Client("opc.tcp://127.0.0.1:4840/bicituria/") as cliente:
        idx = await cliente.get_namespace_index("https://bicituria.example/scada")
        raiz = await cliente.nodes.objects.get_child(f"{idx}:BiciTuria")
        for estacion in await raiz.get_children():               # navegar
            bicis = await estacion.get_child(f"{idx}:Bicis")
            print((await estacion.read_browse_name()).Name, await bicis.read_value())   # leer
        fin = datetime.now(timezone.utc)
        historial = await bicis.read_raw_history(fin - timedelta(minutes=5), fin)       # histórico
        print([h.Value.Value for h in historial])

asyncio.run(main())
```

Con una **suscripción**, el servidor avisa al cliente solo cuando un valor cambia, y se puede fijar un intervalo de muestreo y una **banda muerta** (no avisar si el cambio es menor que un umbral). Es una forma de **filtrar en el origen**: el servidor no envía lecturas que no aportan nada. Un servidor real exige además cifrado con certificados y usuario y contraseña o certificado de cliente.

Otros protocolos que encontrarás: **Modbus** (antiguo y muy extendido, sin seguridad; con `pymodbus`), **BACnet** (edificios) y las API REST que ofrecen muchos fabricantes de sensores en la nube.

{{< practicas "6.7" >}}

## 8. MQTT y el procesamiento en el borde

**{{< g "mqtt" "MQTT" >}}** es el protocolo estrella del {{< g "iot" "IoT" >}}: ligero, pensado para redes lentas y aparatos con poca batería. Funciona por **publicación y suscripción**: los sensores **publican** mensajes en **temas** jerárquicos, un **intermediario** (*broker*, como Mosquitto) los recibe y los reparte a todos los clientes **suscritos** a esos temas. Ni el sensor sabe quién lo escucha ni el que escucha necesita conectarse a cada sensor.

{{< descarga "recursos/sensores_mqtt.py" "python" >}}

Las suscripciones admiten **comodines**, la primera forma de filtrar en el origen:

| Suscripción | Recibe |
|---|---|
| `bicituria/estacion/12/ocupacion` | solo la ocupación de la estación 12 |
| `bicituria/estacion/+/ocupacion` | la ocupación de todas las estaciones (`+` = un nivel) |
| `bicituria/estacion/12/#` | todo lo de la estación 12 (`#` = el resto de niveles) |

Cada mensaje se envía con un **nivel de calidad de servicio** (QoS): 0, como mucho una vez (puede perderse); 1, al menos una vez (puede repetirse); 2, exactamente una vez (más lento). Y puede marcarse como **retenido**, para que quien se suscriba después reciba el último valor.

```python
import json
import paho.mqtt.client as mqtt

def al_recibir(cliente, datos, mensaje):
    try:
        lectura = json.loads(mensaje.payload)
    except json.JSONDecodeError:
        return                                   # mensaje roto: se descarta en el borde
    if not 0 <= lectura["bicis"] <= 40:
        return                                   # lectura imposible
    estacion = int(mensaje.topic.split("/")[2])
    guardar(estacion, lectura)

cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
cliente.on_message = al_recibir
cliente.connect("127.0.0.1", 1883)
cliente.subscribe("bicituria/estacion/+/ocupacion", qos=1)
cliente.loop_forever()
```

{{< animacion titulo="MQTT: publicar, filtrar y resumir en el borde" alto="300" >}}
nodos:
  - {id: s1, x: 80, y: 60, t: "Sensor 12", sub: "ocupación", forma: caja, w: 110, h: 50, c: 1}
  - {id: s2, x: 80, y: 150, t: "Sensor 13", sub: "ocupación", forma: caja, w: 110, h: 50, c: 1}
  - {id: s3, x: 80, y: 240, t: "Sensor 13", sub: "batería", forma: caja, w: 110, h: 50, c: 1}
  - {id: b, x: 290, y: 150, t: "Mosquitto", sub: "intermediario", forma: cilindro, w: 120, h: 70, c: 3}
  - {id: e, x: 470, y: 150, t: "Pasarela", sub: "+/ocupacion", forma: caja, w: 120, h: 54, c: 2}
  - {id: a, x: 590, y: 245, t: "Almacén", sub: "medias por hora", forma: cilindro, w: 100, h: 60, c: 2}
  - {id: m, x: 380, y: 285, t: "", forma: texto, w: 300, h: 20}
flechas:
  - {id: f1, de: s1, a: b}
  - {id: f2, de: s2, a: b}
  - {id: f3, de: s3, a: b}
  - {id: f4, de: b, a: e}
  - {id: f5, de: e, a: a}
pasos:
  - texto: "Los sensores **publican** en temas como `bicituria/estacion/12/ocupacion`. No saben quién les escucha."
    mostrar: [s1, s2, s3, b, f1, f2, f3, m]
    cambiar: {m: "Publicar en temas"}
    viaje: [{de: s1, a: b, t: "12", c: 1}, {de: s2, a: b, t: "13", c: 1}, {de: s3, a: b, t: "bat", c: 1}]
  - texto: "La pasarela de ETL se **suscribe** a `bicituria/estacion/+/ocupacion`. El intermediario solo le envía la ocupación: los mensajes de batería **no salen** hacia ella."
    mostrar: [e, f4]
    cambiar: {m: "Filtro por tema en el intermediario"}
    viaje: [{de: b, a: e, t: "ocupación", c: 3}]
  - texto: "En la pasarela, cerca de los sensores, se **descartan** los mensajes que no son JSON y las lecturas imposibles (bicis negativas)."
    resaltar: [e]
    cambiar: {m: "Filtro de calidad en el borde"}
  - texto: "Y se **resume**: en vez de enviar cada lectura, se calcula la media, el mínimo y el máximo por estación y hora. Al almacén central llega una fracción mínima de los datos."
    mostrar: [a, f5]
    cambiar: {m: "Transformación en el borde"}
    viaje: [{de: e, a: a, t: "medias", c: 2}]
{{< /animacion >}}

Ese patrón tiene nombre: **{{< g "edge" "procesamiento en el borde" >}}** (*edge computing*). Filtrar, validar y agregar en una pasarela junto a los sensores, en lugar de en el centro de datos, reduce el tráfico, los costes de almacenamiento y el tiempo de respuesta, y sigue funcionando si se corta la conexión con la nube.

Seguridad mínima de un intermediario MQTT real: usuarios con contraseña (`allow_anonymous false`), **TLS** en el puerto 8883 y listas de control de acceso por tema (un sensor solo puede publicar en su tema). El `mosquitto.conf` del aula es anónimo y solo escucha en tu equipo: no lo copies a un servidor.

{{< ilustra id="ud06-borde" alt="MQTT con filtro en el borde. El sensor mide cada segundo; la pasarela, junto al sensor, solo manda lo que cambia; el broker lo reparte a quien esté suscrito: la base de datos y el panel." pie="El borde filtra; el broker reparte a quien se ha suscrito." >}}

{{< practicas "6.8" >}}

## Autoevaluación

{{< quiz >}}
- q: "¿Cómo se representa un dato en RDF?"
  options: ["Como una fila de una tabla", "Como una tripleta sujeto, predicado y objeto", "Como un documento JSON", "Como un par clave-valor"]
  answer: 1
  explain: "Todo en RDF son tripletas; juntas forman un grafo."
- q: "¿Qué ventaja tiene guardar el barrio como wd:Q… en lugar de como texto?"
  options: ["Ocupa menos", "Enlaza con otros datos (población, superficie) y evita ambigüedades de escritura", "Es más rápido de leer", "Lo exige el RGPD"]
  answer: 1
  explain: "Un identificador estable enlaza fuentes y no depende de cómo se escriba el nombre."
- q: "¿Qué cláusula de SPARQL equivale a un LEFT JOIN?"
  options: ["FILTER", "UNION", "OPTIONAL", "GROUP BY"]
  answer: 2
  explain: "OPTIONAL incluye el patrón si existe y deja la variable vacía si no."
- q: "En un SCADA, una lectura de 0 bicis con calidad «mala» significa…"
  options: ["Que la estación está vacía", "Que el valor no es fiable y no debe tratarse como un cero real", "Que hay que borrar el sensor", "Nada: la calidad no importa"]
  answer: 1
  explain: "La calidad acompaña al valor y hay que conservarla en la extracción."
- q: "¿Qué suscripción MQTT recibe la ocupación de todas las estaciones pero no la batería?"
  options: ["bicituria/#", "bicituria/estacion/+/ocupacion", "bicituria/estacion/#", "+/+/+/bateria"]
  answer: 1
  explain: "El comodín + sustituye un nivel; el último nivel fija el tipo de lectura."
- q: "¿Cuál es la principal ventaja de agregar las lecturas en una pasarela junto a los sensores?"
  options: ["Que los datos son más exactos", "Menos tráfico y almacenamiento central, y funciona aunque se corte la conexión", "Que no hace falta Python", "Que no hace falta intermediario"]
  answer: 1
  explain: "Es el procesamiento en el borde: solo viaja lo necesario."
{{< /quiz >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud06-semantica-iot/ud06-juego/): quiz, parejas y caza de errores.
