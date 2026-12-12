import math
from pathlib import Path
import tempfile
import unittest

from herramientas.geometria_svg import inspect_svg


class GeometriaSVGTest(unittest.TestCase):
    def inspeccionar(self, atributos, contenido):
        with tempfile.TemporaryDirectory() as temporal:
            svg = Path(temporal) / "prueba.svg"
            svg.write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" {atributos}>{contenido}</svg>',
                encoding="utf-8",
            )
            return inspect_svg(svg)

    def test_unidades_y_transformaciones_anidadas(self):
        resultado = self.inspeccionar(
            'width="10cm" height="40mm" viewBox="10 -20 200 100" preserveAspectRatio="none"',
            '''<g id="Panel" transform="translate(30 10)">
                 <g transform="scale(2 3)">
                   <path transform="matrix(1 0 0 1 5 6)" d="m0,0 h10 v5 h-10 z"/>
                 </g>
               </g>''',
        )
        pieza, = resultado["piezas"]
        self.assertEqual(pieza["id"], "Panel")
        # Cada eje del viewport tiene una razón distinta. Las traslaciones solo mueven la pieza.
        self.assertAlmostEqual(pieza["ancho_mm"], 10)
        self.assertAlmostEqual(pieza["alto_mm"], 6)
        segmentos = pieza["trazados"][0]["segmentos_rectos_mm"]
        self.assertEqual(len(segmentos), 4)
        for observado, esperado in zip(segmentos, [10, 6, 10, 6]):
            self.assertAlmostEqual(observado, esperado)

    def test_viewbox_respeta_la_escala_uniforme_por_defecto(self):
        resultado = self.inspeccionar(
            'width="100mm" height="60mm" viewBox="50 60 200 100"',
            '<g id="rectangulo"><path d="M 70 80 L 170 80 L 170 130 L 70 130 Z"/></g>',
        )
        pieza, = resultado["piezas"]
        self.assertAlmostEqual(pieza["ancho_mm"], 50)
        self.assertAlmostEqual(pieza["alto_mm"], 25)

    def test_pixeles_css_y_pulgadas(self):
        resultado = self.inspeccionar(
            'width="96px" height="1in" viewBox="0 0 96 96"',
            '<g id="cuadrado"><path d="M0 0 H96 V96 H0 Z"/></g>',
        )
        pieza, = resultado["piezas"]
        self.assertAlmostEqual(pieza["ancho_mm"], 25.4)
        self.assertAlmostEqual(pieza["alto_mm"], 25.4)

    def test_unidad_svg_sin_viewbox(self):
        resultado = self.inspeccionar(
            'width="100mm" height="100mm"',
            '<g id="lado"><path d="M0 0 H96"/></g>',
        )
        pieza, = resultado["piezas"]
        self.assertIsNone(resultado["documento"]["view_box"])
        self.assertEqual(resultado["documento"]["ancho_mm"], 100)
        self.assertAlmostEqual(pieza["ancho_mm"], 25.4)

    def test_orden_de_transformaciones_y_longitud_diagonal(self):
        resultado = self.inspeccionar(
            'width="100mm" height="100mm" viewBox="0 0 100 100"',
            '''<g id="rotado" transform="translate(20 30) scale(2 3) rotate(90)">
                 <path d="M0 0 L3 4"/>
               </g>''',
        )
        pieza, = resultado["piezas"]
        # Rotar (3, 4) da (-4, 3), y después escalar da (-8, 9).
        self.assertAlmostEqual(pieza["ancho_mm"], 8)
        self.assertAlmostEqual(pieza["alto_mm"], 9)
        segmento, = pieza["trazados"][0]["segmentos_rectos_mm"]
        self.assertAlmostEqual(segmento, math.sqrt(145))

    def test_un_recorte_no_produce_cotas_de_pieza_falsas(self):
        resultado = self.inspeccionar(
            'width="100mm" height="100mm" viewBox="0 0 100 100"',
            '<g id="panel"><path d="M0 0 H96 V96 Z" clip-path="url(#recorte)"/></g>',
        )
        pieza, = resultado["piezas"]
        self.assertFalse(pieza["geometria_completa"])
        self.assertIsNone(pieza["ancho_mm"])
        self.assertIsNone(pieza["alto_mm"])
        self.assertFalse(pieza["trazados"][0]["geometria_soportada"])
        self.assertTrue(resultado["advertencias"])
