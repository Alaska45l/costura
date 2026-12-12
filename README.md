# Proyecto Costura

Patronaje y confección a medida, con una herramienta local para revisar la geometría exportada desde Seamly2D antes de imprimir y cortar una toile.

## Verificador 2D

La CLI comprueba que las entradas sean legibles, valida el patrón y su archivo de medidas en Seamly, y exporta SVG y PDF. Puede incluir DXF AAMA y medir segmentos de referencia en el SVG. Cada ejecución registra resultados, dimensiones, advertencias y versión de Seamly2D en un informe JSON, con un registro de la ejecución aparte. La escala impresa se comprueba con una regla.

## Requisitos

- Python 3.11 o posterior, SeamlyMe y Seamly2D en `PATH`. La fase se verificó con Python 3.14.10 y el paquete Seamly `2026.12.7.131-1`.
- `pdfinfo` de Poppler en `PATH` para leer tamaños de página PDF.
- Qt con el complemento de plataforma `offscreen`. La CLI selecciona ese modo y entrega rutas absolutas a Seamly. Usá los comandos desde la raíz de este repositorio.

La herramienta usa la biblioteca estándar de Python. Las pruebas tienen sus entradas en el repositorio y pueden ejecutarse sin conexión.

## Ejemplos de uso

La muestra pública de pinza permite contrastar lados conocidos de 35 cm y 250 mm. Cada `--referencia` identifica el grupo, el número de trazado, el número de segmento recto y la longitud esperada. Los índices comienzan en 1. Elegí una ruta de salida nueva para cada ejecución.

```sh
python -m herramientas.verificar_2d muestras/seamly/patterns/test_dart.sm2d \
  --salida exportaciones/ejemplo-pinza \
  --referencia Detail:1:28:35cm \
  --referencia Detail:1:27:250mm \
  --tolerancia-mm 0.5
```

La muestra de camisa ya contiene un vínculo relativo a su archivo de medidas. Este comando muestra cómo indicar un `.smis` explícitamente, solicitar DXF AAMA y obtener un PDF mosaico.

```sh
python -m herramientas.verificar_2d muestras/seamly/patterns/male_shirt.sm2d \
  --medidas muestras/seamly/measurements/individual/male_shirt.smis \
  --salida exportaciones/ejemplo-camisa \
  --dxf-aama --pdf-mosaico
```

El PDF predeterminado conserva la disposición del modo Piezas. `--pdf-mosaico` usa la maquetación paginada de Seamly y recorta la longitud sobrante de la maqueta. Para comprobar la pinza con impresora A4, agregá esta opción al primer ejemplo. `--timeout` permite cambiar el límite de espera por comando, en segundos. El valor predeterminado es 60.

## Lectura de los resultados

- `informe.json` registra el estado, los archivos de salida, el recuento y las dimensiones de los grupos de piezas, las medidas del documento SVG, los tamaños de página del PDF y las comparaciones con referencias. La opción de referencia verifica geometría SVG. El estado de impresión sigue pendiente.
- `ejecucion.log` registra los comandos de validación y exportación y sus diagnósticos. Si Seamly informa de un patrón incompatible, revisá el primer error de análisis o de esquema y repetí en un destino nuevo después de resolverlo.
- Los SVG pueden incluir trazados internos, líneas de corte y líneas de costura. Las dimensiones informadas corresponden a la geometría analizada del grupo, orientada como aparece en la exportación. Consultá el [alcance dimensional](docs/validacion-2d.md) para interpretar las cotas y elegir referencias.

Las entradas se preparan en un espacio temporal para conservar los originales. La CLI usa una configuración aislada de Seamly y Qt, incluidos los valores predeterminados de maquetación. Una referencia relativa a una imagen externa u otro recurso auxiliar puede dejar de resolverse en la copia temporal. Consultá las advertencias del registro si el patrón usa esos recursos. Los informes y exportaciones pueden contener nombres de archivo o información derivada de medidas. Guardalos en `exportaciones/` o en otro destino local de tu elección.

## Estructura del repositorio

| Directorio | Contenido |
| --- | --- |
| `docs/` | Auditoría inicial, decisiones técnicas y procedimiento de validación. |
| `bibliografia/` | Material de estudio local. Sus contenidos quedan fuera de Git. |
| `medidas-personales/` | Archivos antropométricos personales excluidos de Git. |
| `patrones/originales/` | Patrones de origen y sus copias de seguridad. |
| `patrones/prototipos/` | Revisiones de trabajo para las toiles. |
| `exportaciones/` | Salidas locales regenerables, excluidas de Git. |
| `muestras/seamly/` | Patrones y medidas de ejemplo con procedencia pública. |
| `herramientas/` | CLI y lectura geométrica de SVG. |
| `pruebas/` | Pruebas unitarias y de integración con Seamly. |
| `investigacion-3d/` | Conceptos de confección y responsabilidades de un futuro ensamblaje. |

Los escaneos corporales se guardarían en `escaneos-corporales/`, excluido de Git.

## Pruebas y próximos pasos

```sh
python -m unittest discover -s pruebas -v
```

Las pruebas que requieren Seamly y Poppler necesitan los binarios locales. La muestra de pinza y la camisa permiten repetir las comprobaciones digitales sin usar medidas personales. Después de verificar con regla una impresión de referencia, el siguiente uso del verificador puede ser revisar la falda plato cuando corresponda en la secuencia de confección. La toile sigue siendo la prueba de calce.

[Instrucciones del proyecto](AGENTS.md) · [Auditoría inicial](docs/auditoria-inicial.md) · [Validación 2D](docs/validacion-2d.md) · [Muestras públicas](muestras/seamly/README.md) · [Investigación 3D](investigacion-3d/README.md)
