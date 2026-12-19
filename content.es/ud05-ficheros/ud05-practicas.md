---
title: "UD05 · Prácticas"
weight: 2
bookToc: true
---

# UD05 · Prácticas

{{< ra "RA6:a,b,c,d" "RA7:a,b,c,d,e" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [5.1 Ficheros difíciles: inventario y lectura](#práctica-51--ficheros-difíciles-inventario-y-lectura) | Guiada | ●○○ | 2 | RA6: b, c; RA7: b |
| [5.2 Ancho fijo y XML con XPath](#práctica-52--ancho-fijo-y-xml-con-xpath) | Guiada | ●●○ | 2 | RA6: c, d |
| [5.3 JSON anidado y JSON Lines](#práctica-53--json-anidado-y-json-lines) | Guiada | ●●○ | 1,5 | RA6: c, d |
| [5.4 Transformar y combinar formatos](#práctica-54--transformar-y-combinar-formatos) | Autónoma | ●●○ | 1,5 | RA6: d |
| [5.5 Generar y modificar ficheros](#práctica-55--generar-y-modificar-ficheros) | Guiada | ●●○ | 1,5 | RA7: c, d |
| [5.6 Captura automática de ficheros](#práctica-56--captura-automática-de-ficheros) | Autónoma | ●●○ | 1 | RA6: a, b; RA7: a, b |
| [5.7 Ficheros confidenciales](#práctica-57--ficheros-confidenciales) | Guiada | ●●○ | 1 | RA7: e |
| [Tarea del proyecto · Ficheros de entrada y salida](#tarea-del-proyecto--ficheros-de-entrada-y-salida) | Proyecto | ●●○ | 0,5 | RA6: a, c, d; RA7: c, d, e |
| **Total** | | | **11 h** | |

---

## Práctica 5.1 · Ficheros difíciles: inventario y lectura

{{< practica num="5.1" tipo="Guiada" duracion="2 h" nivel="1" ra="RA6: b, c; RA7: b" teo="5.1 5.2" entorno="Python 3.12 · pandas · charset-normalizer" entrega="src/bicituria/etl/ficheros.py + docs/p5_1-ficheros.md" >}}

{{< teoria "5.1" >}}

#### Objetivo

Determinar la ubicación, el formato, la codificación y la distribución de varios ficheros de intercambio y leerlos con los tipos correctos.

#### Desarrollo

{{% steps %}}

1. **Genera los ficheros.** Descarga `formatos.py` (en la teoría) y ejecútalo después de `bicituria.py`: `python formatos.py --datos datos/bruto`.
2. **Inventario.** Para cada fichero de `datos/bruto/` anota en `docs/p5_1-ficheros.md`: formato real (no la extensión), codificación (con `file -i` y con `charset-normalizer`), separador, fin de línea, si tiene cabecera o pie, número de registros y tamaño.
3. **El error a propósito.** Lee `liquidaciones_banco.csv` con `pd.read_csv(ruta)` sin opciones. Copia el error o el resultado extraño y explica qué ha fallado.
4. **Lectura buena.** Escribe en `ficheros.py` la función `leer_liquidaciones(ruta) -> DataFrame` con codificación, separador, decimales, cabecera y pie correctos, columnas renombradas y fechas como fecha. Comprueba con `dtypes` y que la suma de `neto` coincide con la línea `TOTAL`.
5. **Sin pandas.** Repite la lectura con el módulo `csv` y compara el tiempo y la memoria (`tracemalloc`) con pandas.
6. **Por trozos.** Calcula los minutos totales por estación de origen de `viajes.csv` leyendo en trozos de 20 000 filas y comprueba que da lo mismo que leyéndolo entero.

{{% /steps %}}

#### Lista de comprobación

- [ ] Inventario completo de los ficheros con su codificación.
- [ ] Explicación del error de la lectura ingenua.
- [ ] Función de lectura con tipos correctos y total comprobado.
- [ ] Comparación `csv` frente a pandas y lectura por trozos.

---

## Práctica 5.2 · Ancho fijo y XML con XPath

{{< practica num="5.2" tipo="Guiada" duracion="2 h" nivel="2" ra="RA6: c, d" teo="5.3 5.4" entorno="Python 3.12 · pandas · lxml" entrega="src/bicituria/etl/ficheros.py" >}}

{{< teoria "5.2" >}}

#### Objetivo

Acceder a datos de ficheros de ancho fijo y XML con métodos de lectura de Python y filtrarlos en el propio documento.

#### Desarrollo

{{% steps %}}

1. **Ancho fijo con pandas.** Escribe `leer_revisiones(ruta)` con `read_fwf` a partir de la descripción del registro de la teoría. Convierte fecha y hora en un único campo y el coste a euros.
2. **Ancho fijo a mano.** Escribe una versión que corte cada línea con índices y valide que todas miden 69 caracteres; las que no, al fichero `errores/revisiones.txt`.
3. **Catálogo XML.** Lee `catalogo.xml` con ElementTree a una lista de diccionarios y después con `pd.read_xml`. ¿Qué pasa con `geo:lat` en cada caso?
4. **XPath.** Con lxml, obtén: (a) los nombres de las estaciones de Ruzafa; (b) cuántas estaciones hay por encima de 20 anclajes; (c) la capacidad total de El Carmen con `sum()`; (d) la estación más al norte. Escribe al lado lo que tardaría hacerlo en pandas.
5. **Espacio de nombres por defecto.** Lee `tarifas.xml` y obtén el precio y los minutos incluidos de cada abono. Primero sin prefijos (verás que no encuentra nada) y después con el diccionario de espacios de nombres.
6. **Validación (ampliación).** Escribe un XSD sencillo para `tarifas.xml` y valida el fichero con `lxml.etree.XMLSchema`. Estropea un precio y comprueba que falla.

{{% /steps %}}

#### Lista de comprobación

- [ ] Lectura de ancho fijo con pandas y a mano con control de errores.
- [ ] Catálogo leído con ElementTree y con pandas.
- [ ] Cuatro consultas XPath resueltas en el origen.
- [ ] Tarifas leídas con su espacio de nombres.

---

## Práctica 5.3 · JSON anidado y JSON Lines

{{< practica num="5.3" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA6: c, d" teo="5.5" entorno="Python 3.12 · pandas" entrega="cuadernos/p5_3-json.ipynb" >}}

{{< teoria "5.3" >}}

#### Objetivo

Leer datos JSON anidados y en JSON Lines y convertirlos en tablas con las que se pueda trabajar.

#### Desarrollo

{{% steps %}}

1. **Explora** `app_sesiones.json`: profundidad máxima, claves que no aparecen siempre y cuántas personas no tienen `dispositivo`.
2. **Aplana** con `json_normalize`: una tabla de personas (usuario, sistema, versión) y otra de sesiones (una fila por sesión con su usuario).
3. **Explota** las pantallas y calcula qué porcentaje de sesiones llega a la pantalla `pago`, por sistema operativo.
4. **Errores.** Filtra las sesiones con error y agrupa por código. ¿Algún sistema operativo falla más?
5. **`tiempo.json`.** Lee solo la lista `datos` y conviértela en una tabla con la hora como índice. Comprueba que no faltan horas.
6. **JSON Lines.** Recorre `ocupacion.jsonl` línea a línea y cuenta las horas con la estación vacía y llena para cada estación. Después hazlo con `pd.read_json(lines=True)` y compara la memoria usada.

{{% /steps %}}

#### Lista de comprobación

- [ ] Estructura del JSON documentada.
- [ ] Tablas de personas y sesiones aplanadas.
- [ ] Análisis de pantallas y errores.
- [ ] Lectura de JSON Lines línea a línea y con pandas.

---

## Práctica 5.4 · Transformar y combinar formatos

{{< practica num="5.4" tipo="Autónoma" duracion="1,5 h" nivel="2" ra="RA6: d" teo="5.6" entorno="Python 3.12 · pandas · DuckDB" entrega="cuadernos/p5_4-combinar.ipynb" >}}

{{< teoria "5.4" >}}

#### Objetivo

Aplicar proyecciones, selecciones, agregaciones, ordenaciones, uniones, divisiones y diferencias a datos que vienen de ficheros de formatos distintos.

#### Desarrollo

{{% steps %}}

1. **Proyección y selección.** De las revisiones, solo las del taller Norte con coste mayor que cero, con bici, fecha y coste.
2. **Agregación y ordenación.** Coste y minutos totales por taller y mes, de más a menos coste.
3. **Unión.** Para cada revisión, el barrio de la última estación en la que se dejó esa bici antes de la revisión (viajes CSV + catálogo XML). Pista: `merge_asof`.
4. **Diferencia.** Días con viajes que no aparecen en la liquidación del banco, y bicis que aparecen en el taller pero nunca en los viajes. ¿Qué significaría cada caso en la realidad?
5. **División.** Separa las revisiones en un fichero por taller.
6. **Con SQL.** Resuelve los apartados 2 y 4 con DuckDB consultando directamente los ficheros (para el ancho fijo, carga antes el DataFrame) y compara el código.

{{% /steps %}}

#### Lista de comprobación

- [ ] Las siete operaciones aplicadas a datos de ficheros.
- [ ] Unión entre tres formatos distintos.
- [ ] Diferencias interpretadas.
- [ ] Comparación pandas frente a DuckDB.

---

## Práctica 5.5 · Generar y modificar ficheros

{{< practica num="5.5" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA7: c, d" teo="5.7" entorno="Python 3.12 · pandas · pyarrow · lxml" entrega="src/bicituria/etl/ficheros.py + salida/" >}}

{{< teoria "5.5" >}}

#### Objetivo

Generar ficheros de intercambio en varios formatos y modificar y borrar datos en ellos sin corromperlos.

#### Desarrollo

{{% steps %}}

1. **CSV para el ayuntamiento.** Genera `salida/estaciones.csv` en UTF-8, coma, punto decimal, sin índice, con `id, nombre, barrio, lat, lon, capacidad`.
2. **XML para el proveedor de mapas.** Genera `salida/estaciones.xml` con ElementTree: cada estación con atributos `id` y `capacidad`, hijos `nombre` y `barrio` y la posición en el espacio de nombres `geo`. Valídalo abriéndolo con lxml.
3. **JSON para la app.** Genera `salida/estaciones.json` con la lista de estaciones y, dentro de cada una, las 3 estaciones de destino más frecuentes. Y `salida/viajes_marzo.jsonl` con los viajes de marzo.
4. **Parquet.** Guarda los viajes limpios en `salida/viajes.parquet` y compara tamaño y tiempo de lectura de dos columnas con el CSV.
5. **Modificar y borrar.** Escribe `reescribir_csv()` con fichero temporal y `os.replace`. Úsala para dar de baja la estación 61 (si existe) y cambiar la capacidad de la 12. Haz lo mismo en el XML editando el árbol.
6. **Añadir.** Añade al JSON Lines los viajes del 1 de abril sin reescribir el fichero.

{{% /steps %}}

#### Lista de comprobación

- [ ] CSV, XML, JSON, JSON Lines y Parquet generados y comprobados.
- [ ] Comparación de tamaño CSV frente a Parquet.
- [ ] Modificación y borrado con escritura atómica en CSV y XML.
- [ ] Registros añadidos a JSON Lines.

---

## Práctica 5.6 · Captura automática de ficheros

{{< practica num="5.6" tipo="Autónoma" duracion="1 h" nivel="2" ra="RA6: a, b; RA7: a, b" teo="5.8" entorno="Python 3.12 · fsspec · (opcional) AWS Academy S3" entrega="src/bicituria/etl/captura.py" >}}

{{< teoria "5.6" >}}

#### Objetivo

Configurar una pasarela que recoja automáticamente los ficheros de entrada y los deje procesados o apartados.

#### Desarrollo

{{% steps %}}

1. **Carpetas.** Crea `entrada/banco/`, `procesados/banco/` y `errores/banco/`.
2. **Captura.** Escribe `captura.py`: busca con fsspec los CSV de `entrada/banco/`, calcula su *hash* SHA-256, los procesa con `leer_liquidaciones()`, guarda el resultado en Parquet y mueve el original a `procesados/` o, si falla, a `errores/` con un fichero `.motivo`.
3. **Registro.** Guarda en `registro_capturas.csv` nombre, *hash*, tamaño, filas leídas, fecha y resultado. Si llega otra vez un fichero con el mismo *hash*, no se procesa.
4. **Prueba.** Copia la liquidación tres veces con nombres distintos y una versión estropeada. Ejecuta y comprueba el registro.
5. **En la nube (opcional).** En AWS Academy Learner Lab, crea un *bucket* S3, sube la liquidación y ejecuta la misma captura cambiando solo el sistema de ficheros a `s3`. Documenta qué ha cambiado.

{{% /steps %}}

#### Lista de comprobación

- [ ] Captura con carpetas de entrada, procesados y errores.
- [ ] Registro con *hash* que evita duplicados.
- [ ] Prueba con ficheros repetidos y erróneos.

---

## Práctica 5.7 · Ficheros confidenciales

{{< practica num="5.7" tipo="Guiada" duracion="1 h" nivel="2" ra="RA7: e" teo="5.9" entorno="Python 3.12 · cryptography · age" entrega="src/bicituria/etl/proteger.py + docs/p5_7-confidencialidad.md" >}}

{{< teoria "5.7" >}}

#### Objetivo

Garantizar la confidencialidad de la información en los ficheros generados.

#### Desarrollo

{{% steps %}}

1. **Minimiza.** Prepara una exportación de viajes para una universidad que estudia la movilidad: decide qué columnas sobran y justifícalo.
2. **Seudonimiza** el usuario con HMAC-SHA256 y una clave en el `.env`. Comprueba que la misma persona tiene siempre el mismo código y que sin la clave no se puede recalcular.
3. **Cifra** el fichero con Fernet y descífralo. Modifica un byte del fichero cifrado y comprueba que el descifrado falla.
4. **age.** Genera un par de claves con `age-keygen`, cifra el fichero para esa clave pública y descífralo. ¿Qué ventaja tiene frente a Fernet para enviar el fichero a otra organización?
5. **Permisos.** Haz que los ficheros generados solo sean legibles por su dueño y compruébalo con `ls -l`.
6. **Informe** con las medidas, qué riesgo cubre cada una y dónde se guardan las claves. Ninguna clave real en el repositorio.

{{% /steps %}}

#### Lista de comprobación

- [ ] Exportación minimizada y seudonimizada.
- [ ] Cifrado y descifrado con Fernet y comprobación de integridad.
- [ ] Cifrado con clave pública con age.
- [ ] Permisos restringidos e informe sin claves en el repositorio.

---

## Tarea del proyecto · Ficheros de entrada y salida

{{< practica etiqueta="Proyecto" num="UD05" tipo="Proyecto" duracion="0,5 h" nivel="2" ra="RA6: a, c, d; RA7: c, d, e" teo="5.7 5.8" entorno="Python 3.12 · pandas · pyarrow" entrega="src/bicituria/etl/ficheros.py y los Parquet de salida" >}}

{{< teoria "5.P" >}}

Completa `src/bicituria/etl/ficheros.py` con una función por fichero de entrada (liquidaciones, revisiones, catálogo, tarifas, sesiones, tiempo y ocupación) que devuelva un *DataFrame* con nombres de columna en minúscula y tipos correctos, y una función `exportar()` que deje en `datos/procesado/` un Parquet por tabla y, para los socios externos, el CSV de estaciones y la exportación de viajes seudonimizada y cifrada. Añade al `README.md` el diccionario de datos de cada fichero de salida.
