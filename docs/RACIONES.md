# Raciones de las recetas: para confirmar

Generado con `python tools/nutricion.py lista`; no editar a mano. Las raciones se cambian en `tools/nutricion/recetas.csv`.

Las kcal son por ración y aproximadas. Cambiar las raciones cambia las kcal en proporción: con el doble de raciones, la mitad de kcal.

- **27 por revisar primero:** hay dos lecturas posibles o el resultado llama la atención.
- **63 con propuesta razonable:** la receta no lo dice, pero las cantidades encajan.
- **64 ya resueltas:** el texto de la receta dice cuántas raciones son.

## 1. Revisar primero

| N.º | Receta | Tipo | Propuesta | kcal | Otra opción | kcal | Por qué |
|--:|---|---|--:|--:|--:|--:|---|
| 1 | Pastel de patatas, jamón cocido y panceta | Verduras | **6** | 412 | 4 | 618 | Lleva 150 g de panceta, 680 g de patata, 277 g de huevo |
| 2 | Guiso del maestro | Legumbres | **6** | 506 | 4 | 759 | Lleva 300 g de fideos, 250 g de garbanzos, 200 g de jamón |
| 3 | Fabada asturiana | Legumbres | **6** | 721 | 4 | 1081 | Lleva 500 g de fabes, 250 g de morcilla, 150 g de panceta |
| 4 | Tortilla de patatas | Huevos | **4** | 395 | 6 | 264 | Lleva 680 g de patata, 333 g de huevo, 135 g de cebolla |
| 5 | Huevos rotos con jamón | Huevos | **2** | 843 | 4 | 422 | Lleva 680 g de patata, 222 g de huevo, 100 g de jamón serrano |
| 6 | Huevos al plato con tomate y pimientos | Huevos | **2** | 461 | 4 | 230 | Un huevo o dos por persona. Lleva 222 g de huevo, 400 g de tomate triturado, 135 g de cebolla |
| 7 | Croquetas de arroz con pollo y espinacas | Arroces | **4** | 694 | 3 | 926 | 5 croquetas por plato, pero no dice cuántas salen |
| 8 | Arroz familiar | Arroces | **4** | 788 | 6 | 525 | Lleva 612 g de pollo, 300 g de arroz, 100 g de chorizo |
| 9 | Paella valenciana | Arroces | **6** | 691 | 4 | 1036 | Lleva 400 g de arroz, 408 g de pollo, 150 g de garrofón |
| 10 | Lasaña de hortalizas con queso | Pastas | **6** | 524 | 4 | 786 | 9 láminas en 3 capas: fuente mediana. Lleva 162 g de láminas de lasaña, 125 g de queso curado de oveja, 721 g de leche |
| 11 | Pastel de macarrones y pollo | Pastas | **6** | 532 | 4 | 797 | Lleva 250 g de macarrones, 200 g de nata líquida, 100 g de queso rallado |
| 12 | Fideos a la cazuela con costilla | Pastas | **4** | 866 | 6 | 577 | Lleva 400 g de fideos, 420 g de costilla de cerdo, 40 g de paté |
| 13 | Tallarines con panceta y queso | Pastas | **6** | 861 | 4 | 1291 | Lleva 400 g de panceta, 400 g de tallarines, 100 g de queso curado de oveja |
| 14 | Macarrones con chorizo gratinados | Pastas | **6** | 554 | 4 | 831 | Lleva 400 g de macarrones, 200 g de carne picada, 150 g de chorizo |
| 15 | Albóndigas con tomate y puré de patata | Carnes | **4** | 947 | 6 | 631 | Lleva 700 g de carne picada mixta, 700 g de sofrito de tomate y cebolla, 680 g de patata |
| 16 | Albóndigas en salsa de almendras | Carnes | **6** | 791 | 4 | 1186 | Lleva 700 g de carne picada mixta, 150 g de almendra, 100 g de miga de pan |
| 17 | Guiso de pollo y costillas con patatas y tortilla de arroz | Carnes | **6** | 528 | 4 | 792 | Lleva 1190 g de patata, 280 g de costilla de cerdo, 238 g de pollo |
| 18 | Moussaka de cordero | Carnes | **6** | 795 | 4 | 1192 | Lleva 600 g de carne de cordero picada, 618 g de leche, 100 g de queso rallado |
| 19 | Albóndigas de pollo con salsa de mango y curry | Carnes | **4** | 925 | 6 | 616 | Lleva 500 g de nata líquida, 750 g de pechuga de pollo, 100 g de harina |
| 20 | Solomillo de cerdo a la pimienta | Carnes | **4** | 352 | 3 | 470 | Lleva 600 g de solomillo de cerdo, 200 g de nata líquida, 48 g de brandy |
| 21 | Bacalao gratinado con mayonesa de ajo fresco | Pescados | **4** | 1003 | 6 | 668 | 4 rebanadas, una por plato; muchas kcal por los 250 ml de aceite de la mayonesa |
| 22 | Salmonete en costra de hojaldre con espárragos | Pescados | **4** | 1015 | 6 | 677 | 8 salmonetes, 2 por plato; muchas kcal por el hojaldre |
| 23 | Lubina al horno con patatas panaderas | Pescados | **2** | 981 | 4 | 490 | Una lubina por persona o media. Lleva 680 g de patata, 500 g de lubina, 135 g de cebolla |
| 24 | Mejillones a la marinera | Pescados | **4** | 229 | 2 | 457 | Ración principal (2) o de aperitivo (4). Lleva 450 g de mejillones, 200 g de tomate triturado, 135 g de cebolla |
| 25 | Sándwich helado | Postres | **4** | 981 | 8 | 490 | La receta pone 2 sándwiches por plato (salen 8); con 8 raciones sería uno |
| 26 | Quiche de panceta y queso | Panes | **6** | 703 | 8 | 527 | Lleva 200 g de panceta, 200 g de harina, 100 g de mantequilla |
| 27 | Bollos de pan integral | Panes | **10** | 194 | 5 | 388 | 5 bollos; medio bollo por ración |

