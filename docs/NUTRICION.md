# Datos nutricionales

kcal, proteínas, grasas e hidratos por ración de cada receta. Los calcula `tools/nutricion.py` con las tablas de `tools/nutricion/` y los muestra el Recetario desde la 1.6.0.

Son valores **aproximados**: sirven para comparar recetas y orientarse, no como dato médico.

## Fuente

**USDA FoodData Central, SR Legacy (abril de 2018)**, de dominio público (CC0): se puede usar también en una app comercial. Piden citarla así:

> U.S. Department of Agriculture, Agricultural Research Service. FoodData Central. [fdc.nal.usda.gov](https://fdc.nal.usda.gov).

No se usan BEDCA ni Open Food Facts, por sus condiciones de uso. CIQUAL (Francia) tiene licencia abierta, pero su descarga oficial no funcionaba en diciembre de 2026.

## Cómo se calcula

1. Cada cantidad pasa a gramos con el peso por unidad, cucharada o ml de `ingredientes.csv`, y se le quita lo que no se come (cáscara, hueso, piel).
2. Se multiplica por los valores por 100 g, se suma la receta y se divide entre las raciones.

| Caso | Regla |
|---|---|
| Aceite de freír | Cuenta el que se come, estimado receta a receta en `ajustes.csv`, no todo el de la sartén |
| Hidratos | Sin la fibra, como en las etiquetas europeas |
| Vino y licores | Al cocinar queda el 35 % de las kcal del alcohol |
| Sal, agua, especias, hierbas y vinagre | No se cuentan |
| Alimentos que USDA no tiene | Se usa el más parecido, marcado «Aproximado» en la columna `nota` |
| Ingredientes sin cantidad | Cantidad estimada en `ajustes.csv` |

Lo que más puede desviar el resultado es el aceite de freír, el tamaño de las piezas y el número de raciones.

## En la app

- Las kcal se redondean a decenas, y así se muestran, se suman y se comparan con los límites.
- **Total del menú:** una ración de cada plato. La lista de la compra, en cambio, es para la receta entera.
- **Límite por día** (de 1200 a 6000 kcal): el menú cuenta como un día. Se eligen platos al azar que quepan; si ninguna combinación cabe, se avisa y se propone la de menos kcal.
- **Tope por plato** (de 200 a 2000 kcal): las recetas que lo superan no entran en el menú.
- Con un límite puesto, las recetas sin datos no entran en el menú. Sin límite sí, y el total avisa de que no están sumadas.
- Si la base descargada no trae estos datos, se toman de la copia incluida en la app, siempre que la receta tenga los mismos ingredientes.

La lógica está en `shared/nutrition.py`.

## Tablas

Texto separado por `;`, en UTF-8.

| Archivo | Contenido |
|---|---|
| `ingredientes.csv` | Valores por 100 g, alimento de USDA (`usda`, `descripcion`) y peso de cada unidad. `usda` admite mezclas, como `174036*0.5+167902*0.5`; `0` significa que no se cuenta |
| `recetas.csv` | Raciones. `confirmada`: `texto` (lo dice la receta), `sí` (revisada) o vacío (sin confirmar) |
| `ajustes.csv` | Cantidad que se come cuando no es la de la receta |

## Confirmar las raciones

Todas están confirmadas ([RACIONES.md](RACIONES.md)). Para cambiar una o confirmar una nueva:

1. En `recetas.csv`, corrige `raciones` si hace falta y escribe `sí` en `confirmada`.
2. Rehaz la lista, comprueba el resultado y vuelve a pasar los datos a la base:

```powershell
python tools\nutricion.py lista
python tools\nutricion.py calcular
```

## Pasar los datos a la base

```powershell
python tools\nutricion.py aplicar shared\data\CocinaArguinyano.json salida.json
```

Añade `raciones` y `nutricion` solo a las recetas confirmadas y en un archivo nuevo; el de entrada no se modifica.

> [!WARNING]
> Todas las apps instaladas descargan la base publicada. Antes de publicarla con estos campos hay que tener el Gestor 1.3.0: los anteriores los borran al guardar una receta.

Los tests comprueban que `shared/data/CocinaArguinyano.json` coincide con las tablas.

Si se cambian los ingredientes de una receta en el Gestor, sus datos nutricionales se quitan, porque ya no valen: hay que volver a calcularlos.

## Receta o ingrediente nuevo

Añade la receta a `recetas.csv` y los ingredientes que falten a `ingredientes.csv`. Para rellenar los valores por 100 g, descarga «SR Legacy» en CSV de FoodData Central y ejecuta:

```powershell
python tools\nutricion.py importar <carpeta de los CSV>
```
