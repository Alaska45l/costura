"""Valida y exporta una copia de un patrón de Seamly2D."""

import argparse
import json
import math
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

from .geometria_svg import inspect_svg


class ErrorVerificacion(Exception):
    """Error de validación, exportación o análisis."""


def positivo(valor):
    numero = float(valor)
    if not math.isfinite(numero) or numero <= 0:
        raise argparse.ArgumentTypeError("Se requiere un número finito mayor que cero.")
    return numero


def referencia(valor):
    campos = valor.rsplit(":", 3)
    if len(campos) == 4:
        pieza, trazado, segmento, longitud = campos
        medida = re.fullmatch(r"(\d+(?:\.\d+)?)(mm|cm)", longitud)
        if pieza and trazado.isascii() and trazado.isdecimal() and segmento.isascii() and segmento.isdecimal() and medida:
            trazado, segmento = int(trazado), int(segmento)
            longitud_mm = float(medida[1]) * (10 if medida[2] == "cm" else 1)
            if trazado > 0 and segmento > 0 and math.isfinite(longitud_mm) and longitud_mm > 0:
                return pieza, trazado, segmento, longitud_mm
    raise argparse.ArgumentTypeError("Use PIEZA:TRAZADO:SEGMENTO:LONGITUD, por ejemplo Detail:1:28:35cm.")


def argumentos(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("patron", type=Path, help="Archivo .sm2d.")
    parser.add_argument("--medidas", type=Path, help="Archivo .smis alternativo.")
    parser.add_argument("--salida", type=Path, required=True, help="Directorio nuevo para los resultados.")
    parser.add_argument("--dxf-aama", action="store_true", help="Generar también DXF R14 AAMA.")
    parser.add_argument("--pdf-mosaico", action="store_true", help="Exportar un PDF paginado desde la maquetación.")
    parser.add_argument("--referencia", action="append", type=referencia, default=[], metavar="PIEZA:TRAZADO:SEGMENTO:LONGITUD",
                        help="Longitud recta esperada en mm o cm. Los índices empiezan en 1. Repetible.")
    parser.add_argument("--tolerancia-mm", type=positivo, default=0.5,
                        help="Tolerancia digital absoluta en mm. Por defecto, 0.5.")
    parser.add_argument("--timeout", type=positivo, default=60,
                        help="Tiempo máximo por comando en segundos. Por defecto, 60.")
    return parser.parse_args(argv)


def leer_archivo(ruta, extensiones, tipo):
    ruta = ruta.expanduser().resolve()
    if ruta.suffix.lower() not in extensiones:
        raise ErrorVerificacion(f"Extensión de {tipo} incompatible: {ruta}")
    if not ruta.is_file():
        raise ErrorVerificacion(f"El archivo de {tipo} no existe o no es regular: {ruta}")
    with ruta.open("rb") as archivo:
        archivo.read(1)
    return ruta


def preparar_copias(opciones, temporal, informe):
    original = leer_archivo(opciones.patron, {".sm2d"}, "patrón")
    arbol = ET.parse(original, parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True, insert_pis=True)))
    raiz = arbol.getroot()
    if raiz.tag != "pattern":
        raise ErrorVerificacion(f"El archivo no contiene una raíz XML de patrón Seamly2D: {original}")
    enlace = raiz.find("measurements")
    vinculo = (enlace.text or "").strip() if enlace is not None else ""
    informe["patron"].update(archivo=str(original), unidad=raiz.findtext("unit"),
                            version_formato=raiz.findtext("version"))

    medida = None
    if opciones.medidas is not None:
        medida = leer_archivo(opciones.medidas, {".smis"}, "medidas alternativas")
    elif vinculo:
        medida = leer_archivo(original.parent / vinculo, {".smis", ".smms", ".vit", ".vst"}, "medidas vinculadas")

    patron = temporal / original.name
    if medida is None:
        shutil.copyfile(original, patron)
        return patron, None

    # Seamly también carga las medidas durante --test, que carece de sustitución con -m.
    carpeta_medidas = temporal / "medidas"
    carpeta_medidas.mkdir()
    copia_medida = carpeta_medidas / medida.name
    shutil.copyfile(medida, copia_medida)
    if enlace is None:
        # El esquema sitúa las medidas antes de las variables o los bloques de trazado.
        anteriores = {"version", "unit", "author", "description", "notes", "patternName",
                      "patternNum", "companyName", "customer", "patternLabel"}
        posicion = next((i for i, hijo in enumerate(raiz)
                         if isinstance(hijo.tag, str) and hijo.tag not in anteriores), len(raiz))
        enlace = ET.Element("measurements")
        raiz.insert(posicion, enlace)
    enlace.text = str(copia_medida)
    arbol.write(patron, encoding="utf-8", xml_declaration=True)
    informe["medidas"] = {"archivo": str(medida), "sustitucion": opciones.medidas is not None}
    return patron, copia_medida


