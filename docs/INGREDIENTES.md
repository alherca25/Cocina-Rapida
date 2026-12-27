# Ingredientes: nombres, unidades y etiquetas

Reglas en `shared/ingredients.py`. Se aplican a cualquier receta al cargarla (también las nuevas y las del Gestor), así que no hace falta corregirlas a mano.

## Lista de la compra

- Cada ingrediente ocupa una sola línea, en orden alfabético.
- **Básicos y especias** van sin cantidad, como «Al gusto»: Aceite de oliva, Ajo en polvo, Azafrán, Canela, Cayena, Cayena en polvo, Cebolla en polvo, Chile en copos, Clavo, Comino, Cúrcuma, Curry, Estragón, Laurel, Nuez moscada, Orégano, Perejil, Pimentón dulce, Pimentón picante, Pimienta, Pimienta blanca, Pimienta en grano, Romero, Sal, Tomillo, Vinagre.
- **Sin cantidad, también «Al gusto»:** Harina, Mantequilla, Mostaza, Pan rallado, Sal gruesa. Si la receta da una cantidad, se suma.
- **Se convierten para sumar** (solo en la lista, la receta no cambia): kg→g, L/dL/cL→mL, cucharadita→⅓ cucharada, y cucharadas de:
  - líquidos (15 mL): Esencia de vainilla, Leche, Mirin, Nata líquida, Sake, Salsa de soja, Vinagre blanco, Vinagre de jerez, Vinagre de módena, Vino blanco, Zumo de limón;
  - Arroz (15 g), Azúcar (15 g), Azúcar moreno (15 g), Harina (10 g), Harina de maíz (10 g). Son pesos aproximados.
- **Lo que no se puede convertir con seguridad va junto en la misma línea:** «3 uds + 800 g». Pasa, por ejemplo, con cebolla, patata, zanahoria, pollo o tomate frito.

## Nombres unificados en la base

| Antes | Ahora | Recetas |
|---|---|---|
| Aceite de las abóndigas | Aceite de oliva | 1 |
| Agua caliente | Agua | 1 |
| Alachofa | Alcachofa | 1 |
| Apio | Rama de apio | 1 |
| Canelón | Láminas para canelones | 1 |
| Carne picada mixto | Carne picada mixta | 3 |
| Champiñón | Champiñones | 2 |
| Fiedos | Fideos | 1 |
| Guindillas | Guindilla | 2 |
| Lagarto de cedo | Lagarto de cerdo | 1 |
| Lámina hojaldre | Lámina de hojaldre | 1 |
| Láminas hojaldre | Lámina de hojaldre | 1 |
| Lata atún | Atún en lata | 1 |
| Levadura | Levadura química | 5 |
| Levadura | Levadura fresca | 4 |
| Lonchas panceta | Lonchas de panceta | 1 |
| Matequilla | Mantequilla | 1 |
| Mezcla rebozar | Mezcla para rebozar | 2 |
| Nata | Nata líquida | 3 |
| Nata | Nata para montar | 1 |
| Nata montada | Nata para montar | 1 |
| Pan hamburguesa | Pan de hamburguesa | 1 |
| Pimentón | Pimentón dulce | 12 |
| Pimienta negra | Pimienta | 2 |
| Pimieto morrón | Pimiento morrón | 1 |
| Queso cremoso | Queso crema | 1 |
| Queso gratinar | Queso rallado | 1 |
| Tomates cherry | Tomate cherry | 2 |
| Tomates pera | Tomate pera | 1 |
| Tomillo seco | Tomillo | 1 |

También se corrigió «Butifarra blanca, 4 g» → 4 uds y se quitó el «1 ud» a los básicos y especias. El «1 ud» se mantiene en laurel, canela en rama, cayena, romero y tomillo, donde cuenta hojas o ramas.

### Confirmado por el propietario (11-dic-2026)

- «Pimentón» es siempre dulce y «Nata» siempre líquida. La única excepción es la mousse de fresa, que se monta: lleva nata para montar.
- El agua se queda en la lista de la compra, para quien compre agua embotellada.

### Casos dudosos

Aplicados, conviene confirmarlos:
- «Queso gratinar» → queso rallado.
- «Levadura» → química o fresca según la receta; en la coca de trampó (25 g) se ha supuesto fresca.

