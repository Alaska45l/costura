# Seguridad y reproducibilidad de la fase 1.1

Revisión del 12 de diciembre de 2026, sobre el estado recibido al comenzar la fase.

## Historial y archivos

Revisé los dos commits alcanzables desde las referencias y los reflogs locales, `34d31ad` y `11c68a3`. Los árboles suman 23 entradas de archivo distintas. También comprobé el índice y los árboles técnicos locales disponibles. En el contenido inspeccionado no encontré medidas de la usuaria, escaneos, bibliografía protegida copiada ni documentos privados. Los directorios reservados para medidas personales y bibliografía solo contenían marcadores vacíos en Git.

El único archivo de medidas versionado es `muestras/seamly/measurements/individual/male_shirt.smis`. Sus valores y campos descriptivos proceden íntegramente de la muestra publicada por Seamly, que se cotejó byte a byte. No contiene nombres ni direcciones de correo completos en campos de identificación. [Medidas en el origen](https://github.com/FashionFreedom/Seamly2D/blob/3cbb4a2c12bacb4821c8c993becd036dbb89331e/src/app/share/samples/measurements/individual/male_shirt.smis)

El historial sí expone los nombres y direcciones de autoría y confirmación que almacena Git. En el commit inicial hay dos direcciones ajenas al dominio `users.noreply.github.com`. Se verificó su presencia sin reproducirlas en este informe. Este examen abarca las referencias y objetos disponibles en la copia local, junto con las referencias anunciadas por el remoto al consultarlo.

## Remoto y visibilidad

`origin` apunta a `https://github.com/Alaska45l/costura.git` para lectura y escritura. GitHub confirmó por API visibilidad **pública** y rama predeterminada `main`. La única referencia anunciada por Git en el remoto fue `refs/heads/main`, en `11c68a3`, coincidente con `HEAD` local al inicio. La consulta fue de solo lectura. [Repositorio remoto](https://github.com/Alaska45l/costura)

## Exclusiones

Se verificaron las reglas con `git check-ignore`. Las tablas personales, la bibliografía local, los escaneos y las salidas de exportación quedan excluidos en sus ubicaciones previstas. La excepción para las medidas públicas de la camisa y los marcadores de directorio sigue vigente. Esta fase amplió la exclusión de archivos de medidas a mayúsculas y minúsculas, y añadió la convención de carpetas `privado/` para datos, materiales y correcciones de calce que se quieran conservar localmente.

Las exclusiones operan sobre rutas. Un `.sm2d` versionable puede incluir texto, vínculos o recursos incorporados. Los patrones y las fichas con información personal deben guardarse en una ubicación excluida. Git mantiene los archivos que ya estaban en el índice aunque se añada una regla posterior.

## Redistribución de muestras públicas

Cotejé las cuatro muestras y su `LICENSE` con el commit de origen `3cbb4a2c12bacb4821c8c993becd036dbb89331e`, correspondiente a `v2026.12.7.131`. Coincidieron byte a byte. El repositorio de Seamly2D declara GPLv3 o posterior para el proyecto e incluye el texto GPLv3. En las rutas de las muestras no encontré un aviso separado que indicara otros términos. La conclusión se basa en la licencia declarada y la procedencia disponible en el repositorio. [Licencia declarada por Seamly2D](https://github.com/FashionFreedom/Seamly2D/blob/3cbb4a2c12bacb4821c8c993becd036dbb89331e/.github/README.md#licensing) · [Licencia del commit de origen](https://github.com/FashionFreedom/Seamly2D/blob/3cbb4a2c12bacb4821c8c993becd036dbb89331e/LICENSE)

Para redistribuir las copias literales, la sección 4 de GPLv3 exige conservar los avisos de autoría, licencia y ausencia de garantía, y acompañar las copias con el texto de la licencia. Las muestras incorporadas conservan su contenido y van acompañadas por su licencia y enlaces de procedencia. Si más adelante se distribuye una variante de una de esas muestras, la sección 5 pide señalar los cambios y la fecha, y respetar los términos aplicables a la versión modificada. [GPLv3, secciones 4 y 5](https://gcc.gnu.org/onlinedocs/gcc/Copying.html)

## Reproducción de la revisión

Desde la raíz del repositorio, los siguientes comandos consultan el historial, las exclusiones, la integridad de las muestras y el remoto.

```sh
git log --all --reflog --oneline
git ls-files
git fsck --full --no-reflogs --unreachable
git check-ignore -v medidas-personales/control.SMIS bibliografia/libro.epub \
  escaneos-corporales/malla.obj patrones/prototipos/privado/P001/calce.md exportaciones/prueba.pdf
(cd muestras/seamly && sha256sum -c SHA256SUMS)
git ls-remote --refs origin
gh repo view --json visibility,isPrivate,defaultBranchRef,url
```