def entorno_aislado(temporal):
    entorno = os.environ.copy()
    for variable, nombre in {
        "SEAMLY_DATA_DIR": "seamly", "XDG_CONFIG_HOME": "config", "XDG_CACHE_HOME": "cache",
        "XDG_DATA_HOME": "datos", "XDG_STATE_HOME": "estado", "XDG_RUNTIME_DIR": "runtime",
    }.items():
        ruta = temporal / nombre
        ruta.mkdir(mode=0o700)
        entorno[variable] = str(ruta)
    entorno.update(QT_QPA_PLATFORM="offscreen", LC_ALL="C")
    return entorno


class Ejecucion:
    def __init__(self, entorno, temporal, timeout, informe, registro):
        self.entorno = entorno
        self.temporal = temporal
        self.timeout = timeout
        self.informe = informe
        self.registro = registro

    def ejecutar(self, nombre, herramienta, *args):
        comando = [herramienta, *map(str, args)]
        self.registro.write(f"\n[{nombre}] {shlex.join(comando)}\n")
        self.registro.flush()
        paso = {"operacion": nombre, "codigo": None}
        self.informe["comandos"].append(paso)
        try:
            resultado = subprocess.run(
                comando, cwd=self.temporal, env=self.entorno, capture_output=True,
                text=True, encoding="utf-8", errors="replace", timeout=self.timeout, check=False,
            )
        except subprocess.TimeoutExpired as error:
            for salida in (error.stdout, error.stderr):
                if salida:
                    self.registro.write(salida.decode("utf-8", errors="replace") + "\n")
            raise ErrorVerificacion(f"{nombre} superó el límite de {self.timeout:g} s.") from error
        paso["codigo"] = resultado.returncode
        for etiqueta, salida in (("stdout", resultado.stdout), ("stderr", resultado.stderr)):
            if salida:
                self.registro.write(f"{etiqueta}:\n{salida}")
        self.registro.write(f"código de salida: {resultado.returncode}\n")
        salida = resultado.stdout + "\n" + resultado.stderr
        advertencias = re.findall(r"^(?:WARNING|WARN|Warning):\s*(.*)", salida, re.MULTILINE)
        self.informe["advertencias"].extend(f"{nombre}: {detalle}" for detalle in advertencias)
        if resultado.returncode != 0:
            mensaje = re.search(r"^Exception:[ \t]*([^\n]+)", salida, re.MULTILINE)
            if mensaje is None:
                mensaje = re.search(r"^CRITICAL:[ \t]*([^\n]+)", salida, re.MULTILINE)
            sufijo = f" {mensaje[1].strip()}" if mensaje else ""
            raise ErrorVerificacion(f"{nombre} falló con código {resultado.returncode}.{sufijo}")
        return salida


def exportar(ejecucion, patron, destino, opciones, medida, formato, extension, codigo, solo_piezas=True):
    argumentos_exportacion = ["--basename", "patron", "--format", codigo, "--destination", destino]
    if solo_piezas:
        argumentos_exportacion.append("--exportOnlyDetails")
    else:
        argumentos_exportacion.append("--crop")
    if opciones.medidas is not None:
        argumentos_exportacion.extend(("--mfile", medida))
    ejecucion.ejecutar(f"Exportación {formato}", "seamly2d", *argumentos_exportacion, patron)
    archivos = sorted(destino.glob(f"patron*.{extension}"))
    archivos = [archivo for archivo in archivos if archivo.is_file() and archivo.stat().st_size]
    if len(archivos) != 1:
        raise ErrorVerificacion(f"La exportación {formato} debía producir un archivo con contenido y produjo {len(archivos)}.")
    ejecucion.informe["exportaciones"][formato] = {"archivos": [archivos[0].name], "codigo_formato": codigo}
    return archivos[0]


def inspeccionar_pdf(ejecucion, ruta):
    salida = ejecucion.ejecutar("Lectura de páginas PDF", "pdfinfo", "-box", "-f", 1, "-l", 1000000, ruta)
    total = re.search(r"^Pages:\s+(\d+)", salida, re.MULTILINE)
    dimensiones = re.findall(r"^Page\s+(\d+)\s+size:\s+([\d.]+)\s+x\s+([\d.]+) pts", salida, re.MULTILINE)
    if not total or not dimensiones or int(total[1]) != len(dimensiones):
        raise ErrorVerificacion("Poppler no informó las dimensiones de todas las páginas PDF.")
    paginas = []
    for numero, ancho, alto in dimensiones:
        ancho_pt, alto_pt = float(ancho), float(alto)
        paginas.append({"pagina": int(numero), "ancho_pt": ancho_pt, "alto_pt": alto_pt,
                        "ancho_mm": ancho_pt * 25.4 / 72, "alto_mm": alto_pt * 25.4 / 72})
    return {"cantidad_paginas": len(paginas), "paginas": paginas}


