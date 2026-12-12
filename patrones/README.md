# Biblioteca de patrones

Las fichas siguen el orden de confección del proyecto. Cada una conserva el fundamento del trazado, las fuentes y las decisiones de prueba. Los archivos se incorporan a medida que se producen.

| Proyecto | Ficha | Dependencia de trabajo |
| --- | --- | --- |
| P001 | [Boina francesa con moño trasero](fichas/P001-boina-francesa.md) | Primera práctica de costuras curvas. |
| P002 | [Enagua de tul de volumen moderado](fichas/P002-enagua-de-tul.md) | Definir la silueta y comprobar volumen y movilidad. |
| P003 | [Falda plato de algodón popelín](fichas/P003-falda-plato.md) | Comprobar primero la escala de impresión. Probar también con la enagua si se llevará debajo. |
| P004 | [Patrón base de torso personalizado](fichas/P004-base-de-torso.md) | Elegir un método de trazado y tomar sus medidas. |
| P005 | [Blusa con cuello Peter Pan](fichas/P005-blusa-peter-pan.md) | Derivar del torso P004 revisado en toile. |
| P006 | [Vestido inspirado en el New Look](fichas/P006-vestido-new-look.md) | Combinar recursos probados en torso, falda, enagua y blusa. |

## Dónde guardar los archivos

| Material | Ubicación |
| --- | --- |
| Fundamento, bibliografía, variables sin datos personales e instrucciones | Una ficha por proyecto en `patrones/fichas/`, según la [plantilla común](fichas/plantilla.md). |
| Patrones editables de referencia y versiones aprobadas | [`patrones/originales/`](originales/) con nombre como `P003-base-r01.sm2d`. Para una versión personalizada, usar `patrones/originales/privado/P003/`. Conservar la versión de la que parte cada revisión. |
| Patrones editables de trabajo y toiles | [`patrones/prototipos/`](prototipos/) con nombre como `P003-toile-r02.sm2d`. Guardar borradores personalizados, fotos y anotaciones de calce en `patrones/prototipos/privado/P003/`. La ficha registra los cambios que se pueden compartir. |
| Exportaciones, informes y registros generados | [`exportaciones/`](../exportaciones/) con destino nuevo, por ejemplo `exportaciones/P003/r02/`. |
| Medidas antropométricas | [`medidas-personales/`](../medidas-personales/) con nombres neutros. Usar un perfil de medidas común cuando corresponda. Esta carpeta, las carpetas `privado/` y las exportaciones están excluidas de Git. |
| Libros y material de estudio | [`bibliografia/`](../bibliografia/) para copias de consulta local. La ficha guarda la referencia y, cuando se consulte, su edición y sección. |

Antes de editar un original, preparar una copia. En cada revisión, registrar las unidades, el origen de las entradas, los puntos de construcción en orden y la diferencia entre línea de costura y línea de corte. En la toile, anotar qué se observó, qué cambió y cómo se comprobará en la siguiente prueba. Un archivo de muestra con medidas ficticias se identifica como ejemplo y se conserva en [`muestras/`](../muestras/).
