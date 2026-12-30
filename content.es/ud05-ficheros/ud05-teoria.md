---
title: "UD05 · Teoría"
weight: 1
bookToc: true
---

# UD05 · Ficheros de intercambio: CSV, XML y JSON

## Resumen del tema

Bases de datos aparte, una gran parte de los datos que llegan a un proceso ETL lo hace en **ficheros de texto**: la liquidación del banco, la exportación del taller, el catálogo de estaciones en XML, las sesiones de la app en JSON. En esta unidad aprendes a leerlos sin estropearlos (codificación, separadores, decimales), a transformarlos y combinarlos con Python y pandas, a generar y modificar ficheros que otros sistemas puedan leer, a automatizar su recogida y a proteger la información que contienen.

{{< ra "RA6:a,b,c,d" "RA7:a,b,c,d,e" >}}

> [!TIP]
> **Desde cero.** Un fichero de texto es una fila de bytes. Para convertirlos en datos hay que saber tres cosas: **qué tabla de letras** se usó para escribirlos (la codificación), **cómo se separan** los campos y los registros, y **qué significa** cada campo. Si falla una de las tres, verás «Ã±» donde ponía «ñ», columnas desplazadas o importes multiplicados por cien.

### Objetivos de aprendizaje

- Determinar dónde está un fichero, en qué formato y cómo está distribuido.
- Leer ficheros CSV, de ancho fijo, XML y JSON con Python y pandas.
- Aplicar proyecciones, selecciones, agregaciones, ordenaciones, uniones, divisiones y diferencias a datos de ficheros.
- Generar, modificar y borrar datos en ficheros estructurados sin corromperlos.
- Automatizar la captura de ficheros desde carpetas, servidores o almacenamiento de objetos.
- Garantizar la confidencialidad de los ficheros generados.

---

## 1. Localizar un fichero y saber qué contiene

Antes de abrir un fichero con pandas conviene contestar las mismas preguntas que con una base de datos:

| Pregunta | Cómo se averigua |
|---|---|
| ¿Dónde está? | Ruta local, carpeta compartida de red, servidor SFTP, URL HTTP o *bucket* de {{< g "objetos" "almacenamiento de objetos" >}} en la nube |
| ¿Qué formato tiene? | La extensión orienta, pero manda el contenido: `file datos.csv`, abrirlo con `head` o leer los primeros bytes |
| ¿En qué codificación? | `file -i`, la biblioteca `charset-normalizer` o probar: si aparece «Ã³», era UTF-8 leído como Latin-1; si aparece «�», al revés |
| ¿Cómo está distribuido? | Físicamente: un fichero, muchos trozos (`viajes_2026-01.csv`, `…-02.csv`) o carpetas particionadas (`año=2026/mes=01/`). Lógicamente: un registro por línea, un documento entero o registros anidados |
| ¿Cuánto ocupa y cuánto cambia? | `ls -lh`, `wc -l`; si llega cada día completo o solo lo nuevo |

La **{{< g "codificacion" "codificación de caracteres" >}}** es la causa más frecuente de problemas. Hoy lo normal es **UTF-8**, pero muchos programas de Windows y equipos antiguos siguen exportando en **Windows-1252** (casi igual que Latin-1, pero con el símbolo €). Python siempre debe abrir los ficheros indicando la codificación:

```python
from pathlib import Path
from charset_normalizer import from_path

ruta = Path("datos/bruto/liquidaciones_banco.csv")
print(from_path(ruta).best().encoding)     # cp1252
print(ruta.read_bytes()[:80])              # ver los bytes ayuda: b'\xba' es «º» en cp1252
```

Otro detalle: el **BOM** (*byte order mark*), tres bytes `EF BB BF` que Excel añade al principio de los CSV en UTF-8. Si la primera columna se llama `\ufeffid` en vez de `id`, lee con `encoding="utf-8-sig"`.

En esta unidad usarás, además de los ficheros de [BiciTuria](/guia/proyecto/), cuatro ficheros «difíciles» que genera este script a partir de ellos:

{{< descarga "recursos/formatos.py" "python" >}}

{{< practicas "5.1" >}}

## 2. CSV: el formato que parece fácil

Un CSV es texto con un registro por línea y los campos separados por un carácter. Lo difícil son las variantes, a las que el módulo `csv` llama **dialectos**: separador (`,` o `;`), carácter de comillas, escape, fin de línea (`\n` o `\r\n`) y, aunque no forme parte del formato, el **separador decimal** y el formato de fecha.