def verificar_referencias(informe, opciones):
    for id_pieza, trazado, segmento, esperado in opciones.referencia:
        dato = {"pieza": id_pieza, "trazado": trazado, "segmento": segmento,
                "esperada_mm": esperado, "observada_mm": None, "error_absoluto_mm": None,
                "estado": "no_disponible"}
        informe["referencias"].append(dato)
        piezas = [pieza for pieza in informe["svg"]["piezas"] if pieza["id"] == id_pieza]
        if len(piezas) == 1 and trazado <= len(piezas[0]["trazados"]):
            trayecto = piezas[0]["trazados"][trazado - 1]
            longitudes = trayecto["segmentos_rectos_mm"]
            if trayecto["geometria_soportada"] and segmento <= len(longitudes):
                longitud = longitudes[segmento - 1]
                diferencia = abs(longitud - esperado)
                dato.update(observada_mm=longitud, error_absoluto_mm=diferencia,
                            estado="correcta" if diferencia <= opciones.tolerancia_mm else "fuera_de_tolerancia")
        if dato["estado"] != "correcta":
            selector = f"{id_pieza}:{trazado}:{segmento}"
            informe["errores"].append(f"Referencia {selector}: {dato['estado'].replace('_', ' ')}.")
    if not opciones.referencia:
        informe["escala_svg"] = "sin_referencia"
        informe["advertencias"].append("Escala SVG sin comprobación independiente. Proporcione una referencia para verificarla.")
    else:
        informe["escala_svg"] = ("correcta" if all(dato["estado"] == "correcta" for dato in informe["referencias"])
                                 else "referencia_fallida")


def verificar(opciones, destino, informe, registro):
    with tempfile.TemporaryDirectory(prefix="costura-2d-") as directorio:
        temporal = Path(directorio)
        patron, medida = preparar_copias(opciones, temporal, informe)
        ejecucion = Ejecucion(entorno_aislado(temporal), temporal, opciones.timeout, informe, registro)
        version = ejecucion.ejecutar("Versión de Seamly2D", "seamly2d", "--version")
        coincidencia = re.search(r"^Seamly2D\s+(\S+)", version, re.MULTILINE)
        informe["seamly2d"]["version"] = coincidencia[1] if coincidencia else None
        if medida is not None:
            version_me = ejecucion.ejecutar("Validación de medidas", "seamlyme", "--test", medida)
            coincidencia = re.search(r"^INFO:Version:\s*([^\n]+)", version_me, re.MULTILINE)
            informe["medidas"]["seamlyme_version"] = coincidencia[1].strip() if coincidencia else None
        validacion = ejecucion.ejecutar("Validación de patrón", "seamly2d", "--test", patron)
        for clave, patron_log in (("revision", r"Build revision:\s*(\S+)"), ("qt", r"Based on Qt\s*(\S+)")):
            coincidencia = re.search(patron_log, validacion)
            informe["seamly2d"][clave] = coincidencia[1] if coincidencia else None

        svg = exportar(ejecucion, patron, destino, opciones, medida, "svg", "svg", 0)
        pdf = exportar(ejecucion, patron, destino, opciones, medida, "pdf", "pdf",
                       2 if opciones.pdf_mosaico else 1, solo_piezas=not opciones.pdf_mosaico)
        informe["svg"] = inspect_svg(svg)
        informe["advertencias"].extend(informe["svg"]["advertencias"])
        informe["pdf"] = inspeccionar_pdf(ejecucion, pdf)
        verificar_referencias(informe, opciones)
        if opciones.dxf_aama:
            exportar(ejecucion, patron, destino, opciones, medida, "dxf_aama", "dxf", 22)


def main(argv=None):
    opciones = argumentos(argv)
    destino = opciones.salida.expanduser().resolve()
    try:
        destino.mkdir(mode=0o700, parents=True, exist_ok=False)
    except OSError as error:
        print(f"El destino debe ser un directorio nuevo: {destino}. {error}", file=sys.stderr)
        return 1

    informe = {
        "estado": "error", "patron": {"archivo": str(opciones.patron.expanduser().absolute())},
        "medidas": None, "seamly2d": {"ejecutable": shutil.which("seamly2d")},
        "svg": None, "pdf": None, "exportaciones": {}, "comandos": [],
        "referencias": [], "escala_svg": "pendiente", "tolerancia_mm": opciones.tolerancia_mm,
        "impresion_fisica": "pendiente", "advertencias": [], "errores": [],
    }
    ruta_informe = destino / "informe.json"
    try:
        with (destino / "ejecucion.log").open("x", encoding="utf-8") as registro:
            try:
                verificar(opciones, destino, informe, registro)
            except (ErrorVerificacion, OSError, ET.ParseError, ValueError) as error:
                informe["errores"].append(str(error))
            for etiqueta in ("advertencias", "errores"):
                for mensaje in informe[etiqueta]:
                    registro.write(f"\n{etiqueta.upper()}: {mensaje}\n")
        informe["estado"] = "error" if informe["errores"] else "correcto"
        with ruta_informe.open("x", encoding="utf-8") as archivo:
            json.dump(informe, archivo, ensure_ascii=False, indent=2, allow_nan=False)
            archivo.write("\n")
    except (OSError, ValueError) as error:
        print(f"No se pudo guardar el informe: {error}", file=sys.stderr)
        return 1
    for error in informe["errores"]:
        print(f"Error: {error}", file=sys.stderr)
    print(f"Informe: {ruta_informe}")
    return 1 if informe["errores"] else 0


if __name__ == "__main__":
    sys.exit(main())
