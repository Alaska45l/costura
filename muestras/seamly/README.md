# Muestras públicas de Seamly2D

Estas copias reproducen las pruebas de la auditoría. Proceden de la versión `v2026.12.7.131` del repositorio público de FashionFreedom. Conservan los nombres, el contenido y, en el caso de la camisa, la ubicación relativa del archivo de medidas. Los datos de esa camisa pertenecen exclusivamente a la muestra técnica. La licencia del repositorio de origen acompaña las copias en [LICENSE](LICENSE).

| Copia local | Origen | Uso |
| --- | --- | --- |
| `patterns/male_shirt.sm2d` | [Patrón de camisa](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/app/share/samples/patterns/male_shirt.sm2d) | Identificación de 17 piezas y recálculo con medidas alternativas. |
| `measurements/individual/male_shirt.smis` | [Medidas de la camisa de ejemplo](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/app/share/samples/measurements/individual/male_shirt.smis) | Validación en SeamlyMe y base para una variante temporal de prueba. |
| `patterns/test_dart.sm2d` | [Patrón de pinza](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/test/CollectionTest/share/test_dart.sm2d) | Referencias de 350 y 250 mm obtenidas del trazado original en centímetros. |
| `patterns/test_grid_10cm_2.sm2d` | [Patrón de cuadrícula](https://github.com/FashionFreedom/Seamly2D/blob/v2026.12.7.131/src/test/CollectionTest/share/test_grid_10cm_2.sm2d) | Caso de incompatibilidad de esquema observado en la compilación local. |

Desde `muestras/seamly`, `sha256sum -c SHA256SUMS` comprueba que las muestras coinciden con las copias auditadas.