Sin tocar:
- Jamón / Jamón serrano. Panceta / Panceta gruesa / Lonchas de panceta. Caldo de ave / Caldo de pollo.
- Vainilla / Esencia de vainilla. Limón / corteza / ralladura / zumo. Diente de ajo / Cabeza de ajos / Ajos frescos.

## Sin gluten

Solo se etiqueta si ningún ingrediente lleva gluten **ni puede llevarlo según la marca**. Es dudoso: caldo o pastilla, embutido, jamón, panceta, adobados, tomate frito, mostaza, mayonesa, quesos rallados o de untar, azúcar glas, cacao, chocolate, curry, harinas y almidones de otros cereales, levadura, carne picada preparada, salsa de soja y avena.

De las 59 recetas que tenían la etiqueta, la conservan 21. **La pierden 38** porque llevan algo dudoso; con productos certificados sin gluten podrían recuperarla:

| Categoría | Receta | Ingrediente dudoso |
|---|---|---|
| Cremas | Sopa fría de zanahoria | Jamón |
| Cremas | Crema de calabaza y zanahoria | Caldo de verduras |
| Cremas | Vichyssoise | Caldo de verduras |
| Cremas | Crema de champiñones | Caldo de verduras |
| Verduras | Judías verdes rehogadas con jamón | Jamón serrano |
| Legumbres | Alubias blancas con butifarra | Butifarra blanca |
| Legumbres | Chícaros con codillo | Chorizo, Panceta, Tomate frito |
| Legumbres | Lentejas con chorizo y panceta | Chorizo, Panceta |
| Legumbres | Alubias con chorizo y arroz integral | Chorizo |
| Legumbres | Garbanzos con panceta ibérica | Panceta |
| Legumbres | Falafel con salsa de yogur | Harina de garbanzo |
| Legumbres | Lentejas estofadas con verduras | Caldo de verduras |
| Huevos | Rollitos de tortilla, queso y panceta | Lonchas de panceta |
| Huevos | Huevos rotos con jamón | Jamón serrano |
| Arroces | Arroz al horno | Caldo de verduras |
| Arroces | Pasteles de arroz, zanahorias y panceta | Panceta |
| Arroces | Arroz con lomo, panceta y jamón cocido | Caldo de carne, Jamón cocido, Lomo adobado, Panceta |
| Arroces | Ensalada de arroz al curry | Curry |
| Arroces | Arroz con chorizo y jamón | Chorizo, Jamón |
| Arroces | Arroz con tortilla y panceta | Panceta gruesa |
| Arroces | Risotto con panceta y pollo | Panceta, Queso rallado |
| Arroces | Risotto de champiñones con solomillo de cerdo | Caldo de verduras |
| Arroces | Arroz familiar | Caldo de pollo, Chorizo |
| Arroces | Arroz negro con sepia | Alioli, Caldo de pescado, Tinta de calamar |
| Arroces | Arroz con verduras de temporada | Caldo de verduras |
| Carnes | Carrilleras de ternera con pastel de patata | Harina de maíz, Panceta, Queso rallado |
| Carnes | Guiso de jarretes de cordero con arroz | Caldo de carne |
| Carnes | Pavo en salsa con patatas fritas | Harina de maíz |
| Carnes | Sarmale | Carne picada mixta, Polenta |
| Carnes | Estofado de ternera con patatas | Caldo de carne |
| Pescados | Brocheta de salmón con salsa de yogur | Mayonesa |
| Pescados | Salmón al limón con borraja | Harina de maíz, Mostaza |
| Pescados | Salmón cajún al horno | Cebolla en polvo, Mostaza |
| Postres | Flan de chocolate con nata | Cacao en polvo |
| Postres | Mousse de fresa | Azúcar glas |
| Postres | Tortilla de chocolate con chantillí | Azúcar glas, Cacao en polvo, Chocolate negro de cobertura |
| Postres | Natillas caseras | Harina de maíz |
| Panes | Panecillos de queso | Almidón de tapioca, Queso rallado |

Recetas nuevas sin la etiqueta por la misma razón:

| Categoría | Receta | Ingrediente dudoso |
|---|---|---|
| Cremas | Crema de guisantes | Caldo de verduras |
| Legumbres | Hummus | Tahini |
| Legumbres | Curry de garbanzos | Tomate frito, Curry |
| Legumbres | Ensalada de lentejas | Mostaza |
| Carnes | Pollo al chilindrón | Jamón serrano |
| Pescados | Marmitako de bonito | Tomate frito |
| Postres | Tarta de Santiago | Azúcar glas |
| Postres | Crema catalana | Harina de maíz |