{{< ilustra id="ud05-csv" alt="Una línea CSV con una coma dentro de un campo. Sin comillas se parte en cuatro columnas en lugar de tres. Con comillas, el lector sabe que es un solo campo." pie="Las comillas protegen la coma que va dentro del dato." >}}

La liquidación del banco es un buen ejemplo de CSV hostil: Windows-1252, punto y coma, coma decimal, fechas `dd/mm/aaaa`, tres líneas de cabecera antes de los nombres de columna y una línea final de total.

Con el módulo estándar `csv`, registro a registro y sin cargar nada en memoria:

```python
import csv

with open(ruta, encoding="cp1252", newline="") as f:
    for _ in range(3):
        next(f)                                  # saltar la cabecera de texto
    for fila in csv.DictReader(f, delimiter=";"):
        if fila["Fecha"] == "TOTAL":
            break
        importe = float(fila["Importe (€)"].replace(",", "."))
```

Con **pandas**, indicando cada particularidad para que los tipos salgan bien a la primera:

```python
import pandas as pd

liq = pd.read_csv(ruta, encoding="cp1252", sep=";", decimal=",", skiprows=3,
                  skipfooter=1, engine="python",
                  parse_dates=["Fecha"], dayfirst=True)
liq.columns = ["fecha", "operaciones", "importe", "comision", "neto"]
print(liq.dtypes)
```

Más opciones útiles de `read_csv`: `usecols` (leer solo algunas columnas), `dtype` (forzar tipos, por ejemplo códigos postales como texto para no perder el cero inicial), `na_values` (qué textos significan «vacío») y `chunksize` (leer por trozos un fichero que no cabe en memoria):

```python
total = 0
for trozo in pd.read_csv("datos/bruto/viajes.csv", usecols=["origen", "minutos"],
                         chunksize=20_000):
    total += pd.to_numeric(trozo["minutos"], errors="coerce").sum()
```

{{< animacion titulo="Por qué sale «Ã±»: bytes y codificaciones" alto="260" >}}
nodos:
  - {id: t, x: 90, y: 60, t: "«año»", sub: "texto", forma: caja, w: 110, h: 54, c: 1}
  - {id: b, x: 320, y: 60, t: "61 C3 B1 6F", sub: "bytes en UTF-8", forma: caja, w: 150, h: 54, c: 3}
  - {id: ok, x: 560, y: 60, t: "«año»", sub: "leído como UTF-8", forma: caja, w: 130, h: 54, c: 2}
  - {id: mal, x: 560, y: 170, t: "«aÃ±o»", sub: "leído como cp1252", forma: caja, w: 130, h: 54, c: 1}
  - {id: m, x: 320, y: 230, t: "", forma: texto, w: 600, h: 20}
flechas:
  - {id: f1, de: t, a: b}
  - {id: f2, de: b, a: ok}
  - {id: f3, de: b, a: mal}
pasos:
  - texto: "Un programa guarda la palabra **año** en un fichero."
    mostrar: [t, m]
    cambiar: {m: "El ordenador solo guarda bytes"}
  - texto: "En **UTF-8**, la «a» y la «o» ocupan un byte cada una, pero la «ñ» ocupa **dos**: `C3 B1`."
    mostrar: [b, f1]
    cambiar: {m: "4 bytes para 3 letras"}
    viaje: [{de: t, a: b, t: "codificar", c: 1}]
  - texto: "Si quien lee también usa UTF-8, junta `C3 B1` y recupera la «ñ»."
    mostrar: [ok, f2]
    cambiar: {m: "Misma codificación al escribir y al leer"}
    viaje: [{de: b, a: ok, t: "UTF-8", c: 2}]
  - texto: "Si lee con **Windows-1252**, interpreta cada byte por separado: `C3` es «Ã» y `B1` es «±». Aparece el famoso **«aÃ±o»**. No se ha perdido nada: basta con volver a leer con la codificación correcta."
    mostrar: [mal, f3]
    cambiar: {m: "Distinta codificación: caracteres extraños"}
    viaje: [{de: b, a: mal, t: "cp1252", c: 1}]
{{< /animacion >}}

> [!TIP]
> **Abre el fichero como texto antes que con pandas.** Con `head -3` verás el separador, las comillas y los decimales. Son diez segundos.

{{< practicas "5.2" >}}

## 3. Ficheros de ancho fijo

