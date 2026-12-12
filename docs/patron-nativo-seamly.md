# Prueba de concepto nativa de Seamly2D

El [sector de muestra](../muestras/nativa/sector-90.sm2d) es un patrón nativo creado desde cero con [el generador](../herramientas/generar_patron_demo.py). Todos sus números son dimensiones geométricas ficticias. El campo `measurements` está vacío. El archivo no depende de un SVG, un patrón previo ni una tabla antropométrica.

## Construcción con regla, escuadra y compás

Usá centímetros para trazar y medir. El radio inicial es `R = 6 cm` y el margen común es `m = 0,7 cm`.

1. Marcá el origen `O`. En Seamly se ubica en `(2, 12)` con respecto al origen del lienzo.
2. Desde `O`, trazá un segmento vertical de longitud `R` hacia arriba hasta `N`. Trazá otro segmento de longitud `R` hacia la derecha hasta `E`.
3. Con el compás centrado en `O` y abierto a `R`, trazá el arco de un cuarto de circunferencia entre `N` y `E`. El borde de costura recorre `O → N → arco → E → O`.
4. Para dibujar el borde de corte, desplazá hacia afuera las dos rectas a distancia perpendicular `m` y trazá un arco concéntrico con radio `R + m`. Extendé los tramos cerca de los vértices para empalmarlos. Seamly genera y discretiza esos empalmes.

Seamly usa un eje vertical de lienzo que crece hacia abajo, pero mide los ángulos desde la horizontal hacia la derecha y en sentido antihorario. En coordenadas del lienzo, `N = (x₀, y₀ − R)` y `E = (x₀ + R, y₀)`. Para el arco, `x(θ) = x₀ + R cos θ` e `y(θ) = y₀ − R sen θ`, con `0 ≤ θ ≤ π/2` en radianes. La longitud esperada es `L = R × π/2`. La extensión nominal del corte en cada eje es `R + 2m`, porque el margen amplía ambos extremos. [Guía de herramientas de arco](https://static.wikitide.net/seamlywiki/a/a7/Seamly2D-QuickStart-en.pdf#page=22)

## Correspondencia con el XML

La compilación local registra la versión de aplicación `0.6.0.1` y la revisión `db6c0fce46dd`. El esquema de patrón es **0.7.6**. El programa genera las estructuras de esa versión con `xml.etree.ElementTree`. La comprobación de esquema ensayada usó el XSD de la versión pública `v2026.12.7.131`. [XSD del patrón](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/libs/ifc/schema/pattern/v0.7.6.xsd) · [Conversor de versiones de Seamly](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/libs/ifc/xml/vpatternconverter.cpp)

| Elemento | Qué representa y de qué depende |
| --- | --- |
| `variables` | `#Radio` alimenta las dos longitudes rectas y el radio del arco. `#Margen` gobierna el margen de la pieza. |
| `calculation/point` `1` | `O` es un punto inicial de coordenadas fijas. |
| `calculation/point` `2` y `3` | `N` y `E` se calculan desde `O` con longitud `#Radio` y ángulos de 90° y 0°, respectivamente. |
| `calculation/arc` `4` | Arco nativo con centro `O`, radio `#Radio` y ángulos de 0° a 90°. |
| `modeling` | Sus identificadores 5, 6, 7 y 8 refieren al origen, al punto norte, al arco y al punto este. |
| `pieces/piece` `9` | `Sector90` ordena los nodos de modelado para cerrar el contorno. El arco lleva `reverse="1"` para que el recorrido salga de `N` hacia `E`. `seamAllowance="true"` y `width="#Margen"` habilitan el margen. |

## Reproducción por terminal

Desde la raíz del repositorio se pueden generar ambos patrones y exportarlos a destinos nuevos.

```sh
prueba=$(mktemp -d)
python -m herramientas.generar_patron_demo "$prueba/sector-6.sm2d"
python -m herramientas.generar_patron_demo "$prueba/sector-8.sm2d" --radio-cm 8
diff -u "$prueba/sector-6.sm2d" "$prueba/sector-8.sm2d"
python -m herramientas.verificar_2d "$prueba/sector-6.sm2d" \
  --salida "$prueba/radio-6" --referencia Sector90:1:1:60mm --dxf-aama
python -m herramientas.verificar_2d "$prueba/sector-8.sm2d" \
  --salida "$prueba/radio-8" --referencia Sector90:1:1:80mm --dxf-aama
python -m unittest pruebas.test_patron_nativo -v
```

`diff` muestra el cambio de `6.0` a `8.0` en la fórmula de `#Radio`. El resto del XML permanece igual. La validación con `xmllint` puede repetirse con una copia del XSD en el mismo directorio temporal. Esta comprobación complementa el `--test` de Seamly, que comprueba la interpretación de las relaciones del patrón.

```sh
curl -fsSL \
  https://raw.githubusercontent.com/FashionFreedom/Seamly2D/v2026.12.7.131/src/libs/ifc/schema/pattern/v0.7.6.xsd \
  -o "$prueba/v0.7.6.xsd"
xmllint --noout --schema "$prueba/v0.7.6.xsd" "$prueba/sector-6.sm2d" "$prueba/sector-8.sm2d"
```

## Resultados

Los dos archivos pasaron el XSD y `seamly2d --test`. Cada uno exportó una pieza en SVG, PDF y DXF R14 AAMA. Los DXF muestran polilíneas en capa `14` para costura y `1` para corte. Las medidas siguientes se obtuvieron del SVG de cada exportación. El arco se midió sumando las cuerdas entre muestras consecutivas. Las referencias se calcularon con las fórmulas de construcción.

| Magnitud en mm | Modelo de 6 cm, esperado → observado | Modelo de 8 cm, esperado → observado |
| --- | --- | --- |
| Dos radios rectos | 60 → 59,99981 y 59,99992 | 80 → 79,99990 y 80,00001 |
| Longitud de arco | 94,24778 → 94,24807 | 125,66371 → 125,66408 |
| Extensión de corte por eje | 74 × 74 → 74,05821 × 74,05818 | 94 × 94 → 94,05803 × 94,05827 |

Las diferencias están dentro de 0,5 mm. Este ensayo verifica las referencias paramétricas y la exportación de un solo tipo de arco con un solo perfil de margen. El arco sigue siendo una entidad nativa en `.sm2d`. El SVG guarda su aproximación por segmentos. La geometría de los empalmes del margen discretizado explica que su extensión difiera levemente de la nominal.

**Comprobación manual pendiente.** Abrí una copia de la muestra en la interfaz de Seamly2D. En la tabla de variables, cambiá `#Radio` de 6 a 8 cm y comprobá en el trazado que ambos lados lleguen a 8 cm y que el arco conserve sus extremos. En modo Piezas verificá el contorno y su margen de 0,7 cm, guardá la copia con otro nombre y volvé a abrirla. La validación por terminal establece que Seamly puede leer y recalcular el patrón, y la prueba en pantalla confirmaría la edición y el guardado.
