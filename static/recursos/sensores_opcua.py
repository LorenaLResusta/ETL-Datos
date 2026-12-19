#!/usr/bin/env python3
"""Servidor OPC UA simulado con los sensores de anclajes de BiciTuria (UD06).

Reproduce ocupacion.jsonl acelerado: cada segundo real avanza una hora de datos.
Publica, para cada estación con sensor, las variables Bicis, Anclajes y
BateriaSensor con historial activado, como lo haría el SCADA de una instalación.

    python sensores_opcua.py --datos datos/bruto
    Punto de conexión: opc.tcp://127.0.0.1:4840/bicituria/

Solo para el aula: sin cifrado ni usuarios. Un servidor real usa
certificados y la política de seguridad Basic256Sha256 o superior.
"""
import argparse
import asyncio
import json
from collections import defaultdict
from pathlib import Path

from asyncua import Server, ua

URI = "https://bicituria.example/scada"


async def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--datos", default="datos/bruto")
    p.add_argument("--puerto", type=int, default=4840)
    p.add_argument("--intervalo", type=float, default=1.0, help="segundos reales por hora de datos")
    a = p.parse_args()

    lecturas = defaultdict(list)
    with open(Path(a.datos) / "ocupacion.jsonl", encoding="utf-8") as f:
        for linea in f:
            r = json.loads(linea)
            lecturas[r["estacion"]].append(r)

    servidor = Server()
    await servidor.init()
    servidor.set_endpoint(f"opc.tcp://127.0.0.1:{a.puerto}/bicituria/")
    servidor.set_server_name("SCADA simulado de BiciTuria")
    servidor.set_security_policy([ua.SecurityPolicyType.NoSecurity])
    idx = await servidor.register_namespace(URI)

    raiz = await servidor.nodes.objects.add_folder(idx, "BiciTuria")
    variables = {}
    for est in sorted(lecturas):
        nodo = await raiz.add_object(idx, f"Estacion_{est:02d}")
        await (await nodo.add_property(idx, "Id", est)).set_writable(False)
        vs = {}
        for nombre, valor in (("Bicis", 0), ("Anclajes", 0), ("BateriaSensor", 100.0), ("Hora", "")):
            v = await nodo.add_variable(idx, nombre, valor)
            if nombre != "Hora":
                await servidor.historize_node_data_change(v, period=None, count=1000)
            vs[nombre] = v
        variables[est] = vs

    print(f"Servidor OPC UA en opc.tcp://127.0.0.1:{a.puerto}/bicituria/ con {len(variables)} estaciones. Ctrl+C para parar.")
    async with servidor:
        paso = 0
        while True:
            for est, vs in variables.items():
                serie = lecturas[est]
                r = serie[paso % len(serie)]
                await vs["Bicis"].write_value(r["bicis"])
                await vs["Anclajes"].write_value(r["anclajes"])
                await vs["BateriaSensor"].write_value(float(r["bateria_sensor"]))
                await vs["Hora"].write_value(r["ts"])
            paso += 1
            await asyncio.sleep(a.intervalo)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