Muchos sistemas antiguos (bancos, nóminas, programas de gestión de talleres) exportan ficheros de **ancho fijo**: no hay separador, cada campo ocupa siempre las mismas posiciones y se rellena con espacios o ceros. Para leerlos hace falta la **descripción del registro**, que en BiciTuria facilita el taller:

| Campo | Posiciones | Longitud | Formato |
|---|---|---|---|
| Número | 1-6 | 6 | entero con ceros a la izquierda |
| Fecha | 7-14 | 8 | `AAAAMMDD` |
| Hora | 15-18 | 4 | `HHMM` |
| Bici | 19-23 | 5 | texto |
| Taller | 24-29 | 6 | texto relleno con espacios |
| Trabajo | 30-59 | 30 | texto relleno con espacios |
| Minutos | 60-62 | 3 | entero |
| Coste | 63-69 | 7 | **céntimos** sin separador decimal |

```python
anchos = [6, 8, 4, 5, 6, 30, 3, 7]
nombres = ["num", "fecha", "hora", "bici", "taller", "trabajo", "minutos", "coste"]
rev = pd.read_fwf("datos/bruto/revisiones_taller.txt", widths=anchos, names=nombres,
                  encoding="cp1252", dtype={"fecha": str, "hora": str})
rev["momento"] = pd.to_datetime(rev["fecha"] + rev["hora"], format="%Y%m%d%H%M")
rev["coste"] = rev["coste"] / 100          # los céntimos, a euros
```

Sin pandas basta con cortar la cadena: `linea[0:6]`, `linea[6:14]`… Cuidado con las posiciones: la descripción empieza en 1 y Python, en 0.

{{< practicas "5.3" >}}

## 4. XML: árboles con etiquetas

**XML** organiza los datos como un árbol de **elementos** con etiquetas de apertura y cierre, **atributos** dentro de la etiqueta y **texto**. Es verboso, pero muy estricto: un documento mal formado no se lee, y se puede **validar** contra un esquema (XSD) que diga qué elementos y tipos se admiten. Sigue presente en administraciones, banca (normas ISO 20022), factura electrónica y sistemas industriales.

En el `catalogo.xml` de BiciTuria cada `<estacion>` tiene atributos (`id`, `capacidad`) y elementos hijos, dos de ellos de otro **espacio de nombres** (`geo:lat`, `geo:long`, del vocabulario WGS84 del W3C).

La biblioteca estándar `xml.etree.ElementTree` basta para leerlo:

```python
import xml.etree.ElementTree as ET

ns = {"geo": "http://www.w3.org/2003/01/geo/wgs84_pos#"}
raiz = ET.parse("datos/bruto/catalogo.xml").getroot()
filas = []
for e in raiz.iter("estacion"):
    filas.append({"id": int(e.get("id")),
                  "capacidad": int(e.get("capacidad")),
                  "nombre": e.findtext("nombre"),
                  "lat": float(e.findtext("geo:lat", namespaces=ns))})
```

Para búsquedas más potentes se usa **{{< g "xpath" "XPath" >}}**, un lenguaje de rutas. ElementTree admite un subconjunto; la biblioteca **lxml** lo admite entero:

| Expresión XPath | Selecciona |
|---|---|
| `/catalogo/estacion` | las estaciones hijas directas de la raíz |
| `//nombre` | todos los elementos `nombre`, estén donde estén |
| `//estacion[@capacidad > 20]` | estaciones con más de 20 anclajes (filtro en el origen) |
| `//estacion[barrio='Ruzafa']/nombre/text()` | el texto del nombre de las estaciones de Ruzafa |
| `count(//estacion)` | el número de estaciones |

```python
from lxml import etree

doc = etree.parse("datos/bruto/catalogo.xml")
grandes = doc.xpath("//estacion[@capacidad > 20]/nombre/text()")
```

Cuando el XML tiene un espacio de nombres **por defecto** (como `tarifas.xml`, con `xmlns="https://bicituria.example/tarifas"`), sus elementos no se encuentran con el nombre a secas: hay que darles un prefijo en el diccionario `ns` y usarlo en la ruta (`t:abono`). Es el error más habitual con XML.

`pd.read_xml(ruta, xpath="//estacion")` convierte directamente en tabla un XML sencillo y plano. Para ficheros XML enormes, `ET.iterparse` lee elemento a elemento y permite liberar memoria con `elem.clear()`.

{{< practicas "5.4" >}}

## 5. JSON y JSON Lines

**JSON** representa objetos (`{"clave": valor}`), listas, cadenas, números, booleanos y `null`. Es el formato de casi todas las API y, a diferencia de CSV, admite **anidamiento**: en `app_sesiones.json` cada persona tiene un objeto `dispositivo` y una lista de `sesiones`, y cada sesión, una lista de `pantallas` y a veces un objeto `error`.

