---
title: "UD06 · Prácticas"
weight: 2
bookToc: true
---

# UD06 · Prácticas

{{< ra "RA8:a,b,c,d,e,f" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [6.1 El catálogo de estaciones en RDF](#práctica-61--el-catálogo-de-estaciones-en-rdf) | Guiada | ●●○ | 2 | RA8: a, b, c |
| [6.2 Enriquecer BiciTuria con Wikidata](#práctica-62--enriquecer-bicituria-con-wikidata) | Guiada | ●●○ | 2 | RA8: c, d |
| [6.3 Leer el SCADA por OPC UA](#práctica-63--leer-el-scada-por-opc-ua) | Guiada | ●●○ | 1,5 | RA8: a, b, e |
| [6.4 Sensores por MQTT con filtros en el borde](#práctica-64--sensores-por-mqtt-con-filtros-en-el-borde) | Autónoma | ●●● | 2 | RA8: a, e, f |
| [Tarea del proyecto · Barrios y sensores](#tarea-del-proyecto--barrios-y-sensores) | Proyecto | ●●○ | 0,5 | RA8: a, b, c, d, e, f |
| **Total** | | | **8 h** | |

---

## Práctica 6.1 · El catálogo de estaciones en RDF

{{< practica num="6.1" tipo="Guiada" duracion="2 h" nivel="2" ra="RA8: a, b, c" teo="6.2 6.3" entorno="Python 3.12 · rdflib" entrega="src/bicituria/etl/rdf_estaciones.py + datos/procesado/estaciones.ttl" >}}

{{< teoria "6.1" >}}

#### Objetivo

Describir datos con RDF y vocabularios compartidos, y acceder a ellos a partir de su descripción.

#### Desarrollo

{{% steps %}}

1. **Del XML al grafo.** Lee `catalogo.xml` y crea un grafo rdflib con una tripleta por dato: tipo `schema:BikeStation`, `schema:name` con idioma, `geo:lat` y `geo:long` como decimales y `bt:capacidad` como entero.
2. **Una mini ontología.** Escribe en Turtle `docs/bicituria.ttl` con la clase `bt:Estacion` (subclase de `schema:Place`), las propiedades `bt:capacidad` (dominio `bt:Estacion`, rango `xsd:integer`) y `bt:barrio`, con sus `rdfs:label` en castellano y valenciano.
3. **Serializa** el grafo en Turtle, N-Triples y JSON-LD. Compara tamaños y legibilidad.
4. **SPARQL local.** Con `g.query()`: (a) estaciones con más de 20 anclajes; (b) capacidad total por barrio; (c) la estación más al norte.
5. **Metadatos.** Describe tu conjunto de datos con DCAT en `datos/procesado/catalogo-dcat.ttl`: título, descripción, licencia CC BY 4.0, fecha y dos distribuciones (Turtle y CSV) con su formato.
6. **Ubicación.** Anota dónde están los datos (fichero local), en qué formatos y cómo se distribuyen lógicamente (un grafo, dos vocabularios).

{{% /steps %}}

#### Lista de comprobación

- [ ] Grafo RDF del catálogo con tipos de dato correctos.
- [ ] Mini ontología con clases y propiedades.
- [ ] Tres serializaciones comparadas.
- [ ] Tres consultas SPARQL locales y metadatos DCAT.

---

## Práctica 6.2 · Enriquecer BiciTuria con Wikidata

{{< practica num="6.2" tipo="Guiada" duracion="2 h" nivel="2" ra="RA8: c, d" teo="6.4 6.5" entorno="Python 3.12 · SPARQLWrapper · servicio de consultas de Wikidata" entrega="src/bicituria/etl/barrios.py + docs/p6_2-wikidata.md" >}}

{{< teoria "6.2" >}}

#### Objetivo

Acceder a datos de internet a partir de su descripción semántica y aplicar filtros y transformaciones en el origen con SPARQL.

#### Desarrollo

{{% steps %}}

1. **Explora** en la web de Wikidata el elemento de Valencia (`Q8818`) y las propiedades «situado en la entidad territorial» (`P131`), «coordenadas» (`P625`) y «población» (`P1082`). Anota sus identificadores.
2. **En el navegador.** En el servicio de consultas de Wikidata, escribe una consulta que devuelva los lugares situados en Valencia con su nombre en castellano y, si existe, su población. Prueba la vista de mapa con `P625`.
3. **Filtra en el origen.** Modifica la consulta para que devuelva solo los que tienen población, ordenados de mayor a menor, y cuenta cuántos hay por tipo (`P31`) con `GROUP BY`.
4. **Desde Python.** Escribe `barrios.py`, que lanza la consulta con SPARQLWrapper (con un *User-Agent* descriptivo), convierte el resultado en un *DataFrame*, extrae latitud y longitud del literal `Point(lon lat)` y lo guarda en `datos/procesado/lugares_wikidata.parquet`.
5. **Enlaza.** Une los barrios del catálogo de BiciTuria con los resultados por nombre normalizado (sin tildes, minúsculas, sin «barrio de»). ¿Cuántos casan? Para los que no, anota el identificador a mano en un fichero de correspondencias.
6. **Comparación.** Explica en `docs/p6_2-wikidata.md` cuántos datos habría que descargar para hacer el mismo filtro en local y por qué los datos de Wikidata pueden cambiar de un día a otro.

{{% /steps %}}

#### Lista de comprobación

- [ ] Consulta SPARQL con filtro, opcional, orden y agregación.
- [ ] Script que extrae y guarda los resultados con tipos correctos.
- [ ] Enlace entre barrios de BiciTuria y elementos de Wikidata.
- [ ] Reflexión sobre filtrar en origen y estabilidad de los datos.

---

## Práctica 6.3 · Leer el SCADA por OPC UA

{{< practica num="6.3" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA8: a, b, e" teo="6.6 6.7" entorno="Python 3.12 · asyncua" entrega="src/bicituria/etl/sensores.py" >}}

{{< teoria "6.3" >}}

#### Objetivo

Conectarse a un sistema SCADA por OPC UA y consultar los datos actuales e históricos de sus sensores.

#### Desarrollo

{{% steps %}}

1. **Arranca el simulador** `sensores_opcua.py` (en la teoría) en una terminal.
2. **Navega.** Escribe una función que recorra el espacio de direcciones desde `Objects` y muestre el árbol con el tipo de cada nodo (carpeta, objeto, variable) y su identificador.
3. **Lee** el valor actual de `Bicis`, `Anclajes` y `BateriaSensor` de todas las estaciones en una sola petición (`read_values`) y guárdalo en un *DataFrame* con la hora.
4. **Histórico.** Lee el historial de `Bicis` de la estación 1 de los últimos 5 minutos. ¿Cuántos valores hay y qué horas simuladas cubren?
5. **Ubicación.** Documenta el punto de conexión, el espacio de nombres, la política de seguridad y qué cambiaría en un SCADA real.

{{% /steps %}}

#### Lista de comprobación

- [ ] Árbol del espacio de direcciones recorrido.
- [ ] Lectura de valores actuales de todas las estaciones.
- [ ] Lectura del historial.
- [ ] Ficha de la fuente con la seguridad que tendría en producción.

---

## Práctica 6.4 · Sensores por MQTT con filtros en el borde

{{< practica num="6.4" tipo="Autónoma" duracion="2 h" nivel="3" ra="RA8: a, e, f" teo="6.7 6.8" entorno="Python 3.12 · paho-mqtt · asyncua · Mosquitto" entrega="src/bicituria/etl/pasarela.py + docs/p6_4-borde.md" >}}

{{< teoria "6.4" >}}

#### Objetivo

Aplicar filtros y transformaciones en el origen a datos de sensores, usando las API de acceso propias de estos sistemas.

#### Desarrollo

{{% steps %}}

1. **Arranca** Mosquitto (`docker compose up -d mosquitto`) y el simulador `sensores_mqtt.py`. Observa los mensajes con `mosquitto_sub -t 'bicituria/#' -v`.
2. **Filtro por tema.** Suscríbete solo a la ocupación. Cuenta mensajes por minuto con y sin el comodín de batería: ¿cuánto tráfico te ahorras?
3. **Filtro de calidad.** En `pasarela.py`, descarta los mensajes que no son JSON y las lecturas imposibles, y cuenta cuántos descartas de cada tipo.
4. **Transformación en el borde.** Acumula las lecturas y, cada hora simulada, emite solo la media, el mínimo, el máximo y las horas vacías por estación. Publícalas en `bicituria/agregado/<id>` con QoS 1 y retenidas, y guárdalas en un JSON Lines.
5. **OPC UA con banda muerta.** Suscríbete a `Bicis` en el servidor OPC UA con un filtro de banda muerta absoluta de 2 bicis y compara cuántas notificaciones llegan con y sin él.
6. **Mide** cuántos bytes llegarían al almacén central con y sin la pasarela durante 10 minutos y explícalo en `docs/p6_4-borde.md`.

{{% /steps %}}

#### Lista de comprobación

- [ ] Suscripción con comodines y medida del ahorro.
- [ ] Filtro de mensajes erróneos con recuento.
- [ ] Agregados por hora publicados y guardados.
- [ ] Banda muerta en OPC UA y comparación de volúmenes.

---

## Tarea del proyecto · Barrios y sensores

{{< practica etiqueta="Proyecto" num="UD06" tipo="Proyecto" duracion="0,5 h" nivel="2" ra="RA8: a, b, c, d, e, f" teo="6.4 6.8" entorno="Python 3.12 · SPARQLWrapper · paho-mqtt" entrega="src/bicituria/etl/barrios.py y sensores.py" >}}

{{< teoria "6.P" >}}

Deja en el proyecto dos extractores listos para el flujo nocturno: `barrios.py`, que actualiza la tabla de lugares de Wikidata enlazados con los barrios de BiciTuria (con la consulta SPARQL en un fichero `.rq` aparte y un control de que no se pierden barrios entre ejecuciones), y `sensores.py`, que carga en PostgreSQL los agregados por hora que publica la pasarela, sin duplicar horas ya cargadas. Documenta en el `README.md` las dos fuentes con su ubicación, formato y licencia.
