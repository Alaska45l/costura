"""Genera un sector geométrico ficticio en el formato nativo de Seamly2D."""

import argparse
import math
from pathlib import Path
import xml.etree.ElementTree as ET


def construir_sector(radio_cm: float) -> ET.ElementTree:
    patron = ET.Element("pattern")
    ET.SubElement(patron, "version").text = "0.7.6"
    ET.SubElement(patron, "unit").text = "cm"
    ET.SubElement(patron, "description").text = "Sector de 90 grados con dimensiones ficticias de ensayo."
    ET.SubElement(patron, "measurements")
    variables = ET.SubElement(patron, "variables")
    ET.SubElement(variables, "variable", name="#Radio", formula=str(radio_cm),
                  description="Radio geométrico ficticio en cm.")
    ET.SubElement(variables, "variable", name="#Margen", formula="0.7",
                  description="Margen de costura ficticio en cm.")

    bloque = ET.SubElement(patron, "draftBlock", name="Sector didáctico")
    calculo = ET.SubElement(bloque, "calculation")
    ET.SubElement(calculo, "point", id="1", name="O", type="single", x="2", y="12",
                  mx="0.2", my="0.2")
    for identificador, nombre, angulo in (("2", "N", "90"), ("3", "E", "0")):
        ET.SubElement(calculo, "point", id=identificador, name=nombre, type="endLine",
                      basePoint="1", angle=angulo, length="#Radio",
                      lineType="solidLine", lineColor="black", mx="0.2", my="0.2")
    ET.SubElement(calculo, "arc", id="4", type="simple", center="1", radius="#Radio",
                  angle1="0", angle2="90", penStyle="solidLine", color="black")

    modelado = ET.SubElement(bloque, "modeling")
    for identificador, origen in (("5", "1"), ("6", "2"), ("8", "3")):
        ET.SubElement(modelado, "point", id=identificador, idObject=origen,
                      type="modeling", inUse="true", mx="0.2", my="0.2")
    ET.SubElement(modelado, "arc", id="7", idObject="4", type="modeling", inUse="true")

    piezas = ET.SubElement(bloque, "pieces")
    pieza = ET.SubElement(piezas, "piece", id="9", version="2", name="Sector90",
                         closed="1", mx="0", my="0", seamAllowance="true",
                         width="#Margen", inLayout="true")
    nodos = ET.SubElement(pieza, "nodes")
    ET.SubElement(nodos, "node", idObject="5", type="NodePoint")
    ET.SubElement(nodos, "node", idObject="6", type="NodePoint")
    # El arco se definió de E a N. El contorno recorre O, N, arco invertido, E y O.
    ET.SubElement(nodos, "node", idObject="7", type="NodeArc", reverse="1")
    ET.SubElement(nodos, "node", idObject="8", type="NodePoint")
    ET.SubElement(bloque, "groups")
    ET.SubElement(bloque, "images")
    ET.indent(patron, space="  ")
    return ET.ElementTree(patron)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("salida", type=Path, help="Ruta a un archivo .sm2d nuevo.")
    parser.add_argument("--radio-cm", type=float, default=6.0, help="Radio ficticio en cm. Predeterminado: 6.")
    opciones = parser.parse_args(argv)
    if not math.isfinite(opciones.radio_cm) or opciones.radio_cm <= 0:
        parser.error("El radio debe ser positivo y finito.")
    if opciones.salida.suffix.lower() != ".sm2d":
        parser.error("La salida debe tener extensión .sm2d.")

    patron = construir_sector(opciones.radio_cm)
    try:
        with opciones.salida.open("xb") as archivo:
            patron.write(archivo, encoding="utf-8", xml_declaration=True)
            archivo.write(b"\n")
    except OSError as error:
        parser.exit(1, f"No se pudo crear el patrón: {error}\n")
    print(opciones.salida)


if __name__ == "__main__":
    main()
