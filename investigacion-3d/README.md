# Investigación para ensamblaje y simulación 3D

La fase 1 documenta qué habría que medir y conservar para estudiar el volumen y la caída de una prenda. La primera prueba futura usaría dos paneles, una costura anotada a mano y un maniquí genérico. Así se puede verificar la escala y el montaje antes de parametrizar el cuerpo o caracterizar un tejido.

## Información de confección

| Dato | Qué hace falta registrar |
| --- | --- |
| Geometría de panel | Identificador estable, contorno de costura en coordenadas locales con unidad explícita, contorno de corte, huecos y marcas pertinentes. Registrar cómo se aproximaron las curvas al exportarlas. |
| Orientación del hilo | Dirección de urdimbre en el panel y reglas de corte al hilo, al bies o al doblez que correspondan. Así se puede asignar una respuesta diferenciada por dirección. |
| Segmentos de costura | Tramos identificables con sus extremos, longitudes y piquetes. Un segmento puede ocupar solo una parte de un borde geométrico. |
| Correspondencia y orientación | Qué tramo se une con cuál, desde qué extremo se emparejan y qué caras quedan enfrentadas al ensamblar. Registrar en qué punto deben coincidir las marcas. |
| Pinzas | Vértice, patas, correspondencia y sentido de cierre. Una pinza puede involucrar bordes o marcas internas según cómo esté construida. |
| Pliegues | Líneas de doblez y de colocación, profundidad, dirección y tramo que queda sujeto. |
| Fruncidos | Tramos largos y cortos que se unen, relación de longitudes y distribución prevista entre marcas. |
| Simetría y multiplicidad | Cantidad de copias, orientación de cada copia, piezas reflejadas, piezas al doblez y función de cada capa. |
| Material | Masa por superficie, flexión, extensión y recuperación por dirección, rigidez a cizallamiento y fricción. Anotar fuente, unidad y método de medición junto con los parámetros del motor que se calibraron. |

En DXF AAMA, el código de Seamly documenta las capas `1` para corte, `14` para costura, `4` para piquetes, `7` para hilo, `8` para trazados internos y `11` para recortes internos. La auditoría comprobó `1` y `14` en bloques de pieza de la camisa. Antes de automatizar las otras capas hace falta una muestra que contenga esos elementos. Una línea de costura identifica dónde coser en una pieza. La pareja, el sentido de unión y las operaciones de confección requieren información adicional. [Definición de capas](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/libs/vdxf/dxfdef.cpp#L59-L66) · [Exportador AAMA](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/libs/vdxf/vdxfengine.cpp#L742-L772)

## Responsabilidades de la arquitectura futura

1. **Patrón paramétrico.** Seamly2D conserva el trazado editable, las fórmulas y su vínculo a las medidas.
2. **Geometría exportada.** Una revisión fija da contornos e identificadores en una unidad conocida. La ruta al SVG o al DXF y la versión de Seamly hacen trazable esa geometría.
3. **Semántica de confección.** Las anotaciones vinculan paneles y segmentos de una revisión concreta. Se comienza con una única costura definida a mano. La práctica con prendas indicará qué representación conviene adoptar.
4. **Propiedades de material.** Las medidas físicas y su incertidumbre se describen con independencia de la geometría y de la configuración de un motor.
5. **Modelo antropométrico.** El maniquí tiene escala, pose y referencias anatómicas verificables. Se puede empezar con un maniquí genérico y ajustar un modelo en una etapa posterior con datos tomados a mano.
6. **Motor.** Blender y GarmentCode se pueden evaluar con la misma pieza y unión sencilla, con registro de malla, colocación, condiciones de contacto y parámetros utilizados.

## Criterios de avance

Primero se comprobará en una vista 3D que las piezas mantienen sus dimensiones y que los bordes enfrentados coinciden en el sentido de montaje. Para estudiar caída, se contrastarán observaciones como forma del bajo y extensión al bies con muestras y una toile. La falda plato es un buen caso futuro porque su geometría plana tiene referencias analíticas y su caída depende visiblemente de la dirección del hilo.

Un escaneo o reconstrucción futura requerirá validación de escala, pose, localización de referencias y comparación con medidas de cinta. GarmentMeasurements ofrece ejemplos de medición sobre mallas con datos de cuerpo de referencia. Su documentación no establece que una malla arbitraria de escaneo permita recobrar por sí sola las medidas de patronaje. [GarmentMeasurements](https://github.com/mbotsch/GarmentMeasurements)
