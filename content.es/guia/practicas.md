---
title: "Prácticas y evaluación"
weight: 7
bookToc: true
---

# Cómo son las prácticas y la evaluación

## Tipos de práctica

| Tipo | Cómo es | Qué se valora |
|---|---|---|
| **Guiada** | pasos detallados; aprendes la técnica | que funcione y que entiendas lo que has hecho |
| **Autónoma** | un enunciado y unos requisitos; decides tú cómo | diseño, código limpio y conclusiones |
| **Reto** | un problema abierto, a veces con trampas escondidas en los datos | razonamiento y explicación de la solución |
| **Proyecto** | la tarea de BiciTuria de cada unidad | integración con lo anterior y documentación |

Cada práctica tiene una ficha con su duración, dificultad (●○○ a ●●●), los criterios de evaluación que trabaja y qué se entrega. Al principio de cada práctica tienes los apartados de teoría que necesitas, y al final de cada apartado de teoría, las prácticas donde se aplica.

## Qué debe tener una entrega

- Un **script de Python** (`src/bicituria/etl/...py`) o un cuaderno que se ejecuta de principio a fin sin errores, y los ficheros SQL (`sql/...sql`) cuando la práctica es de base de datos.
- Un `README.md` con los servicios de Docker que hacen falta (`docker compose up -d`) y cómo se ejecuta todo.
- Las credenciales en un `.env` fuera del repositorio; en el repositorio, un `.env.ejemplo` sin valores reales.
- Una comprobación del resultado: recuento de filas cargadas, consultas de control o capturas.

> [!CAUTION]
> Nunca subas a un repositorio datos personales reales, claves de API ni contraseñas. Los datos de BiciTuria son sintéticos precisamente para que puedas compartirlos sin riesgo. Las credenciales van en un fichero `.env` que está en `.gitignore`.

## Evaluación

La nota de cada RA sale de las prácticas, de la tarea del proyecto y de una prueba práctica. El peso de cada RA es proporcional a las horas en que se trabaja:

| RA | Peso |
|---|--:|
| RA1 · Tipología de las fuentes | 14 % |
| RA2 · Extraer de relacionales | 16 % |
| RA3 · Cargar en relacionales | 16 % |
| RA4 · Extraer de NoSQL | 10 % |
| RA5 · Cargar en NoSQL | 10 % |
| RA6 · Extraer de ficheros | 10 % |
| RA7 · Generar ficheros | 10 % |
| RA8 · Otras fuentes: web semántica e IoT | 14 % |

Dentro de cada RA: **prácticas 40 %**, **tarea del proyecto 20 %** y **prueba práctica 40 %**. Para superar el módulo hay que tener aprobados todos los RA.

> [!NOTE]
> El uso de asistentes de IA (que, al fin y al cabo, son el objeto de estudio de este curso) está permitido si se declara en el `README.md` qué se les pidió y se sabe explicar cada línea en la revisión. Un cuaderno que funciona pero que no sabes defender no se da por bueno.