```python
import json

with open("datos/bruto/app_sesiones.json", encoding="utf-8") as f:
    doc = json.load(f)
personas = doc["personas"]
```

Para pasar de un árbol a una tabla se **aplana**. `pd.json_normalize` saca los objetos anidados a columnas con nombres compuestos y, con `record_path`, crea una fila por cada elemento de una lista:

```python
sesiones = pd.json_normalize(personas, record_path="sesiones",
                             meta=["usuario", ["dispositivo", "so"]], errors="ignore")
# columnas: inicio, segundos, pantallas, error.codigo, error.mensaje, usuario, dispositivo.so
pantallas = sesiones.explode("pantallas")      # una fila por pantalla visitada
```

Fíjate en dos cosas: las personas sin `dispositivo` reciben `NaN` gracias a `errors="ignore"`, y los campos opcionales (`error`) aparecen como columnas vacías en las sesiones que no los tienen.

**{{< g "jsonl" "JSON Lines" >}}** (`.jsonl`) pone un objeto JSON completo en cada línea. Como `ocupacion.jsonl`, que tiene más de 80 000 lecturas, se puede procesar línea a línea, añadir registros al final sin reescribir el fichero y repartir en trozos. Es el formato preferido para registros (*logs*), exportaciones de MongoDB y conjuntos de datos de entrenamiento:

```python
vacias = 0
with open("datos/bruto/ocupacion.jsonl", encoding="utf-8") as f:
    for linea in f:
        lectura = json.loads(linea)
        if lectura["bicis"] == 0:
            vacias += 1
# o, de golpe: pd.read_json(ruta, lines=True)
```

{{< ilustra id="ud02-jsonl" alt="Un fichero JSON con una lista hay que leerlo entero para entenderlo. En JSON Lines cada línea es un objeto completo: se puede leer de una en una y añadir al final." pie="En JSON Lines cada línea vale por sí sola." >}}

{{< practicas "5.5" >}}

## 6. Transformar y combinar datos de ficheros

Una vez leídos, los datos de ficheros se transforman con las mismas operaciones del álgebra relacional que ya conoces de SQL, ahora en pandas:

| Operación | SQL | pandas |
|---|---|---|
| Proyección | `SELECT a, b` | `df[["a", "b"]]` |
| Selección | `WHERE` | `df[df["minutos"] > 30]` o `df.query("minutos > 30")` |
| Agregación | `GROUP BY` | `df.groupby("taller")["coste"].agg(["count", "sum"])` |
| Ordenación | `ORDER BY` | `df.sort_values("coste", ascending=False)` |
| Unión (combinación) | `JOIN` | `rev.merge(estaciones, on="id", how="left")` |
| Unión de conjuntos | `UNION ALL` | `pd.concat([enero, febrero])` |
| División (partición) | — | separar en varios ficheros: `for mes, g in df.groupby(df.fecha.dt.month): …` |
| Diferencia | `EXCEPT` | `a.merge(b, how="left", indicator=True).query("_merge == 'left_only'")` |

Un ejemplo que combina tres formatos: el coste de las revisiones del taller (ancho fijo) por barrio de la última estación de cada bici (CSV de viajes y XML del catálogo). La **diferencia** responde a preguntas de control muy útiles en ETL: ¿qué días aparecen en los viajes pero no en la liquidación del banco?

```python
dias_viajes = pd.DataFrame({"fecha": pd.to_datetime(viajes["inicio"], errors="coerce").dt.normalize().dropna().unique()})
sin_liquidar = (dias_viajes.merge(liq[["fecha"]], how="left", indicator=True)
                           .query("_merge == 'left_only'"))
```

Cuando hay que mezclar muchos ficheros grandes, **DuckDB** permite consultar CSV, JSON y {{< g "parquet" "Parquet" >}} directamente con SQL, sin cargarlos antes: `duckdb.sql("SELECT origen, avg(minutos) FROM 'viajes.csv' GROUP BY origen")`. Lo usarás para paralelizar en la [UD07](/ud07-masivos-y-automatizacion/).

{{< practicas "5.6" >}}

## 7. Generar, modificar y borrar datos en ficheros

Escribir un fichero que vaya a leer otro sistema exige ponerse de acuerdo en el formato tanto como para leerlo. Las reglas básicas: **UTF-8** salvo que el destino pida otra cosa, cabecera con nombres estables, fechas en ISO 8601 (`2026-03-14T08:30:00`), punto decimal y sin índices de pandas que nadie ha pedido.