## 2. Propuesta razonable

| N.º | Receta | Tipo | Propuesta | kcal | Otra opción | kcal | Por qué |
|--:|---|---|--:|--:|--:|--:|---|
| 28 | Sopa de udon con pollo | Sopas | **4** | 335 |  |  | Lleva 150 g de fideos udon, 125 g de pechuga de pollo, 135 g de cebolla |
| 29 | Gazpacho andaluz | Sopas | **4** | 258 |  |  | Lleva 950 g de tomate pera, 212 g de pepino, 82 g de pimiento verde |
| 30 | Sopa de ajo castellana | Sopas | **4** | 332 |  |  | Lleva 150 g de pan del día anterior, 111 g de huevo, 80 g de jamón serrano |
| 31 | Crema de calabaza y zanahoria | Cremas | **4** | 327 |  |  | Lleva 560 g de calabaza, 100 g de nata líquida, 30 g de pipas de calabaza |
| 32 | Vichyssoise | Cremas | **4** | 322 |  |  | Lleva 200 g de nata líquida, 504 g de puerro, 40 g de mantequilla |
| 33 | Crema de champiñones | Cremas | **4** | 197 |  |  | Lleva 170 g de patata, 475 g de champiñones, 154 g de leche |
| 34 | Albóndigas de hortalizas | Verduras | **4** | 497 |  |  | Lleva 340 g de patata, 50 g de pan rallado, 40 g de harina |
| 35 | Pastel de calabacín al horno | Verduras | **4** | 457 |  |  | Lleva 100 g de queso rallado, 100 g de nata líquida, 250 g de tomate frito |
| 36 | Pisto con huevo frito | Verduras | **4** | 397 |  |  | 4 huevos fritos, uno por ración |
| 37 | Escalivada | Verduras | **4** | 276 |  |  | Lleva 552 g de berenjena, 492 g de pimiento rojo, 270 g de cebolla |
| 38 | Judías verdes rehogadas con jamón | Verduras | **4** | 282 |  |  | Lleva 340 g de patata, 100 g de jamón serrano, 570 g de judías verdes |
| 39 | Alubias blancas con butifarra | Legumbres | **4** | 877 |  |  | 4 butifarras, una por ración |
| 40 | Falafel con salsa de yogur | Legumbres | **4** | 677 |  |  | Lleva 300 g de garbanzos, 100 g de harina de garbanzo, 125 g de yogur griego natural |
| 41 | Lentejas estofadas con verduras | Legumbres | **4** | 449 |  |  | Lleva 300 g de lentejas, 170 g de patata, 1500 g de caldo de verduras |
| 42 | Garbanzos con espinacas | Legumbres | **4** | 477 |  |  | Lleva 800 g de garbanzos cocidos, 400 g de espinacas, 30 g de rebanada de pan |
| 43 | Huevos escoceses | Huevos | **4** | 754 |  |  | 8 huevos, 2 por plato |
| 44 | Arroz al horno | Arroces | **4** | 614 |  |  | Lleva 300 g de arroz, 150 g de garbanzos, 340 g de patata |
| 45 | Arroz con costilla de cerdo | Arroces | **4** | 706 |  |  | Lleva 420 g de costilla de cerdo, 300 g de arroz, 126 g de puerro |
| 46 | Arroz con lomo, panceta y jamón cocido | Arroces | **4** | 751 |  |  | Lleva 300 g de arroz, 360 g de lomo adobado, 100 g de panceta |
| 47 | Arroz con tortilla y panceta | Arroces | **4** | 738 |  |  | Lleva 180 g de panceta gruesa, 250 g de arroz basmati, 222 g de huevo |
| 48 | Risotto con panceta y pollo | Arroces | **4** | 757 |  |  | Lleva 300 g de arroz, 280 g de muslo de pollo, 100 g de panceta |
| 49 | Arroz negro con sepia | Arroces | **4** | 758 |  |  | Lleva 400 g de arroz, 56 g de alioli, 400 g de sepia |
| 50 | Arroz con verduras de temporada | Arroces | **4** | 578 |  |  | Lleva 350 g de arroz, 240 g de alcachofa, 276 g de berenjena |
| 51 | Rigatoni con setas y pollo | Pastas | **4** | 623 |  |  | Lleva 320 g de rigatoni, 60 g de queso rallado, 125 g de pechuga de pollo |
| 52 | Tallarines con jamón y panceta | Pastas | **4** | 551 |  |  | Lleva 300 g de tallarines, 100 g de panceta, 100 g de jamón serrano |
| 53 | Espaguetis con tomate y albahaca | Pastas | **4** | 576 |  |  | Lleva 400 g de espaguetis, 60 g de queso parmesano, 500 g de tomate cherry |
| 54 | Fideuá | Pastas | **4** | 753 |  |  | Lleva 400 g de fideos, 56 g de alioli, 225 g de calamar |
| 55 | Aleta rellena de pimientos y tortilla | Carnes | **6** | 526 | 4 | 789 | 24 coles, 4 por plato |
| 56 | Brochetas de pollo con salsa teriyaki | Carnes | **4** | 495 |  |  | 12 brochetas |
| 57 | Crepes de pavo, puerro y queso | Carnes | **4** | 545 |  |  | 2 crepes por plato |
| 58 | Guiso de jarretes de cordero con arroz | Carnes | **4** | 1108 |  |  | 4 jarretes, uno por plato |
| 59 | Lagarto con patatas hasselback | Carnes | **4** | 781 |  |  | 4 patatas, una por plato |
| 60 | Pollo al ajillo | Carnes | **4** | 617 |  |  | Lleva 816 g de pollo, 36 g de diente de ajo, 150 g de vino blanco |
| 61 | Estofado de ternera con patatas | Carnes | **4** | 582 |  |  | Lleva 800 g de ternera, 680 g de patata, 200 g de vino tinto |
| 62 | Bacalao a la riojana con guindillas fritas | Pescados | **4** | 417 |  |  | Lomos cortados en dos, un trozo por plato |
| 63 | Brocheta de salmón con salsa de yogur | Pescados | **4** | 543 |  |  | 4 brochetas, una por ración |
| 64 | Hamburguesa de salmón | Pescados | **4** | 700 |  |  | 4 hamburguesas |
| 65 | Rape al vapor con crema de calabaza | Pescados | **4** | 455 |  |  | 8 medallones, 2 por plato |
| 66 | Bacalao a la tranca | Pescados | **4** | 428 |  |  | Un lomo de bacalao por plato |
| 67 | Atún con puré de patata y cebolla | Pescados | **4** | 605 |  |  | 12 pimientos, 3 por plato |
| 68 | Calamares a la romana | Pescados | **4** | 549 |  |  | Lleva 170 g de harina, 525 g de calamar, 111 g de huevo |
| 69 | Merluza en salsa verde | Pescados | **4** | 377 |  |  | Lleva 800 g de merluza, 62 g de almejas, 250 g de caldo de pescado |
| 70 | Flan de chocolate con nata | Postres | **6** | 320 | 4 | 479 | Lleva 150 g de nata para montar, 100 g de azúcar, 222 g de huevo |
| 71 | Tarta de galletas y chocolate con macadamia | Postres | **8** | 502 | 10 | 402 | Lleva 340 g de chocolate de cobertura, 210 g de galletas rectangulares, 200 g de queso crema |
| 72 | Palmeritas de chocolate | Postres | **8** | 352 | 6 | 470 | Lleva 230 g de lámina de hojaldre, 125 g de chocolate negro de cobertura, 125 g de chocolate blanco de cobertura |
| 73 | Peras al vino con yogur | Postres | **4** | 251 |  |  | 4 peras, una por plato |
| 74 | Tarta de arándanos | Postres | **10** | 425 | 8 | 531 | Lleva 430 g de harina, 180 g de mantequilla, 200 g de azúcar |
| 75 | Tarta de cerezas | Postres | **10** | 493 | 12 | 411 | Lleva 450 g de harina, 180 g de mantequilla, 300 g de azúcar |
| 76 | Tarta de chocolate del diablo | Postres | **12** | 395 | 10 | 474 | Lleva 205 g de mantequilla, 265 g de azúcar glas, 234 g de azúcar |
| 77 | Tarta de manzana clásica | Postres | **8** | 364 | 6 | 485 | Lleva 275 g de harina, 125 g de mantequilla, 634 g de manzana |
| 78 | Torrija caramelizada con helado | Postres | **4** | 257 |  |  | 4 medias rebanadas, una por plato |
| 79 | Tortilla de chocolate con chantillí | Postres | **4** | 681 |  |  | 2 tortillas, media por plato |
| 80 | Arroz con leche | Postres | **6** | 272 | 4 | 407 | Lleva 1030 g de leche, 150 g de arroz, 120 g de azúcar |
| 81 | Natillas caseras | Postres | **6** | 272 | 4 | 408 | Lleva 1030 g de leche, 150 g de azúcar, 108 g de yema de huevo |
| 82 | Bizcocho de yogur | Postres | **10** | 322 | 8 | 402 | Lleva 250 g de azúcar, 250 g de harina, 166 g de huevo |
| 83 | Focaccia | Panes | **6** | 298 | 8 | 224 | Lleva 275 g de harina, 35 g de mantequilla, 129 g de leche |
| 84 | Pan de chocolate | Panes | **12** | 217 | 10 | 261 | Lleva 500 g de harina, 60 g de gotas de chocolate, 125 g de masa madre |
| 85 | Coca de trampó con atún | Panes | **6** | 524 | 8 | 393 | Lleva 375 g de harina, 60 g de manteca de cerdo, 150 g de atún en lata |
| 86 | Tartaletas de avena rellenas de pisto y lomo | Panes | **4** | 514 |  |  | 4 tartaletas |
| 87 | Pan casero | Panes | **10** | 182 | 8 | 227 | Pan: unos 75 g por ración. Lleva 500 g de harina de fuerza, 10 g de levadura fresca |
| 88 | Panecillos de queso | Panes | **6** | 320 | 4 | 481 | Lleva 250 g de almidón de tapioca, 120 g de queso rallado, 55 g de huevo |
| 89 | Pan de molde | Panes | **10** | 164 | 8 | 204 | Pan: una o dos rebanadas por ración. Lleva 300 g de harina de fuerza, 50 g de mantequilla, 175 g de leche |
| 90 | Pan naan | Panes | **6** | 285 |  |  | 6 panes, uno por ración |

