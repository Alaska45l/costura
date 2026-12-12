# Auditoría inicial del entorno

**12 de diciembre de 2026.** Esta nota conserva el estado anterior a la inicialización del repositorio. La auditoría se realizó por terminal, con entradas de prueba y exportaciones en un directorio temporal. Las sumas de comprobación de las entradas públicas se mantuvieron iguales. El directorio del proyecto estaba vacío, incluidos los archivos ocultos. Allí no había medidas, patrones, bibliografía, repositorio Git ni modelos 3D.

## Inventario comprobado

| Elemento | Resultado |
| --- | --- |
| Sistema y paquete | CachyOS, paquete `seamly2d 2026.12.7.131-1`. |
| Seamly2D y SeamlyMe | `/usr/bin/seamly2d` y `/usr/bin/seamlyme` imprimieron versión `0.6.0.1`. Los registros de la compilación indican `db6c0fce46dd` y Qt `6.12.1`. La versión interna y la del paquete se registran por separado. |
| Herramientas auxiliares | Python `3.14.10`, `xmllint`, `file` y utilidades de Poppler. |
| Plantillas instaladas | `aldrich_women_template.smis` y `all_measurements_template.smis`, versión XML `0.3.4` en cm. `gost_man_ru.smms`, versión `0.4.5` en mm. La instalación las guarda en `/usr/share/seamly2d/tables/`. |
| Herramientas 3D | Blender no apareció en los canales de instalación consultados. El Python del sistema carecía de `bpy`, `pygarment` y `warp`. |

## SeamlyMe y archivos de medidas

`.smis` contiene medidas individuales en XML. `.smms` contiene una tabla multitalle en XML. `seamlyme --test ARCHIVO` abrió copias de las plantillas individual y multitalle y devolvió código `66` para un archivo inexistente. En modo `offscreen`, `seamlyme --help` y `seamlyme --version` solos quedaron esperando. Con `--test --help` y `--test --version` ambas consultas respondieron. La ayuda incluye opciones de talla, altura base y unidad, y la exportación CSV figura en el código de la interfaz. [Opciones de SeamlyMe](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/app/seamlyme/application_me.cpp) · [Exportación CSV](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/app/seamlyme/tmainwindow.cpp)

## Seamly2D y archivos de patronaje

El `.sm2d` de la camisa pública contiene trazado paramétrico en XML, fórmulas, referencias entre elementos, definiciones de piezas y una ruta a su `.smis`. `seamly2d --test` cargó la camisa y una muestra de pinza. Una muestra antigua de cuadrícula falló por incompatibilidad de esquema (`draftBlock` en el XML). `.val`, `.vit` y `.vst` son extensiones históricas documentadas cuya lectura quedó pendiente de ensayar con archivos concretos. [Camisa pública](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/app/share/samples/patterns/male_shirt.sm2d) · [Esquema de patrón](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/libs/ifc/schema/pattern/v0.7.6.xsd) · [Extensiones históricas](https://forum.seamly.io/t/new-file-extensions/7779)

Con `QT_QPA_PLATFORM=offscreen` y rutas absolutas, `-b` activó el modo de exportación, `-d` fijó el destino y `--exportOnlyDetails` exportó la disposición del modo Piezas. Un primer intento con rutas relativas al patrón falló. Con `-m` se aplicó un archivo público de prueba con el contorno de busto aumentado en 4 cm. La segunda exportación conservó 17 grupos con nombres de pieza y cambió los trazados de nueve, incluidos delantero y espalda. [Opciones de Seamly2D](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/app/seamly2d/core/command_line.cpp)

| Exportación | Resultado de la auditoría |
| --- | --- |
| SVG `-f 0` | Grupos identificados y trazados vectoriales. La camisa presentó curvas discretizadas como segmentos. La muestra de pinza reprodujo lados de 350 y 250 mm al aplicar las unidades declaradas en el SVG. |
| PDF `-f 1` | Documento de una hoja con el modo Piezas. |
| PDF mosaico `-f 2` | Documento paginado A4 con maquetación. En modo Piezas fue rechazado. |
| DXF R14 plano `-f 13` | Polilíneas en la capa `0` en la muestra de camisa. |
| DXF R14 AAMA `-f 22` | 17 bloques con nombres de pieza y polilíneas cerradas en las capas `1` y `14`, correspondientes a corte y costura. |
| Wavefront OBJ `-f 7` | Enumerado en la ayuda. Rechazado localmente tanto en modo Piezas como en maquetación. |

## Interoperabilidad futura

**Documentado.** Blender importa trazados SVG como curvas planas y ofrece Cloth para trabajar con mallas, resortes de costura y colisiones. GarmentCode representa paneles con bordes orientados, colocación inicial y costuras explícitas. Su ruta de simulación toma una especificación JSON y usa una variante de NVIDIA Warp. [SVG en Blender](https://docs.blender.org/manual/en/latest/files/import_export/svg_curve.html) · [Costura en Blender](https://docs.blender.org/manual/en/5.0/physics/cloth/settings/shape.html) · [Representación de GarmentCode](https://arxiv.org/abs/2306.03642) · [Entorno de GarmentCode](https://github.com/maria-korosteleva/GarmentCode/blob/main/docs/Installation.md)

**Pendiente de probar.** Escala y orientación tras importar una muestra a Blender, conservación de capas AAMA, conversión explícita de dos paneles a GarmentCode, compatibilidad de dependencias y comparación de una simulación con una muestra física. El primer trabajo aprobado para el repositorio fue una CLI 2D con comprobación geométrica independiente. [Plan de investigación](../investigacion-3d/README.md)
