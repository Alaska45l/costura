"""Genera el PDF vectorial de calibración A4 con dos hojas solapables."""

import argparse
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


def texto(pdf, x, y, mensaje, puntos=9, negrita=False, centrado=False, gris=0.12):
    pdf.setFillGray(gris)
    pdf.setFont("NotoSans-Bold" if negrita else "NotoSans", puntos)
    dibujar = pdf.drawCentredString if centrado else pdf.drawString
    dibujar(x * mm, y * mm, mensaje)


def linea(pdf, x0, y0, x1, y1):
    pdf.line(x0 * mm, y0 * mm, x1 * mm, y1 * mm)


def encabezado(pdf, x, numero, titulo, subtitulo, fin=192):
    texto(pdf, x, 276, f"PROYECTO COSTURA  /  CALIBRACIÓN A4  /  {numero} DE 2", 8, True)
    texto(pdf, x, 262, titulo, 28, True)
    texto(pdf, x, 251, subtitulo, 10)
    pdf.setStrokeGray(0.63)
    pdf.setLineWidth(0.15 * mm)
    linea(pdf, x, 245, fin, 245)


def marcas_margen(pdf):
    pdf.setStrokeGray(0.3)
    pdf.setLineWidth(0.15 * mm)
    for distancia in (5, 10, 15):
        for borde_x, dx in ((0, 1), (210, -1)):
            for borde_y, dy in ((0, 1), (297, -1)):
                x = borde_x + dx * distancia
                y = borde_y + dy * distancia
                linea(pdf, x, y, x + dx * 3, y)
                linea(pdf, x, y, x, y + dy * 3)


def regla(pdf, x, y, vertical=False):
    """Dibuja una referencia de 100 mm con una marca cada milímetro."""
    pdf.setStrokeGray(0.1)
    pdf.setLineWidth(0.15 * mm)
    linea(pdf, x, y, x + (0 if vertical else 100), y + (100 if vertical else 0))
    for valor in range(101):
        largo = 4 if valor % 10 == 0 else 2.7 if valor % 5 == 0 else 1.4
        if vertical:
            linea(pdf, x, y + valor, x + largo, y + valor)
            if valor % 20 == 0:
                texto(pdf, x + 5.5, y + valor - 0.85, str(valor), 7)
        else:
            linea(pdf, x + valor, y, x + valor, y + largo)
            if valor % 10 == 0:
                texto(pdf, x + valor, y - 4.7, str(valor), 7, centrado=True)


def control_union(pdf, pagina):
    """Dibuja el mismo tramo repartido con 26 mm visibles en las dos hojas."""
    origen = 0 if pagina == 1 else 164
    texto(pdf, 185 - origen, 233, "SOLAPE", 8, True, centrado=True)
    pdf.setStrokeGray(0.1)
    pdf.setLineWidth(0.19 * mm)
    for letra, y in (("A", 212), ("B", 84)):
        x = 185 - origen
        pdf.circle(x * mm, y * mm, 2.2 * mm, stroke=1, fill=0)
        linea(pdf, x - 3.6, y, x + 3.6, y)
        linea(pdf, x, y - 3.6, x, y + 3.6)
        texto(pdf, x, y + 5.2, letra, 8, True, centrado=True)
    inicio, fin = (136, 200) if pagina == 1 else (10, 72)
    linea(pdf, inicio, 117, fin, 117)
    extremo = inicio if pagina == 1 else fin
    mitad = 186 - origen
    for x, etiqueta in ((extremo, "0 mm" if pagina == 1 else "100 mm"), (mitad, "50")):
        linea(pdf, x, 115, x, 119)
        texto(pdf, x, 110, etiqueta, 7.5, centrado=True)