| Formato | Escribir con la biblioteca estándar | Con pandas |
|---|---|---|
| CSV | `csv.DictWriter(f, fieldnames=…)` | `df.to_csv(ruta, index=False)` |
| XML | construir con `ET.Element`/`ET.SubElement` y `ET.ElementTree(raiz).write(ruta, encoding="utf-8", xml_declaration=True)` | `df.to_xml(ruta, root_name="estaciones", row_name="estacion")` |
| JSON | `json.dump(obj, f, ensure_ascii=False, indent=2)` | `df.to_json(ruta, orient="records", force_ascii=False)` |
| JSON Lines | un `json.dumps` por línea | `df.to_json(ruta, orient="records", lines=True)` |
| Parquet | — | `df.to_parquet(ruta)` (necesita `pyarrow`) |

**Parquet** merece mención aparte: guarda los datos **por columnas**, comprimidos y con su esquema (tipos incluidos). Un año de viajes en CSV ocupa varias veces más que en Parquet, y leer dos columnas de un Parquet no obliga a leer las demás. Es el formato estándar de los lagos de datos y de Spark.

Los ficheros de texto **no se modifican en el sitio**: para cambiar o borrar registros se lee el fichero, se aplica el cambio y se **reescribe**. Para que un fallo a mitad no deje un fichero corrupto, se escribe en un temporal y se **sustituye** de golpe (la operación de renombrar es atómica en el mismo disco):

```python
import os, tempfile

def reescribir_csv(df, destino):
    carpeta = os.path.dirname(destino) or "."
    with tempfile.NamedTemporaryFile("w", dir=carpeta, suffix=".tmp", delete=False,
                                     encoding="utf-8", newline="") as tmp:
        df.to_csv(tmp, index=False)
    os.replace(tmp.name, destino)          # o todo o nada

est = pd.read_csv("salida/estaciones.csv")
est = est[est["id"] != 61]                          # borrar una estación dada de baja
est.loc[est["id"] == 12, "capacidad"] = 30          # modificar otra
reescribir_csv(est, "salida/estaciones.csv")
```

Excepciones: en JSON Lines y CSV se pueden **añadir** registros al final abriendo con `"a"`, y en XML se modifica el árbol en memoria (`elem.set()`, `elem.text = …`, `padre.remove(elem)`) antes de volver a escribirlo.

{{< practicas "5.7" >}}

## 8. Automatizar la captura de ficheros

Los ficheros no se descargan a mano cada mañana. Las **pasarelas y conectores** habituales para ficheros son:

- **Carpeta de entrada vigilada**: un proceso revisa periódicamente una carpeta (o reacciona a eventos con `watchdog`), procesa cada fichero nuevo y lo mueve a `procesados/` o `errores/`. Así nunca se procesa dos veces el mismo.
- **SFTP**: el protocolo habitual para recibir ficheros de bancos y proveedores; desde Python, con `paramiko` o con `fsspec`.
- **HTTP**: descargar ficheros publicados (datos abiertos) con `httpx`, comprobando la cabecera `Last-Modified` o un *hash* para no repetir.
- **{{< g "objetos" "Almacenamiento de objetos" >}}**: Amazon S3, Azure Blob o Google Cloud Storage, y sus equivalentes que se pueden instalar en local. Los ficheros se guardan como objetos con una clave (`bruto/banco/2026-03-14.csv`) dentro de un *bucket* y se leen por HTTP.

La biblioteca **fsspec** da una misma interfaz para todos ellos, de modo que el código de lectura no cambia al pasar del portátil a la nube; pandas la usa por debajo cuando la ruta empieza por `s3://`, `sftp://` o `https://`:

```python
import fsspec

fs = fsspec.filesystem("file")              # en la nube: fsspec.filesystem("s3")
for ruta in fs.glob("entrada/banco/*.csv"):
    procesar(ruta)
    fs.mv(ruta, ruta.replace("entrada/", "procesados/"))
```

Un registro de qué ficheros se han procesado (nombre, tamaño, *hash*, fecha y filas leídas) permite auditar la captura y hace la carga repetible sin duplicados.

{{< practicas "5.8" >}}

## 9. Confidencialidad de los ficheros generados

Un CSV con datos personales copiado en un pendrive o en una carpeta compartida es una de las fugas de datos más frecuentes. Medidas para los ficheros que genera un proceso ETL:

