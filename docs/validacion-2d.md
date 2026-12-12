# Criterios de interoperabilidad y validación 2D

## Entradas y ejecución

El `.sm2d` es el original de patronaje. Seamly2D resuelve las fórmulas y calcula la geometría. La CLI valida y exporta copias temporales con rutas absolutas y Qt en `offscreen`. Si se indica `--medidas`, se usa ese `.smis` como sustitución. Si el patrón referencia una tabla `.smis` o `.smms`, se puede trabajar con esa vinculación. La configuración de Seamly y Qt se inicializa por ejecución, así que la maquetación del PDF mosaico usa los valores predeterminados de esa sesión. El espacio temporal recibe el patrón y sus medidas. Las imágenes externas y otros recursos auxiliares referenciados por rutas relativas pueden quedar inaccesibles allí. Cada destino debe ser nuevo para que las salidas de una ejecución se puedan atribuir a un único conjunto de entradas.

## Qué significan las dimensiones

| Magnitud | Interpretación |
| --- | --- |
| `width` y `height` de SVG | Dimensiones declaradas para el documento. Se traducen a mm para el informe. `cm`, `mm`, `in`, `pt`, `pc` y `px` tienen factores absolutos. Un valor sin sufijo se trata como píxel CSS, a 96 px por pulgada. Un porcentaje requiere un tamaño de referencia. |
| `viewBox` | Ventana definida por posición y extensión en unidades de usuario de SVG. `preserveAspectRatio` determina si el ajuste mantiene la proporción y cómo se alinea el dibujo. La relación entre la ventana y el tamaño físico da el paso a mm. |
| Transformaciones | Cada punto se lleva por las transformaciones del elemento y de sus ancestros hasta el documento. Rotar una pieza puede cambiar su ancho y alto sobre los ejes de la hoja aunque conserve las longitudes de todos sus segmentos. |
| Extensiones de un grupo | Diferencias entre coordenadas máximas y mínimas de los trazados interpretados, en mm y en los ejes del documento. Incluyen la geometría del grupo y excluyen el grosor de trazo. La identificación de un contorno de corte requiere datos semánticos adicionales. |
| Páginas del PDF | Los tamaños de página que informa Poppler se expresan en puntos PDF. Cada punto mide `25,4 / 72` mm. El tamaño y las cajas corresponden a la hoja de maquetación. |

El lector geométrico se limita al subconjunto de trazados de Seamly comprobado en las muestras. Interpreta los comandos rectos `M`, `L`, `H`, `V` y `Z`, absolutos y relativos, y las transformaciones habituales `matrix`, `translate`, `scale`, `rotate`, `skewX` y `skewY`. Las muestras contienen curvas aproximadas mediante segmentos. Si una pieza incluye geometría activa que la herramienta no puede interpretar, las dimensiones de esa pieza quedan sin determinar y se registra la advertencia. La condición de cerrado se refiere al trazado SVG, sin adjudicarle un significado de confección. [Coordenadas y transformaciones SVG](https://www.w3.org/TR/SVG11/coords.html)

## Referencia independiente y tolerancia

La muestra `test_dart.sm2d` declara en cm dos líneas de construcción de 25 y 35 mediante `A→A1` y `A1→A2`. En el SVG exportado, los segmentos rectos 27 y 28 del primer trazado del grupo `Detail` retienen esas longitudes. La referencia se obtiene del trazado fuente y se declara antes de comparar. Sirve para detectar cambios de unidad o escala aunque el SVG siga siendo legible. [Fuente de la muestra](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/test/CollectionTest/share/test_dart.sm2d)

La tolerancia digital predeterminada es **0,5 mm de error absoluto**. Cubre redondeos habituales de coordenadas y tamaños declarados en una exportación y permite detectar errores de escala que importan al imprimir. Se aplica a cada segmento identificado y se puede cambiar con `--tolerancia-mm`. Las longitudes medidas sobre curvas discretizadas necesitan su propia estimación de error. En una falda plato, una referencia posible es el radio teórico `r = C / (2π)` en la línea de costura de la cintura, donde `C` incluye la holgura que se haya decidido para el patrón. Se puede dibujar un segmento de control recto en esa dirección y medirlo en el SVG.

## Resultados de demostración

| Comprobación | Resultado local |
| --- | --- |
| SVG de pinza, segmentos 27 y 28 de `Detail` | `249,99990 mm` frente a `250 mm` y `349,99856 mm` frente a `350 mm`. |
| SVG de pinza, grupo y documento | Extensión del grupo de aproximadamente `370,00 × 270,00 mm`. Tamaño declarado del documento de `370,417 × 270,404 mm`. |
| PDF de pinza | Una hoja de aproximadamente `390,53 × 290,34 mm` en modo Piezas. La variante mosaico generó 25 hojas nominales A4 con la maquetación predeterminada. |
| Camisa de muestra | 17 grupos de pieza y exportación de DXF R14 AAMA. |

Los archivos generados en esta sesión se guardaron localmente en `exportaciones/pinza/`, `exportaciones/pinza-mosaico/` y `exportaciones/camisa/`. Los comandos del [README](../README.md) permiten repetir la demostración en un destino nuevo.

## Comprobación física pendiente

Elegí una hoja con una referencia de longitud conocida, imprimí a **tamaño real o 100 %** y comprobala con una regla. Si usás un mosaico, medí una referencia en una hoja y otra que atraviese una unión después de montar las páginas. Registrá la medida, la impresora, el papel y la configuración. Las cajas de página del PDF describen el archivo. La regla comprueba el resultado de toda la cadena de impresión.

## Conservación de información de confección

El SVG permite revisar forma, ubicación y medidas. El DXF R14 AAMA conserva bloques con nombres de piezas y permite leer corte y costura como capas distintas. En la camisa de auditoría se observaron ambas capas dentro de los bloques. El tratamiento de piquetes, hilo, trayectos internos y recortes tiene soporte en el exportador de Seamly. Cada caso requiere una muestra que lo ejerza antes de automatizar su lectura. Fase 1 genera el DXF para conservar esa información y deja su interpretación para el momento en que aporte valor a la revisión. [Capas AAMA](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/libs/vdxf/dxfdef.cpp#L59-L66) · [Datos para el ensamblaje](../investigacion-3d/README.md)

## Resultados de la fase 1

Pasaron 14 pruebas con la versión local de Seamly. La pinza reprodujo 349,99856 mm y 249,99990 mm frente a 350 y 250 mm esperados. El mosaico de esa muestra generó diez páginas A4. La camisa exportó 17 grupos de piezas. Al aumentar 4 cm la estatura de una copia de sus medidas públicas, el segmento del delantero gobernado por `height/2 - 10` se alargó 20 mm dentro de la tolerancia. Las sumas de las muestras originales coincidieron. Las pruebas también comprobaron el rechazo de un esquema antiguo y el registro de fallos de exportación.

Los resultados locales se guardaron en `exportaciones/pinza/`, `exportaciones/pinza-mosaico/` y `exportaciones/camisa/`. Son archivos regenerables fuera de Git. La tolerancia se aplicó a los segmentos del SVG y la comprobación de impresión quedó pendiente.
