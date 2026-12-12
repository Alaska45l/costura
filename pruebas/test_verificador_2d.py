import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


PROYECTO = Path(__file__).resolve().parents[1]
MUESTRAS = PROYECTO / "muestras" / "seamly"
CAMISA = MUESTRAS / "patterns" / "male_shirt.sm2d"
PINZA = MUESTRAS / "patterns" / "test_dart.sm2d"
INCOMPATIBLE = MUESTRAS / "patterns" / "test_grid_10cm_2.sm2d"
MEDIDAS_CAMISA = MUESTRAS / "measurements" / "individual" / "male_shirt.smis"
SEAMLY2D_DISPONIBLE = shutil.which("seamly2d") is not None
SEAMLYME_DISPONIBLE = shutil.which("seamlyme") is not None
PDFINFO_DISPONIBLE = shutil.which("pdfinfo") is not None


class EjecucionCLI(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.temporal = Path(temporal.name)

    def ejecutar(self, patron, *opciones, salida="salida", entorno=None):
        destino = self.temporal / salida
        proceso = subprocess.run(
            [
                sys.executable,
                "-m",
                "herramientas.verificar_2d",
                str(patron),
                "--salida",
                str(destino),
                *opciones,
            ],
            cwd=PROYECTO,
            env=entorno,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        informe = destino / "informe.json"
        self.assertTrue(informe.is_file(), proceso.stdout + proceso.stderr)
        return proceso, json.loads(informe.read_text(encoding="utf-8")), destino

    def comprobar_error(self, proceso, informe):
        self.assertNotEqual(proceso.returncode, 0)
        self.assertEqual(informe["estado"], "error")
        self.assertTrue(informe["errores"])


class ErroresCLITest(EjecucionCLI):
    def test_patron_inexistente(self):
        proceso, informe, _ = self.ejecutar(self.temporal / "inexistente.sm2d")
        self.comprobar_error(proceso, informe)
        self.assertIn("inexistente.sm2d", str(informe["errores"]))
        self.assertFalse(informe["exportaciones"])

    def test_medidas_explicitas_inexistentes(self):
        medidas = self.temporal / "inexistentes.smis"
        proceso, informe, _ = self.ejecutar(PINZA, "--medidas", str(medidas))
        self.comprobar_error(proceso, informe)
        self.assertIn("inexistentes.smis", str(informe["errores"]))
        self.assertFalse(informe["exportaciones"])

    def test_error_del_subproceso_de_exportacion(self):
        binarios = self.temporal / "bin"
        binarios.mkdir()
        seamly = binarios / "seamly2d"
        seamly.write_text(
            r"""#!/bin/sh
case " $* " in
    *" --version "*) printf '%s\n' 'Seamly2D 0.6.0.1' ;;
    *" --test "*) printf '%s\n' 'WARNING: advertencia de validacion simulada' ;;
    *) printf '%s\n' 'CRITICAL: fallo de exportacion simulado' >&2
       exit 73 ;;
esac
""",
            encoding="utf-8",
        )
        seamly.chmod(0o755)
        entorno = dict(os.environ, PATH=f"{binarios}{os.pathsep}{os.environ['PATH']}")
        proceso, informe, salida = self.ejecutar(PINZA, entorno=entorno)
        self.comprobar_error(proceso, informe)
        self.assertFalse(informe["exportaciones"])
        self.assertIn("advertencia de validacion simulada", str(informe["advertencias"]))
        self.assertFalse(list(salida.glob("*.svg")))
        diagnostico = str(informe) + proceso.stdout + proceso.stderr
        for registro in salida.glob("*.log"):
            diagnostico += registro.read_text(encoding="utf-8")
        self.assertIn("fallo de exportacion simulado", diagnostico)
        self.assertIn("73", diagnostico)


@unittest.skipUnless(SEAMLY2D_DISPONIBLE, "Seamly2D no está en PATH")
class ExportacionRealTest(EjecucionCLI):
    @unittest.skipUnless(PDFINFO_DISPONIBLE, "pdfinfo no está en PATH")
    def test_exportacion_escala_independiente_y_conservacion_de_original(self):
        patron = self.temporal / "entrada" / PINZA.name
        patron.parent.mkdir()
        shutil.copy2(PINZA, patron)
        originales = {archivo.name: archivo.read_bytes() for archivo in patron.parent.iterdir()}

        # El trazado original define un bajo de 35 cm y un lateral de 25 cm.
        proceso, informe, salida = self.ejecutar(
            patron,
            "--dxf-aama",
            "--referencia",
            "Detail:1:28:35cm",
            "--referencia",
            "Detail:1:27:250mm",
            "--tolerancia-mm",
            "0.5",
        )
        self.assertEqual(proceso.returncode, 0, informe)
        self.assertEqual(informe["estado"], "correcto")
        self.assertEqual(informe["escala_svg"], "correcta")
        self.assertEqual(informe["impresion_fisica"], "pendiente")
        self.assertRegex(str(informe["seamly2d"]), r"[0-9]+\.[0-9]+")
        self.assertEqual(set(informe["exportaciones"]), {"svg", "pdf", "dxf_aama"})
        formatos = {}
        for formato, exportacion in informe["exportaciones"].items():
            nombre, = exportacion["archivos"]
            archivo = salida / nombre
            self.assertGreater(archivo.stat().st_size, 0)
            formatos[formato] = archivo
        self.assertTrue(formatos["pdf"].read_bytes().startswith(b"%PDF-"))
        self.assertIn(b"AC1014", formatos["dxf_aama"].read_bytes())
        self.assertTrue(ET.parse(formatos["svg"]).getroot().tag.endswith("}svg"))

        pieza, = informe["svg"]["piezas"]
        self.assertEqual(informe["svg"]["cantidad_piezas"], 1)
        self.assertEqual(pieza["id"], "Detail")
        self.assertEqual(pieza["nombre"], "Detail")
        # El margen de 1 cm por lado añade 20 mm a cada dimensión exterior.
        self.assertAlmostEqual(pieza["ancho_mm"], 370, delta=0.5)
        self.assertAlmostEqual(pieza["alto_mm"], 270, delta=0.5)
        self.assertEqual(len(informe["referencias"]), 2)
        for resultado, dimension in zip(informe["referencias"], [350, 250]):
            self.assertEqual(resultado["estado"], "correcta")
            self.assertAlmostEqual(resultado["esperada_mm"], dimension)
            self.assertAlmostEqual(resultado["observada_mm"], dimension, delta=0.5)

        pagina, = informe["pdf"]["paginas"]
        self.assertGreater(pagina["ancho_mm"], pieza["ancho_mm"])
        self.assertGreater(pagina["alto_mm"], pieza["alto_mm"])
        # Una pulgada contiene 72 puntos PDF y 25,4 mm.
        self.assertAlmostEqual(pagina["ancho_mm"], pagina["ancho_pt"] * 25.4 / 72, delta=0.02)
        self.assertAlmostEqual(pagina["alto_mm"], pagina["alto_pt"] * 25.4 / 72, delta=0.02)
        self.assertEqual(
            {archivo.name: archivo.read_bytes() for archivo in patron.parent.iterdir()},
            originales,
        )

    def test_patron_antiguo_incompatible(self):
        proceso, informe, _ = self.ejecutar(INCOMPATIBLE)
        self.comprobar_error(proceso, informe)
        self.assertFalse(informe["exportaciones"])
        self.assertIn("seamly2d", str(informe).lower())

    @unittest.skipUnless(PDFINFO_DISPONIBLE, "pdfinfo no está en PATH")
    def test_pdf_mosaico_informa_dimensiones_de_todas_las_hojas(self):
        proceso, informe, _ = self.ejecutar(PINZA.relative_to(PROYECTO), "--pdf-mosaico")
        self.assertEqual(proceso.returncode, 0, informe)
        self.assertEqual(informe["impresion_fisica"], "pendiente")
        paginas = informe["pdf"]["paginas"]
        self.assertGreater(len(paginas), 1)
        self.assertEqual(informe["pdf"]["cantidad_paginas"], len(paginas))
        for numero, pagina in enumerate(paginas, start=1):
            self.assertEqual(pagina["pagina"], numero)
            self.assertAlmostEqual(pagina["ancho_mm"], 210, delta=0.4)
            self.assertAlmostEqual(pagina["alto_mm"], 297, delta=0.4)

    @unittest.skipUnless(PDFINFO_DISPONIBLE, "pdfinfo no está en PATH")
    def test_referencia_fuera_de_tolerancia(self):
        proceso, informe, _ = self.ejecutar(
            PINZA, "--referencia", "Detail:1:28:34.8cm", "--tolerancia-mm", "0.5"
        )
        self.comprobar_error(proceso, informe)
        referencia, = informe["referencias"]
        self.assertEqual(referencia["estado"], "fuera_de_tolerancia")
        self.assertEqual(informe["escala_svg"], "referencia_fallida")
        self.assertAlmostEqual(referencia["error_absoluto_mm"], 2, delta=0.1)
        self.assertEqual(informe["impresion_fisica"], "pendiente")

    @unittest.skipUnless(SEAMLYME_DISPONIBLE, "SeamlyMe no está en PATH")
    @unittest.skipUnless(PDFINFO_DISPONIBLE, "pdfinfo no está en PATH")
    def test_sustitucion_de_medidas_y_recalculo(self):
        copia = self.temporal / "muestra"
        shutil.copytree(MUESTRAS, copia)
        patron = copia / CAMISA.relative_to(MUESTRAS)
        medidas = copia / MEDIDAS_CAMISA.relative_to(MUESTRAS)
        alternativa = self.temporal / "camisa-estatura-alternativa.smis"
        datos = ET.parse(medidas)
        estatura = datos.find(".//m[@name='height']")
        self.assertIsNotNone(estatura)
        self.assertEqual(datos.findtext("unit"), "cm")
        estatura.set("value", str(float(estatura.get("value")) + 4))
        datos.write(alternativa, encoding="utf-8", xml_declaration=True)
        originales = {
            archivo: archivo.read_bytes()
            for archivo in [patron, medidas, alternativa]
        }

        base_proceso, base, _ = self.ejecutar(patron, salida="base")
        variante_proceso, variante, _ = self.ejecutar(
            patron, "--medidas", str(alternativa), salida="variante"
        )
        for proceso, informe in [(base_proceso, base), (variante_proceso, variante)]:
            self.assertEqual(proceso.returncode, 0, informe)
            self.assertEqual(informe["estado"], "correcto")
        piezas_base = {pieza["id"]: pieza for pieza in base["svg"]["piezas"]}
        piezas_variante = {pieza["id"]: pieza for pieza in variante["svg"]["piezas"]}
        self.assertEqual(len(piezas_base), 17)
        self.assertEqual(piezas_base.keys(), piezas_variante.keys())
        self.assertIn("BackPanel", piezas_base)
        segmentos_base = piezas_base["FrontPanel"]["trazados"][0]["segmentos_rectos_mm"]
        segmentos_variante = piezas_variante["FrontPanel"]["trazados"][0]["segmentos_rectos_mm"]
        # A32–A33 baja según #Hemline = height/2 - 10. Los 4 cm de la muestra
        # agregan 20 mm de longitud, y no afectan el ancho de la tapeta.
        self.assertAlmostEqual(segmentos_variante[0] - segmentos_base[0], 20, delta=0.5)
        self.assertAlmostEqual(segmentos_variante[1], segmentos_base[1], delta=0.5)
        for archivo, original in originales.items():
            self.assertEqual(archivo.read_bytes(), original, str(archivo))