- **Minimizar**: no exportar columnas que el destino no necesita. Es lo primero que pide el RGPD.
- **Seudonimizar**: sustituir identificadores por códigos que no permiten volver al original sin una clave guardada aparte. Un **HMAC** con una clave secreta da siempre el mismo código para la misma persona (se puede seguir uniendo tablas) pero no se puede invertir:

  ```python
  import hmac, hashlib, os
  clave = os.environ["CLAVE_SEUDONIMOS"].encode()
  def seudonimo(uid) -> str:
      return hmac.new(clave, str(uid).encode(), hashlib.sha256).hexdigest()[:16]
  ```

- **Cifrar** el fichero entero cuando sale del sistema. Con la biblioteca `cryptography`, el método **Fernet** cifra y autentica (detecta si alguien lo ha modificado):

  ```python
  from cryptography.fernet import Fernet
  f = Fernet(os.environ["CLAVE_FICHEROS"])           # generada una vez con Fernet.generate_key()
  Path("salida/usuarios.csv.enc").write_bytes(f.encrypt(Path("salida/usuarios.csv").read_bytes()))
  ```

  La herramienta de línea de órdenes **age** hace lo mismo con claves públicas: quien genera el fichero lo cifra con la clave pública del destinatario y solo este puede abrirlo.
- **Permisos y transporte**: crear los ficheros solo legibles por su dueño (`os.umask(0o077)` o `chmod 600`), enviarlos por canales cifrados (SFTP, HTTPS) y activar el cifrado del lado del servidor en los *buckets*.
- **Claves fuera del código**: en el `.env` (y en el repositorio, solo `.env.ejemplo`), nunca junto al fichero cifrado.

Seudonimizar no es anonimizar: un fichero seudonimizado sigue siendo un dato personal y sigue sujeto al RGPD. Lo verás con más detalle en [Depuración, limpieza y clasificación de datos](https://lorenalresusta.github.io/Depuracion-Datos/).

{{< practicas "5.9" >}}

## Autoevaluación

{{< quiz >}}
- q: "Abres un CSV y ves «CamiÃ³n» donde debería poner «Camión». ¿Qué ha pasado?"
  options: ["El fichero está corrupto", "Un fichero en UTF-8 se ha leído como Latin-1 o Windows-1252", "Un fichero en Windows-1252 se ha leído como UTF-8", "Falta el separador"]
  answer: 1
  explain: "La «ó» en UTF-8 son dos bytes, y una codificación de un byte los muestra como dos caracteres. Basta con leer con encoding=\"utf-8\"."
- q: "¿Qué opción de read_csv convierte «12,50» en el número 12.5?"
  options: ["sep=\",\"", "decimal=\",\"", "thousands=\",\"", "dtype=float"]
  answer: 1
  explain: "decimal indica el carácter que separa la parte decimal; el separador de campos se da con sep."
- q: "En un fichero de ancho fijo el coste ocupa las posiciones 63-69 de la descripción. ¿Qué corte de Python le corresponde?"
  options: ["linea[63:69]", "linea[62:69]", "linea[63:70]", "linea[62:70]"]
  answer: 1
  explain: "Python empieza a contar en 0: la posición 63 es el índice 62, y el final del corte no se incluye."
- q: "¿Qué expresión XPath selecciona las estaciones con más de 20 anclajes?"
  options: ["//estacion/capacidad > 20", "//estacion[@capacidad > 20]", "/estacion(capacidad>20)", "//capacidad[estacion > 20]"]
  answer: 1
  explain: "Los corchetes filtran y la arroba indica un atributo."
- q: "¿Por qué se escribe primero en un fichero temporal y después se sustituye el original con os.replace?"
  options: ["Porque es más rápido", "Para que un fallo a mitad de escritura no deje el fichero corrupto", "Para cifrarlo", "Porque pandas no puede sobrescribir"]
  answer: 1
  explain: "El renombrado es atómico: los lectores ven el fichero viejo o el nuevo, nunca uno a medias."
- q: "Un fichero con los viajes seudonimizados con HMAC, ¿sigue siendo un dato personal?"
  options: ["No, ya es anónimo", "Sí: quien tenga la clave o datos adicionales puede reidentificar a las personas", "Solo si está en la nube", "Solo si no está cifrado"]
  answer: 1
  explain: "La seudonimización reduce el riesgo, pero el RGPD sigue considerándolo dato personal."
{{< /quiz >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud05-ficheros/ud05-juego/): quiz, parejas y caza de errores.
