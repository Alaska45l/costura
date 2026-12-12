"""Dimensiones del trazado lineal en los SVG de piezas de Seamly2D."""

import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path


NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
NUMBER_RE = re.compile(NUMBER)
LENGTH_RE = re.compile(rf"({NUMBER})(mm|cm|in|pt|pc|px)?")
PATH_TOKEN = re.compile(rf"{NUMBER}|[a-zA-Z]")
TRANSFORM_RE = re.compile(r"([a-zA-Z]+)\s*\(([^()]*)\)")
TO_MM = {"mm": 1, "cm": 10, "in": 25.4, "pt": 25.4 / 72, "pc": 25.4 / 6, "px": 25.4 / 96}
IDENTITY = (1, 0, 0, 1, 0, 0)
METADATA_TAGS = {"defs", "desc", "metadata", "title", "style"}
COORDINATE_COUNTS = {"M": 2, "L": 2, "H": 1, "V": 1}
CSS_GEOMETRY = {"d", "height", "transform", "transform-origin", "width", "x", "y"}
SVG_EFFECTS = ("clip-path", "mask", "filter")


def length_mm(value: str) -> float:
    """Convierte una longitud absoluta SVG a milímetros (96 px CSS por pulgada)."""
    match = LENGTH_RE.fullmatch(value.strip())
    if match is None:
        raise ValueError(f"longitud sin unidad absoluta compatible: {value!r}")
    magnitude, unit = match.groups()
    result = float(magnitude) * TO_MM[unit or "px"]
    if not math.isfinite(result):
        raise ValueError(f"longitud no finita: {value!r}")
    return result


def tokens(value, pattern):
    """Extrae los tokens y rechaza caracteres ajenos al separador SVG."""
    parts = []
    end = 0
    for match in pattern.finditer(value):
        if value[end:match.start()].strip(" ,\t\n\r"):
            raise ValueError(f"sintaxis SVG no reconocida: {value[end:match.start()]!r}")
        parts.append(match.group())
        end = match.end()
    if value[end:].strip(" ,\t\n\r"):
        raise ValueError(f"sintaxis SVG no reconocida: {value[end:]!r}")
    return parts


def numbers(parts):
    values = tuple(float(part) for part in parts)
    if not all(math.isfinite(value) for value in values):
        raise ValueError("coordenadas SVG no finitas")
    return values


def compose(outer, inner):
    a, b, c, d, e, f = outer
    x, y, z, w, tx, ty = inner
    matrix = (
        a * x + c * y, b * x + d * y,
        a * z + c * w, b * z + d * w,
        a * tx + c * ty + e, b * tx + d * ty + f,
    )
    if not all(math.isfinite(value) for value in matrix):
        raise ValueError("transformación SVG no finita")
    return matrix


def position(matrix, point):
    x, y = point
    a, b, c, d, e, f = matrix
    result = (a * x + c * y + e, b * x + d * y + f)
    if not all(math.isfinite(value) for value in result):
        raise ValueError("posición SVG no finita")
    return result


def translation(x, y):
    return (1, 0, 0, 1, x, y)


def transform_matrix(name, args):
    if name == "matrix" and len(args) == 6:
        return args
    if name == "translate" and len(args) in (1, 2):
        return translation(args[0], args[1] if len(args) == 2 else 0)
    if name == "scale" and len(args) in (1, 2):
        return (args[0], 0, 0, args[-1], 0, 0)
    if name == "rotate" and len(args) in (1, 3):
        angle = math.radians(args[0])
        cosine = math.cos(angle)
        sine = math.sin(angle)
        rotation = (cosine, sine, -sine, cosine, 0, 0)
        if len(args) == 1:
            return rotation
        _, x, y = args
        return compose(translation(x, y), compose(rotation, translation(-x, -y)))
    if name in ("skewX", "skewY") and len(args) == 1:
        tangent = math.tan(math.radians(args[0]))
        return (1, 0, tangent, 1, 0, 0) if name == "skewX" else (1, tangent, 0, 1, 0, 0)
    raise ValueError(f"transformación SVG no admitida: {name}{args}")


def parse_transform(value):
    matrix = IDENTITY
    end = 0
    for match in TRANSFORM_RE.finditer(value):
        if value[end:match.start()].strip(" ,\t\n\r"):
            raise ValueError(f"transformación SVG no reconocida: {value!r}")
        name, args = match.groups()
        matrix = compose(matrix, transform_matrix(name, numbers(tokens(args, NUMBER_RE))))
        end = match.end()
    if value[end:].strip(" ,\t\n\r"):
        raise ValueError(f"transformación SVG no reconocida: {value!r}")
    return matrix


