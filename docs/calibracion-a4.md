# Calibración de impresión A4

La [calibración en dos hojas](calibracion-a4.pdf) comprueba la escala horizontal y vertical, el área imprimible y la alineación de una unión.

## Comprobación con regla

1. Seleccioná A4 vertical, una cara por hoja y **tamaño real o 100 %**. Desactivá el ajuste a página, la reducción o ampliación automática y la expansión del modo sin bordes.
2. En la hoja 1, medí los lados del cuadrado entre los centros de sus trazos horizontales y verticales. Cada lado debe medir 100 mm. Las reglas de la hoja 1 y la regla horizontal de la hoja 2 tienen una marca por milímetro.
3. Antes de cortar, observá las marcas en L de cada esquina. Están a 5, 10 y 15 mm de los bordes contiguos. Registrá la más cercana al borde que se imprima completa en cada esquina.
4. Recortá el borde izquierdo de la hoja 2 por la guía discontinua. Solapá las hojas con la segunda a la derecha, y alineá a contraluz las dos marcas A, las dos B y las de 50 mm. Sujetá la unión con cinta y medí desde 0 mm en la hoja 1 hasta 100 mm en la hoja 2.

La comprobación física depende de la impresora, el papel y los ajustes utilizados y sigue pendiente. El PDF indica `PrintScaling /None` como preferencia. Confirmá el 100 % en el diálogo de impresión. [Referencia PDF 1.6 sobre preferencias de impresión](https://opensource.adobe.com/dc-acrobat-sdk-docs/pdfstandards/pdfreference1.6.pdf#page=572)

## Comprobación digital

Poppler identificó dos páginas A4 verticales. La geometría se leyó del PDF final con pdfplumber y se convirtió de puntos a milímetros mediante `25,4 / 72`. El cuadrado y las tres reglas reprodujeron 100 mm con diferencias de redondeo inferiores a 0,00003 mm. Cada regla contiene 101 marcas, incluidos ambos extremos. Se comprobaron las tres posiciones de las marcas en L en cada esquina de ambas páginas.

Los centros A y B coinciden al desplazar la segunda hoja 164 mm en horizontal. Las dos partes de la línea comparten 26 mm antes del recorte y sus extremos exteriores quedan separados por 100 mm. Ambas páginas se renderizaron para comprobar la legibilidad y la colocación de las marcas.

## Regeneración

Desde la raíz del repositorio, usá un Python con ReportLab y elegí una ruta de salida nueva. Se usó ReportLab 4.4.9 del runtime ya disponible. La CLI existente de Seamly conserva sus dependencias.

```sh
python -m herramientas.generar_calibracion_a4 /tmp/calibracion-a4.pdf
pdfinfo -box -f 1 -l 2 /tmp/calibracion-a4.pdf
```

El generador busca `NotoSans-Regular.ttf` y `NotoSans-Bold.ttf` en `/usr/share/fonts/noto`. Para otro directorio, usá `--fuentes`. Noto Sans se incrusta como subconjunto de glifos conforme a la SIL Open Font License. Una segunda ejecución con las mismas versiones produjo un PDF idéntico byte a byte. [Preguntas frecuentes de la OFL](https://openfontlicense.org/ofl-faq/)