## 3. Ya resueltas por el texto

| Receta | Tipo | Raciones | kcal |
|---|---|--:|--:|
| Salmorejo con guindillas fritas | Sopas | 4 | 393 |
| Sopa de cocido con tapioca | Sopas | 4 | 451 |
| Ajoblanco | Sopas | 4 | 414 |
| Sopa minestrone | Sopas | 4 | 297 |
| Crema de calabacín | Cremas | 4 | 387 |
| Sopa fría de zanahoria | Cremas | 4 | 252 |
| Crema de guisantes | Cremas | 4 | 223 |
| Berenjenas rellenas con bechamel de queso azul | Verduras | 4 | 459 |
| Espinacas con pasas y piñones | Verduras | 2 | 400 |
| Champiñones al ajillo | Verduras | 4 | 133 |
| Ratatouille | Verduras | 4 | 287 |
| Piperrada | Verduras | 4 | 116 |
| Patatas a la importancia | Verduras | 4 | 478 |
| Chícaros con codillo | Legumbres | 6 | 719 |
| Lentejas con chorizo y panceta | Legumbres | 4 | 713 |
| Alubias con panceta asada | Legumbres | 4 | 845 |
| Alubias con chorizo y arroz integral | Legumbres | 4 | 640 |
| Garbanzos con panceta ibérica | Legumbres | 4 | 789 |
| Lentejas con zanahorias y cúrcuma | Legumbres | 4 | 491 |
| Hummus | Legumbres | 4 | 285 |
| Curry de garbanzos | Legumbres | 4 | 417 |
| Chili sin carne | Legumbres | 2 | 346 |
| Ensalada de lentejas | Legumbres | 2 | 569 |
| Huevos napoleón | Huevos | 4 | 624 |
| Rollitos de tortilla, queso y panceta | Huevos | 4 | 690 |
| Huevos teresita | Huevos | 4 | 538 |
| Revuelto de setas | Huevos | 2 | 217 |
| Tortilla de calabacín | Huevos | 4 | 190 |
| Pasteles de arroz, zanahorias y panceta | Arroces | 4 | 587 |
| Ensalada de arroz al curry | Arroces | 4 | 611 |
| Arroz cuatro delicias | Arroces | 4 | 484 |
| Arroz con chorizo y jamón | Arroces | 4 | 542 |
| Risotto de champiñones con solomillo de cerdo | Arroces | 4 | 662 |
| Arroz a la cubana | Arroces | 4 | 765 |
| Canelones a la boloñesa | Pastas | 4 | 926 |
| Cintas con tomate y queso | Pastas | 4 | 476 |
| Espirales con sofrito y anchoas | Pastas | 4 | 687 |
| Fettuccini alfredo con salmón | Pastas | 4 | 1174 |
| Tagliatelle a la carbonara | Pastas | 4 | 830 |
| Canelones de pescado y hortalizas | Pastas | 4 | 668 |
| Espaguetis al pesto | Pastas | 2 | 738 |
| Carrilleras de ternera con pastel de patata | Carnes | 4 | 832 |
| Pavo en salsa con patatas fritas | Carnes | 4 | 606 |
| Sarmale | Carnes | 6 | 732 |
| Ternera guisada con setas | Carnes | 6 | 619 |
| Pollo al chilindrón | Carnes | 4 | 551 |
| Conejo al ajillo | Carnes | 2 | 637 |
| Bacalao fresco con cuscús | Pescados | 4 | 404 |
| Gulas al ajillo con huevo flor | Pescados | 4 | 306 |
| Merluza a la sidra con patatas | Pescados | 4 | 532 |
| Salmón al limón con borraja | Pescados | 4 | 626 |
| Salmón cajún al horno | Pescados | 4 | 595 |
| Brocheta de bonito con salsa teriyaki y guindillas | Pescados | 4 | 314 |
| Marmitako de bonito | Pescados | 3 | 353 |
| Bacalao al pil pil | Pescados | 2 | 747 |
| Dorada a la sal | Pescados | 2 | 326 |
| Atún encebollado | Pescados | 2 | 629 |
| Pulpo a la gallega | Pescados | 4 | 356 |
| Mousse de fresa | Postres | 4 | 315 |
| Cuajada con salsa de fresa | Postres | 4 | 204 |
| Pastelitos de queso con mermelada | Postres | 4 | 517 |
| Tarta de Santiago | Postres | 8 | 379 |
| Crema catalana | Postres | 6 | 159 |
| Manzanas asadas | Postres | 2 | 198 |