def document_geometry(root):
    width_attr = root.get("width", "")
    height_attr = root.get("height", "")
    width, height = length_mm(width_attr), length_mm(height_attr)
    if width <= 0 or height <= 0:
        raise ValueError("el SVG debe declarar un ancho y alto positivos")

    view_box_attr = root.get("viewBox")
    view_box = None
    aspect = root.get("preserveAspectRatio", "xMidYMid meet")
    sx = sy = TO_MM["px"]
    offset_x = offset_y = 0
    if view_box_attr is not None:
        view_box = numbers(tokens(view_box_attr, NUMBER_RE))
        if len(view_box) != 4 or view_box[2] <= 0 or view_box[3] <= 0:
            raise ValueError(f"viewBox SVG inválido: {view_box_attr!r}")
        min_x, min_y, view_width, view_height = view_box
        sx, sy = width / view_width, height / view_height
        fields = aspect.split()
        if not fields or len(fields) > 2:
            raise ValueError(f"preserveAspectRatio inválido: {aspect!r}")
        alignment = fields[0]
        mode = fields[1] if len(fields) == 2 else "meet"
        if mode not in ("meet", "slice"):
            raise ValueError(f"preserveAspectRatio inválido: {aspect!r}")
        if alignment != "none":
            match = re.fullmatch(r"x(Min|Mid|Max)Y(Min|Mid|Max)", alignment)
            if match is None:
                raise ValueError(f"preserveAspectRatio inválido: {aspect!r}")
            fraction = {"Min": 0, "Mid": 0.5, "Max": 1}
            sx = sy = min(sx, sy) if mode == "meet" else max(sx, sy)
            offset_x = (width - view_width * sx) * fraction[match[1]]
            offset_y = (height - view_height * sy) * fraction[match[2]]
        offset_x -= min_x * sx
        offset_y -= min_y * sy

    return {
        "ancho_declarado": width_attr,
        "alto_declarado": height_attr,
        "ancho_mm": width,
        "alto_mm": height,
        "view_box": view_box,
        "preserve_aspect_ratio": aspect,
        "unidad_dimensional": "mm",
        "mm_por_unidad_svg": [sx, sy],
    }, (sx, 0, 0, sy, offset_x, offset_y)


def path_segments(value):
    """Lee los comandos lineales y devuelve pares de extremos sin transformar."""
    parts = tokens(value, PATH_TOKEN)
    segments = []
    current = start = (0.0, 0.0)
    command = ""
    subpaths = closed = 0
    after_close = False
    index = 0
    while index < len(parts):
        if parts[index].isalpha():
            command = parts[index]
            index += 1
        upper = command.upper()
        if not subpaths and upper != "M":
            raise ValueError("el trazado debe comenzar con M o m")
        if upper == "Z":
            if not after_close:
                if current != start:
                    segments.append((current, start))
                closed += 1
            current = start
            command = ""
            after_close = True
            continue
        if upper not in COORDINATE_COUNTS:
            raise ValueError(f"comando SVG no admitido: {command!r}")
        count = COORDINATE_COUNTS[upper]
        arguments = parts[index:index + count]
        if len(arguments) != count or any(arg.isalpha() for arg in arguments):
            raise ValueError(f"faltan coordenadas para {command!r}")
        index += count
        values = numbers(arguments)
        x, y = current
        origin_x, origin_y = current if command.islower() else (0, 0)
        if upper == "H":
            target = (values[0] + origin_x, y)
        elif upper == "V":
            target = (x, values[0] + origin_y)
        else:
            target = (values[0] + origin_x, values[1] + origin_y)
        if upper == "M":
            subpaths += 1
            start = target
            command = "l" if command.islower() else "L"
        else:
            if after_close:
                subpaths += 1
            segments.append((current, target))
        current = target
        after_close = False
    return segments, subpaths, closed


def tag(element):
    return element.tag.rsplit("}", 1)[-1]


def inline_style(element):
    properties = {}
    for declaration in element.get("style", "").split(";"):
        key, separator, value = declaration.partition(":")
        if separator:
            properties[key.strip()] = value.strip().removesuffix("!important").strip()
    return properties


def local_transform(element, style):
    if CSS_GEOMETRY.intersection(style):
        raise ValueError("propiedades geométricas CSS no admitidas")
    for effect in SVG_EFFECTS:
        if style.get(effect, element.get(effect, "none")) != "none":
            raise ValueError(f"efecto SVG {effect!r} incompatible con la medición")
    return parse_transform(element.get("transform", ""))


