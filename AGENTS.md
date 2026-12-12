# Proyecto Costura

## Propósito

Ayudar a la usuaria a aprender patronaje y confección desde cero y construir un guardarropa cotidiano a medida. Explicar los conceptos de forma progresiva y aprovechar su formación matemática y física cuando la geometría o la mecánica ayuden a entender una decisión. La referencia estética es el New Look y la indumentaria femenina de los años 1950 y principios de los 1960, incluidos los vestidos de Jane Hawking en *The Theory of Everything*. Priorizar la comodidad y la movilidad.

## Trabajo de patronaje

- Seguir la secuencia inicial de confección con una boina francesa con moño trasero, una enagua de tul de volumen moderado y una falda plato de algodón popelín. Continuar con una base personalizada de torso, una blusa con cuello Peter Pan y un vestido inspirado en el New Look.
- Trabajar con medidas tomadas y documentadas. Para el torso, distinguir las medidas de delantero y espalda según el método de trazado, y considerar por separado la holgura, el reparto de pinzas y los ajustes de busto y espalda. Incorporar gradualmente FBA, BBA, rotación de pinzas, costadillos, corte princesa y moulage.
- Construir una toile económica, hilvanar, probar físicamente, documentar el calce y corregir el patrón. Repetir si hace falta. Evaluar la caída y las propiedades del tejido definitivo antes del corte. La toile y la tela final pueden comportarse de manera distinta.
- Distinguir el calce de la prenda del comportamiento mecánico del tejido. Estudiar gramaje, flexión, cizallamiento, extensibilidad y recuperación, bies, fricción, estabilidad dimensional y respuesta al vapor a medida que resulten pertinentes.
- Verificar qué bibliografía está disponible antes de citarla como material local. Conservar aparte las medidas personales, las tablas de referencia y los ejemplos de libros.

## Trabajo digital

- SeamlyMe y Seamly2D son las herramientas principales para medidas y patrones editables. Reutilizar sus formatos, fórmulas y capacidad de exportación. Verificar el comportamiento de la compilación disponible antes de afirmar compatibilidad.
- Preservar los originales de medidas y patrones. Hacer una copia de seguridad antes de cualquier edición autorizada. Mantener tablas personales en `medidas-personales/` y usar carpetas `privado/` para patrones personalizados, imágenes y registros de calce privados. Mantener bibliografía protegida fuera del control de versiones. Usar muestras públicas con procedencia documentada en las pruebas.
- Mantener el trabajo local. Priorizar Python estándar y herramientas abiertas o de bajo costo. Justificar nuevas dependencias por una necesidad verificada. Trabajar sin privilegios de administrador ni cambios a paquetes del sistema durante esta fase.
- La fase 1 estableció la CLI e interoperabilidad 2D con Qt en modo `offscreen`. En la fase 1.1, la [calibración A4](docs/calibracion-a4.pdf) aporta referencias para comprobar la escala y la unión de hojas. La prueba física con regla queda pendiente.
- Usar el [catálogo de patrones](patrones/README.md) y sus identificadores P001–P006 para vincular fichas, originales, prototipos y exportaciones. Conservar en las fichas de Git teoría, fórmulas y requisitos de medición sin valores personales.
- Documentar cada trazado como un procedimiento reproducible a mano, con variables, unidades, puntos y dependencias. La [prueba nativa](docs/patron-nativo-seamly.md) investiga un sector con valores ficticios. La carga y exportación por terminal se comprueban aparte de la edición en la interfaz gráfica.
- El [informe de seguridad](docs/seguridad-reproducibilidad.md) registra que `origin` era público al comenzar la fase 1.1. Consultar la visibilidad si resulta pertinente. Publicar o cambiar la visibilidad requiere autorización explícita de la usuaria.
- Mantener independientes el patrón paramétrico, la geometría exportada, la semántica de confección, las propiedades de material, el modelo antropométrico y el motor. 3D comienza con investigación y una futura prueba de colocación. La simulación de caída requiere calibración frente a muestras físicas y toile. El proyecto puede avanzar sin escaneo corporal. Véase [investigación 3D](investigacion-3d/README.md).

Consultar la [auditoría inicial](docs/auditoria-inicial.md), las [decisiones de validación](docs/validacion-2d.md) y el [uso de la CLI](README.md) antes de ampliar la infraestructura.

## Bibliografía prevista

Para técnicas de confección, consultar a Alison Smith (*El gran libro de la costura*) y Mary Brooks Picken (*Singer Sewing Book*). Para geometría, textiles y construcción de bases, considerar Dresspatternmaking, Winifred Aldrich (*Fabrics and Pattern Cutting* y *Metric Pattern Cutting for Women's Wear*), Natalie Bray (*Dress Pattern Designing*) y Teresa Gilewska (*Patronaje. Las bases*). Para calce, moulage y transformaciones históricas, considerar Sarah Veblen (*The Complete Photo Guide to Perfect Fitting*), Kenneth D. King (*The Moulage*) y Harriet Pepin (*Modern Pattern Design*).
