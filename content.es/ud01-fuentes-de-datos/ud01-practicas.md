---
title: "UD01 · Prácticas"
weight: 2
bookToc: true
---

# UD01 · Prácticas

{{< ra "RA1:a,b,c,d,e,f" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [1.1 Inventario de fuentes de BiciTuria](#práctica-11--inventario-de-fuentes-de-bicituria) | Autónoma | ●○○ | 1,5 | RA1: a, b |
| [1.2 Los servicios de BiciTuria en marcha](#práctica-12--los-servicios-de-bicituria-en-marcha) | Guiada | ●○○ | 2 | RA1: d |
| [1.3 Un registro, cuatro formatos](#práctica-13--un-registro-cuatro-formatos) | Guiada | ●●○ | 2 | RA1: e |
| [1.4 Datos de una API y de la web](#práctica-14--datos-de-una-api-y-de-la-web) | Guiada | ●●○ | 1,5 | RA1: b, c |
| [1.5 Ficha de una fuente SCADA](#práctica-15--ficha-de-una-fuente-scada) | Autónoma | ●○○ | 0,5 | RA1: f |
| [Tarea del proyecto · Catálogo de fuentes](#tarea-del-proyecto--catálogo-de-fuentes) | Proyecto | ●○○ | 0,5 | RA1: a, b, c, d, e, f |
| **Total** | | | **8 h** | |

---

## Práctica 1.1 · Inventario de fuentes de BiciTuria

{{< practica num="1.1" tipo="Autónoma" duracion="1,5 h" nivel="1" ra="RA1: a, b" teo="1.2 1.3" entorno="Markdown · Mermaid" entrega="docs/p1_1-inventario.md" >}}

{{< teoria "1.1" >}}

#### Objetivo

Determinar la ubicación, el formato y la distribución física de cada fuente de datos de un servicio y clasificarlas por origen, naturaleza y formalidad.

#### Desarrollo

{{% steps %}}

1. **Lee** la descripción del [proyecto BiciTuria](/guia/proyecto/) y genera los datos con `bicituria.py`.
2. **Imagina el servicio real.** Además de los siete ficheros, BiciTuria tendría: la base de datos de la app (altas, pagos), la plataforma de los sensores de anclaje, el correo de atención al cliente, las grabaciones de la centralita, las fotos que manda el personal de taller, sus perfiles en redes sociales y la API meteorológica que consulta. Añade dos fuentes más que se te ocurran.
3. **Ficha de cada fuente** en una tabla: nombre, origen (SGBD, IoT, streaming, API, fichero, otro), naturaleza (estructurada, semiestructurada, no estructurada), formal o no formal, ubicación (local, nube, tercero), formato de almacenamiento, distribución física, frecuencia de actualización y volumen aproximado al año.
4. **Diagrama.** Dibuja con Mermaid un esquema de las fuentes agrupadas por ubicación, con flechas hacia un futuro almacén de datos.
5. **Riesgos.** Marca qué fuentes contienen datos personales y cuáles no deberían consultarse en horas de trabajo porque son de producción.

{{% /steps %}}

#### Lista de comprobación

- [ ] Al menos 14 fuentes con su ficha completa.
- [ ] Clasificación por origen, naturaleza y formalidad.
- [ ] Diagrama de fuentes por ubicación.
- [ ] Datos personales y fuentes de producción señalados.

---

## Práctica 1.2 · Los servicios de BiciTuria en marcha

{{< practica num="1.2" tipo="Guiada" duracion="2 h" nivel="1" ra="RA1: d" teo="1.4" entorno="Docker Compose · PostgreSQL 17 · MongoDB 8 · Redis 8" entrega="compose.yaml + docs/p1_2-servicios.md con capturas" >}}

{{< teoria "1.2" >}}

#### Objetivo

Poner en marcha las bases de datos del módulo, cargar en cada una los datos que le corresponden y comparar sus estructuras y modelos.

#### Desarrollo

{{% steps %}}

1. **Arranca** los servicios con el `compose.yaml` del [entorno](/guia/entorno/). Comprueba con `docker compose ps` que están sanos.
2. **PostgreSQL (operacional).** Crea las tablas `estaciones`, `usuarios` y `viajes` con tipos adecuados (piensa qué columna es clave primaria y cuáles son claves ajenas). Para no tropezar todavía con los errores de los datos, genera una copia limpia con `python3 bicituria.py --limpio --salida datos_limpios` y cárgala con `\copy`:

   ```sql
   \copy estaciones FROM 'datos_limpios/estaciones.csv' WITH (FORMAT csv, HEADER true)
   ```

3. **MongoDB (documentos).** Carga `incidencias.csv` como colección `avisos` con `mongoimport` (`docker compose exec mongo mongoimport ... --type csv --headerline`). Inserta a mano un aviso con un campo extra que los demás no tienen (por ejemplo, `foto: "b0123.jpg"`). ¿Te deja?
4. **Redis (clave-valor).** Guarda las bicis libres de tres estaciones con `SET estacion:1:bicis 7` y léelas. Usa `HSET` para guardar varias propiedades de una estación.
5. **Compara.** Haz una tabla con los tres sistemas: modelo de datos, esquema fijo o flexible, cómo se consulta, cómo se relacionan datos entre sí y para qué parte de BiciTuria es más adecuado cada uno.
6. **Prueba la flexibilidad.** Intenta insertar en `viajes` de PostgreSQL una fila con una columna que no existe. Compara con lo que pasó en MongoDB en el paso 3.

{{% /steps %}}

#### Lista de comprobación

- [ ] Servicios en marcha con contraseñas en `.env`.
- [ ] Tres tablas en PostgreSQL con claves y datos cargados.
- [ ] Colección de avisos en MongoDB con un documento distinto.
- [ ] Claves y hashes en Redis.
- [ ] Tabla comparativa y prueba de flexibilidad.

---

## Práctica 1.3 · Un registro, cuatro formatos

{{< practica num="1.3" tipo="Guiada" duracion="2 h" nivel="2" ra="RA1: e" teo="1.5" entorno="Python 3.12 · csv · xml.etree · json" entrega="cuadernos/p1_3-formatos.ipynb" >}}

{{< teoria "1.3" >}}

#### Objetivo

Analizar en la práctica los formatos de texto para el intercambio de datos y sus trampas.

#### Desarrollo

{{% steps %}}

1. **Convierte** las 60 estaciones de `estaciones.csv` a los otros tres formatos solo con la biblioteca estándar: ancho fijo (decide tú las anchuras), XML (como `catalogo.xml`) y JSON (una lista de objetos). Compara los tamaños en bytes.
2. **Ida y vuelta.** Vuelve a leer cada formato y comprueba que obtienes exactamente los mismos datos. ¿En cuál se pierde el tipo (número o texto) de la capacidad?
3. **Trampas del CSV.** Crea un CSV con un nombre de estación que contenga una coma, otro con comillas y otro con un salto de línea. Ábrelo con el módulo `csv` y con `line.split(",")`. Explica la diferencia.
4. **Trampas de la codificación.** Guarda `estaciones.csv` en Latin-1 (`encoding="latin-1"`) y ábrelo como UTF-8. ¿Qué pasa con «Río»? ¿Y al revés?
5. **Trampas regionales.** Escribe un CSV «a la española» (punto y coma como separador, coma decimal y fechas `dd/mm/aaaa`) y léelo correctamente con `pd.read_csv` usando `sep`, `decimal` y `dayfirst`.
6. **Validación.** Escribe un JSON Schema para una estación y valida con la biblioteca `jsonschema` el JSON del paso 1 y otro con un error a propósito.

{{% /steps %}}

#### Lista de comprobación

- [ ] Las estaciones en cuatro formatos con sus tamaños.
- [ ] Ida y vuelta comprobada.
- [ ] Trampas de CSV, codificación y formato regional resueltas.
- [ ] Validación con JSON Schema.

---

## Práctica 1.4 · Datos de una API y de la web

{{< practica num="1.4" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA1: b, c" teo="1.3 1.6" entorno="Python 3.12 · requests · pandas" entrega="cuadernos/p1_4-api-web.ipynb" >}}

{{< teoria "1.4" >}}

#### Objetivo

Extraer datos de fuentes externas de distinta naturaleza: una API REST pública, un portal de datos enlazados y una página pensada para personas.

#### Desarrollo

{{% steps %}}

1. **API REST.** Usa la API gratuita y sin clave de [Open-Meteo](https://open-meteo.com/en/docs) para descargar la temperatura y la lluvia por horas de los últimos 7 días en las coordenadas de la estación 1. Convierte la respuesta JSON en un *DataFrame* y compárala con el formato de `tiempo.json`.
2. **Buenas maneras.** Añade un tiempo máximo de espera (`timeout`), comprueba el código de estado y gestiona los errores. Lee las condiciones de uso de la API: ¿cuántas peticiones al día permite gratis?
3. **Datos enlazados.** Abre en el navegador la ficha de Wikidata de tu ciudad y busca su identificador (Q…). Descarga sus datos en JSON desde `https://www.wikidata.org/wiki/Special:EntityData/Qxxx.json` y extrae la población. Fíjate en cómo cada propiedad es a su vez un identificador (P1082).
4. **Página para personas.** Elige una página pública con una tabla (por ejemplo, la de los barrios de tu ciudad en Wikipedia) y extráela con `pd.read_html`. Revisa antes su `robots.txt` y sus condiciones.
5. **Compara** las tres fuentes: estructura, estabilidad (¿qué pasa si cambia el diseño?), legalidad y esfuerzo de extracción.

{{% /steps %}}

#### Lista de comprobación

- [ ] Datos de Open-Meteo en un *DataFrame* con control de errores.
- [ ] Población extraída de Wikidata.
- [ ] Tabla extraída de una página web tras revisar sus condiciones.
- [ ] Comparación razonada de las tres fuentes.

---

## Práctica 1.5 · Ficha de una fuente SCADA

{{< practica num="1.5" tipo="Autónoma" duracion="0,5 h" nivel="1" ra="RA1: f" teo="1.7" entorno="Python 3.12 · pandas" entrega="docs/p1_5-scada.md" >}}

{{< teoria "1.5" >}}

#### Objetivo

Determinar el formato y la utilidad de los datos de un sistema SCADA aplicado a IoT.

#### Desarrollo

Considera `ocupacion.jsonl` como la salida del histórico SCADA de los anclajes de BiciTuria. Carga las lecturas con pandas y redacta una ficha con: variables medidas y unidades, frecuencia, volumen por día y por año si se instalaran sensores en las 60 estaciones con una lectura por minuto, qué campo falta para cumplir el formato típico de una variable SCADA (identificador, marca de tiempo, valor y calidad), cuántas lecturas parecen de calidad mala (vacías o negativas) y tres usos de estos datos para el aprendizaje automático.

---

## Tarea del proyecto · Catálogo de fuentes

{{< practica etiqueta="Proyecto" num="UD01" tipo="Proyecto" duracion="0,5 h" nivel="1" ra="RA1: a, b, c, d, e, f" teo="1.2 1.3" entorno="Markdown · Docker Compose" entrega="docs/fuentes.md + compose.yaml" >}}

{{< teoria "1.P" >}}

Crea `docs/fuentes.md`, el catálogo de fuentes de BiciTuria que usarás todo el módulo: una sección por fuente con su ficha (de la práctica 1.1), el sistema donde la has cargado (práctica 1.2) y un ejemplo de registro en su formato real. Deja en el repositorio el `compose.yaml`, el `.env.ejemplo` y un `README.md` con los pasos para levantar los servicios y cargar los datos desde cero.