def is_visible(properties, inherited):
    visibility = properties.get("visibility")
    return inherited if visibility in (None, "inherit", "unset") else visibility in ("visible", "initial")


def piece_groups(element, matrix, visible=True):
    """Identifica el primer grupo con id de cada rama del SVG de piezas."""
    for child in element:
        if tag(child) != "g":
            continue
        style = inline_style(child)
        props = child.attrib | style
        if props.get("display") == "none":
            continue
        if child.get("id"):
            yield child, matrix, visible
        else:
            child_matrix = compose(matrix, local_transform(child, style))
            child_visible = is_visible(props, visible)
            yield from piece_groups(child, child_matrix, child_visible)


def inspect_piece(piece, matrix, visible, warnings):
    identifier = piece.get("id")
    title = next(("".join(child.itertext()).strip() for child in piece if tag(child) == "title"), None)
    paths = []
    points = []
    complete = True

    def visit(element, inherited_matrix, inherited_visibility):
        nonlocal complete
        kind = tag(element)
        if kind in METADATA_TAGS or kind in ("text", "tspan"):
            return
        style = inline_style(element)
        props = element.attrib | style
        visible = is_visible(props, inherited_visibility)
        if kind == "path":
            result = {
                "id": element.get("id"),
                "segmentos_rectos_mm": [],
                "subtrayectos": None,
                "subtrayectos_cerrados": None,
                "geometria_soportada": False,
            }
            paths.append(result)
        if props.get("display") == "none" or (kind == "path" and not visible):
            return
        try:
            local_matrix = compose(inherited_matrix, local_transform(element, style))
            if kind == "path":
                segments, subpaths, closed = path_segments(element.get("d", ""))
                vectors = [(position(local_matrix, start), position(local_matrix, end)) for start, end in segments]
                lengths = [math.dist(start, end) for start, end in vectors]
                if not all(math.isfinite(length) for length in lengths):
                    raise ValueError("longitud de segmento SVG no finita")
                result.update(segmentos_rectos_mm=lengths, subtrayectos=subpaths,
                              subtrayectos_cerrados=closed, geometria_soportada=True)
                for start, end in vectors:
                    if start != end:
                        points.extend((start, end))
            elif kind == "g":
                for child in element:
                    visit(child, local_matrix, visible)
            elif visible:
                raise ValueError(f"elemento SVG <{kind}> no admitido para medir")
        except ValueError as error:
            complete = False
            warnings.append(f"Pieza {identifier!r}: {error}")

    visit(piece, matrix, visible)
    width = height = None
    if points and complete:
        xs, ys = zip(*points)
        width, height = max(xs) - min(xs), max(ys) - min(ys)
        if not math.isfinite(width) or not math.isfinite(height):
            raise ValueError(f"extensión SVG no finita en la pieza {identifier!r}")
    if complete and not points:
        warnings.append(f"No se detectó trazado lineal visible con longitud en la pieza {identifier!r}.")
    return {
        "id": identifier,
        "nombre": title or identifier,
        "ancho_mm": width,
        "alto_mm": height,
        "geometria_completa": complete,
        "trazados": paths,
    }


def inspect_svg(path: Path) -> dict:
    """Mide grupos de piezas y trazados lineales en espacio físico de documento."""
    root = ET.parse(path).getroot()
    if tag(root) != "svg":
        raise ValueError("el documento no tiene un elemento raíz SVG")
    document, matrix = document_geometry(root)
    if any(tag(node) == "style" for node in root.iter()):
        raise ValueError("las hojas de estilo SVG quedan fuera del perfil de medición")
    root_style = inline_style(root)
    root_props = root.attrib | root_style
    a, b, c, d, e, f = local_transform(root, root_style)
    css_px = TO_MM["px"]
    matrix = compose((a, b, c, d, e * css_px, f * css_px), matrix)
    warnings = []
    groups = piece_groups(root, matrix, is_visible(root_props, True)) if root_props.get("display") != "none" else []
    pieces = [inspect_piece(group, group_matrix, visible, warnings) for group, group_matrix, visible in groups]
    if not pieces:
        warnings.append("No se detectaron grupos de piezas con identificador en el SVG.")
    return {
        "documento": document,
        "piezas": pieces,
        "cantidad_piezas": len(pieces),
        "advertencias": warnings,
    }
