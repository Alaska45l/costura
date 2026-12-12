import math
import unittest
import xml.etree.ElementTree as ET

from herramientas.generar_patron_demo import construir_sector
from pruebas.test_verificador_2d import (
    EjecucionCLI,
    PDFINFO_DISPONIBLE,
    PROYECTO,
    SEAMLY2D_DISPONIBLE,
)


MUESTRA = PROYECTO / "muestras" / "nativa" / "sector-90.sm2d"


class PatronNativoTest(EjecucionCLI):
    def test_muestra_generada_y_dependencias(self):
        base = construir_sector(6.0).getroot()
        self.assertEqual(ET.tostring(base), ET.tostring(ET.parse(MUESTRA).getroot()))
        self.assertEqual(base.findtext("version"), "0.7.6")
        self.assertEqual(base.findtext("unit"), "cm")
        self.assertEqual(base.findall(".//point[@length='#Radio']")[0].get("angle"), "90")
        self.assertEqual(base.findall(".//point[@length='#Radio']")[1].get("angle"), "0")
        self.assertEqual(base.find(".//calculation/arc").get("radius"), "#Radio")
        self.assertEqual(base.find(".//piece").get("width"), "#Margen")

        variante = construir_sector(8.0).getroot()
        variable = variante.find(".//variable[@name='#Radio']")
        self.assertEqual(variable.get("formula"), "8.0")
        variable.set("formula", "6.0")
        self.assertEqual(ET.tostring(base), ET.tostring(variante))

    @unittest.skipUnless(SEAMLY2D_DISPONIBLE and PDFINFO_DISPONIBLE,
                         "Seamly2D y pdfinfo deben estar disponibles en PATH")
    def test_seamly_recalcula_el_sector_al_editar_solo_el_radio(self):
        variante = self.temporal / "sector-variacion.sm2d"
        patron = ET.parse(MUESTRA)
        patron.find(".//variable[@name='#Radio']").set("formula", "8.0")
        patron.write(variante, encoding="utf-8", xml_declaration=True)
        for radio_mm, ruta in ((60, MUESTRA), (80, variante)):
            with self.subTest(radio_mm=radio_mm):
                proceso, informe, _ = self.ejecutar(
                    ruta, "--referencia", f"Sector90:1:1:{radio_mm}mm", "--dxf-aama",
                    salida=f"radio-{radio_mm}",
                )
                self.assertEqual(proceso.returncode, 0, informe)
                self.assertEqual(set(informe["exportaciones"]), {"svg", "pdf", "dxf_aama"})
                pieza, = informe["svg"]["piezas"]
                self.assertEqual(pieza["id"], "Sector90")
                costura, corte, *_ = pieza["trazados"]
                self.assertEqual(costura["subtrayectos_cerrados"], 1)
                self.assertEqual(corte["subtrayectos_cerrados"], 1)

                primer_radio, *cuerdas, segundo_radio = costura["segmentos_rectos_mm"]
                self.assertAlmostEqual(primer_radio, radio_mm, delta=0.5)
                self.assertAlmostEqual(segundo_radio, radio_mm, delta=0.5)
                self.assertAlmostEqual(sum(cuerdas), math.pi * radio_mm / 2, delta=0.5)
                # El desplazamiento exterior de 7 mm actúa en ambos extremos de cada eje.
                self.assertAlmostEqual(pieza["ancho_mm"], radio_mm + 14, delta=0.5)
                self.assertAlmostEqual(pieza["alto_mm"], radio_mm + 14, delta=0.5)