def hoja_escala(pdf):
    encabezado(pdf, 18, 1, "Escala y márgenes", "Comprobá el tamaño real en ambos sentidos de la hoja.")
    marcas_margen(pdf)
    texto(pdf, 18, 235, "CONTROL DE 100 MM", 8, True)
    pdf.setStrokeGray(0.1)
    pdf.setLineWidth(0.22 * mm)
    pdf.rect(26 * mm, 126 * mm, 100 * mm, 100 * mm, stroke=1, fill=0)
    texto(pdf, 76, 176, "100 × 100", 26, True, centrado=True)
    texto(pdf, 76, 168, "MILÍMETROS", 9, True, centrado=True)
    regla(pdf, 26, 112)
    regla(pdf, 143, 126, vertical=True)
    texto(pdf, 76, 101, "Referencia horizontal (mm)", 8, centrado=True)
    texto(pdf, 148.5, 229.5, "mm", 7)
    control_union(pdf, 1)
    texto(pdf, 18, 89, "IMPRESIÓN", 9, True)
    texto(pdf, 18, 81, "Imprimí ambas páginas en A4 vertical, de un solo lado, a tamaño real (100 %).")
    texto(pdf, 18, 75.5, "Desactivá Ajustar, Reducir, Ampliar y la expansión del modo sin bordes.")
    texto(pdf, 18, 70, "Medí desde el centro de los trazos. Verificá los lados horizontal y vertical.")
    texto(pdf, 18, 55, "MÁRGENES DE LA IMPRESORA", 9, True)
    texto(pdf, 18, 47, "En cada esquina, las marcas en L están a 5, 10 y 15 mm de sus dos bordes.")
    texto(pdf, 18, 41.5, "Anotá cuál es la marca completa más cercana al borde de cada esquina.")
    texto(pdf, 25, 19, "Escala física pendiente hasta comprobar esta impresión con una regla.", 8, gris=0.3)


def hoja_union(pdf):
    encabezado(pdf, 45, 2, "Unión entre hojas", "Usá las marcas compartidas para comprobar el solape.")
    marcas_margen(pdf)
    pdf.setStrokeGray(0.45)
    pdf.setLineWidth(0.15 * mm)
    pdf.setDash(1.6 * mm, 1.2 * mm)
    linea(pdf, 12, 26, 12, 241)
    pdf.setDash()
    control_union(pdf, 2)
    texto(pdf, 45, 226, "MONTAJE", 9, True)
    texto(pdf, 45, 216, "1. Revisá los márgenes y recortá el borde izquierdo por la guía discontinua.")
    texto(pdf, 45, 209, "2. Colocá la hoja 2 a la derecha, sobre el borde de la hoja 1.")
    texto(pdf, 45, 202, "3. A contraluz, hacé coincidir A con A y B con B.")
    texto(pdf, 45, 195, "4. Comprobá que coinciden las marcas de 50 mm y fijá las hojas con cinta.")
    texto(pdf, 45, 188, "5. Medí entre 0 y 100 mm. La línea debe verse continua y medir 100 mm.")
    texto(pdf, 45, 92, "CONTROL HORIZONTAL DE LA HOJA 2", 9, True)
    regla(pdf, 45, 81)
    texto(pdf, 45, 60, "REGISTRO EN PAPEL", 9, True)
    texto(pdf, 45, 52, "Cuadrado, lado horizontal ______ mm     lado vertical ______ mm")
    texto(pdf, 45, 44, "Regla de la hoja 2 ______ mm     tramo entre hojas ______ mm")
    texto(pdf, 45, 36, "Marcas de margen visibles en las esquinas ______________________")
    texto(pdf, 25, 19, "Imprimí en A4 vertical a tamaño real (100 %).", 8, gris=0.3)


def generar(destino, fuentes):
    pdfmetrics.registerFont(TTFont("NotoSans", fuentes / "NotoSans-Regular.ttf"))
    pdfmetrics.registerFont(TTFont("NotoSans-Bold", fuentes / "NotoSans-Bold.ttf"))
    with destino.open("xb") as salida:
        pdf = canvas.Canvas(salida, pagesize=A4, pageCompression=1, invariant=1,
                            pdfVersion=(1, 6), initialFontName="NotoSans")
        pdf.setTitle("Proyecto Costura - Calibración de impresión A4")
        pdf.setAuthor("Proyecto Costura")
        pdf.setCreator("Proyecto Costura")
        pdf.setSubject("Verificación en papel de escala, márgenes y unión de dos hojas")
        pdf.setViewerPreference("PrintScaling", "None")
        hoja_escala(pdf)
        pdf.showPage()
        hoja_union(pdf)
        pdf.showPage()
        pdf.save()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path, help="Ruta a un PDF nuevo.")
    parser.add_argument("--fuentes", type=Path, default=Path("/usr/share/fonts/noto"),
                        help="Directorio con NotoSans-Regular.ttf y NotoSans-Bold.ttf.")
    opciones = parser.parse_args()
    try:
        generar(opciones.destino, opciones.fuentes)
    except OSError as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
