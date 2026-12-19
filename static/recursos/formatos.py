#!/usr/bin/env python3
"""Genera ficheros «difíciles» de BiciTuria para la UD05 de ETL.

Parte de los ficheros que crea bicituria.py y escribe en la misma carpeta:

- liquidaciones_banco.csv  Windows-1252, separador «;», coma decimal, cabecera
                           con tres líneas de texto y una línea de total.
- revisiones_taller.txt    ancho fijo en cp1252, como lo exporta el taller.
- tarifas.xml              XML con espacio de nombres y precios por abono.
- app_sesiones.json        JSON anidado: personas con listas de sesiones.

Solo usa la biblioteca estándar. Uso:

    python formatos.py --datos datos/bruto
"""
import argparse
import csv
import json
import random
from datetime import datetime, timedelta
from pathlib import Path


def liquidaciones(datos: Path, rnd: random.Random) -> None:
    precio = {"anual": 0.0, "mensual": 0.0, "ocasional": 1.5}
    abonos = {}
    with open(datos / "usuarios.csv", encoding="utf-8", newline="") as f:
        for fila in csv.DictReader(f):
            abonos[fila["id"]] = fila["abono"]
    dias = {}
    with open(datos / "viajes.csv", encoding="utf-8", newline="") as f:
        for fila in csv.DictReader(f):
            dia = fila["inicio"][:10]
            if len(dia) != 10 or dia[4] != "-":
                continue  # viajes con fecha en otro formato (errores a propósito)
            abono = abonos.get(fila["usuario"], "ocasional")
            try:
                minutos = float(fila["minutos"])
            except ValueError:
                minutos = 0.0
            extra = max(0.0, minutos - 30) * 0.05
            d = dias.setdefault(dia, [0, 0.0])
            d[0] += 1
            d[1] += precio.get(abono, 1.5) + extra
    with open(datos / "liquidaciones_banco.csv", "w", encoding="cp1252", newline="") as f:
        f.write("Entidad: Banco Ficticio del Turia S.A.\r\n")
        f.write("Cliente: BiciTuria · Liquidación diaria de cobros con tarjeta\r\n")
        f.write("\r\n")
        f.write("Fecha;Nº operaciones;Importe (€);Comisión (€);Neto (€)\r\n")
        total = 0.0
        for dia in sorted(dias):
            n, importe = dias[dia]
            comision = round(importe * 0.012 + 0.05 * rnd.random(), 2)
            neto = importe - comision
            total += neto
            fecha = datetime.strptime(dia, "%Y-%m-%d").strftime("%d/%m/%Y")
            linea = [fecha, str(n), f"{importe:.2f}", f"{comision:.2f}", f"{neto:.2f}"]
            f.write(";".join(x.replace(".", ",") for x in linea) + "\r\n")
        f.write(f"TOTAL;;;;{total:.2f}".replace(".", ",") + "\r\n")


def revisiones(datos: Path, rnd: random.Random) -> None:
    trabajos = ["Cambio de pastillas de freno", "Ajuste de cambio", "Revisión general",
                "Sustitución de cámara", "Cambio de sillín", "Batería del candado",
                "Reparación de anclaje", "Engrase de cadena"]
    talleres = ["NORTE", "SUR", "CENTRO"]
    inicio = datetime(2026, 1, 2, 8, 0)
    with open(datos / "revisiones_taller.txt", "w", encoding="cp1252", newline="") as f:
        for n in range(1, 1201):
            fecha = inicio + timedelta(hours=rnd.randint(0, 24 * 360))
            bici = f"B{rnd.randint(1, 600):04d}"
            taller = rnd.choice(talleres)
            trabajo = rnd.choice(trabajos)
            minutos = rnd.choice([15, 20, 30, 45, 60, 90])
            coste = rnd.choice([0, 4.5, 8.9, 12.0, 19.95, 35.0])
            # Columnas: nº(6) fecha(8) hora(4) bici(5) taller(6) trabajo(30) minutos(3) coste céntimos(7)
            f.write(f"{n:06d}{fecha:%Y%m%d}{fecha:%H%M}{bici:<5}{taller:<6}"
                    f"{trabajo[:30]:<30}{minutos:03d}{round(coste * 100):07d}\r\n")


def tarifas(datos: Path) -> None:
    ns = "https://bicituria.example/tarifas"
    filas = [("anual", "Abono anual", "39.90", "30", "0.05"),
             ("mensual", "Abono mensual", "6.50", "30", "0.05"),
             ("ocasional", "Viaje suelto", "1.50", "30", "0.10")]
    lineas = ['<?xml version="1.0" encoding="UTF-8"?>',
              f'<tarifas xmlns="{ns}" vigencia="2026-01-01" moneda="EUR">']
    for clave, nombre, precio, incluidos, extra in filas:
        lineas += [f'  <abono clave="{clave}">',
                   f"    <nombre>{nombre}</nombre>",
                   f'    <precio unidad="periodo">{precio}</precio>',
                   f"    <minutosIncluidos>{incluidos}</minutosIncluidos>",
                   f'    <minutoExtra unidad="minuto">{extra}</minutoExtra>',
                   "  </abono>"]
    lineas.append("</tarifas>")
    (datos / "tarifas.xml").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def sesiones(datos: Path, rnd: random.Random) -> None:
    sistemas = ["android", "ios", "web"]
    personas = []
    for uid in range(1, 801):
        lista = []
        for _ in range(rnd.randint(0, 6)):
            t = datetime(2026, 1, 1) + timedelta(minutes=rnd.randint(0, 525000))
            s = {"inicio": t.isoformat(timespec="seconds"),
                 "segundos": rnd.randint(5, 900),
                 "pantallas": rnd.sample(["mapa", "reserva", "pago", "perfil", "avisos"], rnd.randint(1, 4))}
            if rnd.random() < 0.1:
                s["error"] = {"codigo": rnd.choice([401, 404, 500]), "mensaje": "fallo al cargar"}
            lista.append(s)
        persona = {"usuario": uid, "dispositivo": {"so": rnd.choice(sistemas),
                                                   "version": f"{rnd.randint(3, 5)}.{rnd.randint(0, 9)}"},
                   "sesiones": lista}
        if rnd.random() < 0.05:
            del persona["dispositivo"]
        personas.append(persona)
    with open(datos / "app_sesiones.json", "w", encoding="utf-8") as f:
        json.dump({"exportado": "2026-12-31T23:59:00", "personas": personas}, f, ensure_ascii=False, indent=1)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--datos", default="datos/bruto", help="carpeta con los ficheros de bicituria.py")
    p.add_argument("--semilla", type=int, default=2026)
    a = p.parse_args()
    datos = Path(a.datos)
    if not (datos / "viajes.csv").exists():
        raise SystemExit(f"No encuentro {datos / 'viajes.csv'}: ejecuta antes bicituria.py")
    rnd = random.Random(a.semilla)
    liquidaciones(datos, rnd)
    revisiones(datos, rnd)
    tarifas(datos)
    sesiones(datos, rnd)
    print("Generados en", datos, ": liquidaciones_banco.csv, revisiones_taller.txt, tarifas.xml, app_sesiones.json")


if __name__ == "__main__":
    main()