## Vegetariano

Sin carne, pescado, marisco ni caldos hechos con ellos; sí huevo, leche y miel. Revisadas todas: las 43 etiquetas existentes son correctas y no faltaba ninguna. Dudas para quien sea estricto: los quesos con cuajo animal (parmesano, entre otros) y la grasa del hojaldre o las galletas.

## Recetas nuevas

28 recetas redactadas con palabras propias a partir de Bonviveur. La app muestra al final de cada una su origen y la dirección, que se puede pulsar; en la base va en el campo `fuente`.

| Categoría | Receta | Etiquetas |
|---|---|---|
| Sopas | [Ajoblanco](https://bonviveur.com/es/recetas/ajoblanco-casero) | Vegetariano |
| Sopas | [Sopa minestrone](https://bonviveur.com/es/recetas/sopa-minestrone-casera) | Vegetariano |
| Cremas | [Crema de guisantes](https://bonviveur.com/es/recetas/crema-de-guisantes) | Vegetariano |
| Verduras | [Espinacas con pasas y piñones](https://bonviveur.com/es/recetas/espinacas-con-pasas-y-pinones) | Vegetariano, Sin gluten |
| Verduras | [Champiñones al ajillo](https://bonviveur.com/es/recetas/champinones-ajillo) | Vegetariano, Sin gluten |
| Verduras | [Ratatouille](https://bonviveur.com/es/recetas/ratatouille-casero) | Vegetariano, Sin gluten |
| Verduras | [Piperrada](https://bonviveur.com/es/recetas/piperrada) | Vegetariano, Sin gluten |
| Verduras | [Patatas a la importancia](https://bonviveur.com/es/recetas/patatas-importancia) | Vegetariano |
| Legumbres | [Hummus](https://bonviveur.com/es/recetas/hummus) | Vegetariano |
| Legumbres | [Curry de garbanzos](https://bonviveur.com/es/recetas/curry-de-garbanzos) | Vegetariano |
| Legumbres | [Chili sin carne](https://bonviveur.com/es/recetas/chili-sin-carne) | Vegetariano, Sin gluten |
| Legumbres | [Ensalada de lentejas](https://bonviveur.com/es/recetas/ensalada-de-lentejas-casera) | Vegetariano |
| Huevos | [Revuelto de setas](https://bonviveur.com/es/recetas/revuelto-de-setas) | Vegetariano, Sin gluten |
| Huevos | [Tortilla de calabacín](https://bonviveur.com/es/recetas/tortilla-de-calabacin) | Vegetariano, Sin gluten |
| Arroces | [Arroz a la cubana](https://bonviveur.com/es/recetas/arroz-cubana) | Vegetariano, Sin gluten |
| Pastas | [Espaguetis al pesto](https://bonviveur.com/es/recetas/espaguetis-al-pesto) | Vegetariano |
| Carnes | [Pollo al chilindrón](https://bonviveur.com/es/recetas/pollo-chilindron) | — |
| Carnes | [Conejo al ajillo](https://bonviveur.com/es/recetas/conejo-ajillo) | Sin gluten |
| Pescados | [Marmitako de bonito](https://bonviveur.com/es/recetas/marmitako-bonito) | — |
| Pescados | [Bacalao al pil pil](https://bonviveur.com/es/recetas/bacalao-pil-pil) | Sin gluten |
| Pescados | [Dorada a la sal](https://bonviveur.com/es/recetas/dorada-a-la-sal) | Sin gluten |
| Pescados | [Atún encebollado](https://bonviveur.com/es/recetas/atun-encebollado-casero) | Sin gluten |
| Pescados | [Pulpo a la gallega](https://bonviveur.com/es/recetas/pulpo-gallega) | Sin gluten |
| Postres | [Tarta de Santiago](https://bonviveur.com/es/recetas/tarta-de-santiago) | Vegetariano |
| Postres | [Crema catalana](https://bonviveur.com/es/recetas/crema-catalana-casera) | Vegetariano |
| Postres | [Manzanas asadas](https://bonviveur.com/es/recetas/manzanas-asadas) | Vegetariano, Sin gluten |
| Panes | [Pan de molde](https://bonviveur.com/es/recetas/pan-de-molde) | Vegetariano |
| Panes | [Pan naan](https://bonviveur.com/es/recetas/pan-naan-indio) | Vegetariano |
