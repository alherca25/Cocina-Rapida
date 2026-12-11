"""Nombres y unidades canónicos de los ingredientes.

`normalize_ingredient` deja igual cualquier ingrediente venga de donde venga (BD remota,
Gestor, menú guardado), para que la lista de la compra los sume en una sola línea:
  - ALIASES: variantes y erratas -> nombre canónico.
  - CATALOG: nombres canónicos; se reconocen sin distinguir mayúsculas, tildes ni plurales.
  - PANTRY: especias y básicos que se tienen en casa (en la compra van sin cantidad).
  - SHOPPING_UNITS: conversiones para sumar unidades distintas en la compra.

La lista de cambios y los casos dudosos están en docs/INGREDIENTES.md.
"""
import re
import unicodedata

ALIASES = {
    "Alachofa": "Alcachofa",
    "Fiedos": "Fideos",
    "Matequilla": "Mantequilla",
    "Pimieto morrón": "Pimiento morrón",
    "Lagarto de cedo": "Lagarto de cerdo",
    "Aceite de las abóndigas": "Aceite de oliva",
    "Aceite de las albóndigas": "Aceite de oliva",
    "Aceite de oliva virgen extra": "Aceite de oliva",
    "AOVE": "Aceite de oliva",
    "Agua caliente": "Agua",
    "Canelón": "Láminas para canelones",
    "Carne picada mixto": "Carne picada mixta",
    "Esencia vainilla": "Esencia de vainilla",
    "Lámina hojaldre": "Lámina de hojaldre",
    "Lata atún": "Atún en lata",
    "Lonchas panceta": "Lonchas de panceta",
    "Maicena": "Harina de maíz",
    "Mezcla rebozar": "Mezcla para rebozar",
    "Nata": "Nata líquida",
    "Nata montada": "Nata para montar",
    "Pan hamburguesa": "Pan de hamburguesa",
    "Parmesano": "Queso parmesano",
    "Pimentón": "Pimentón dulce",
    "Pimienta negra": "Pimienta",
    "Pimienta negra en grano": "Pimienta en grano",
    "Queso cremoso": "Queso crema",
    "Queso gratinar": "Queso rallado",
    "Queso para gratinar": "Queso rallado",
    "Sal fina": "Sal",
    "Tomillo seco": "Tomillo",
}

# Especias y básicos de despensa. En la lista de la compra: una línea y sin cantidad.
PANTRY_NAMES = [
    "Aceite de oliva", "Ajo en polvo", "Azafrán", "Canela", "Cayena", "Cayena en polvo",
    "Cebolla en polvo", "Chile en copos", "Clavo", "Comino", "Curry", "Cúrcuma", "Estragón",
    "Laurel", "Nuez moscada", "Orégano", "Perejil", "Pimentón dulce", "Pimentón picante",
    "Pimienta", "Pimienta blanca", "Pimienta en grano", "Romero", "Sal",
    "Tomillo", "Vinagre",
]
# De despensa pero contables: «2 hojas de laurel» sí es un dato de la receta.
COUNTABLE_NAMES = ["Azafrán", "Canela", "Cayena", "Laurel", "Romero", "Tomillo"]
# No son de despensa, pero «1 ud» no significa nada: es «lo que haga falta».
TO_TASTE_NAMES = ["Harina", "Mantequilla", "Mostaza", "Pan rallado", "Sal gruesa"]

_TO_TASTE_TEXTS = {"al gusto", "c/s", "c.s.", "cs", "cantidad suficiente", "una pizca", "pizca",
                   "un chorrito", "chorrito"}

# Unidad escrita -> (unidad de la app, factor)
UNIT_ALIASES = {
    "u": ("uds", 1), "ud": ("uds", 1), "ud.": ("uds", 1), "uds": ("uds", 1), "uds.": ("uds", 1),
    "unidad": ("uds", 1), "unidades": ("uds", 1),
    "g": ("g", 1), "g.": ("g", 1), "gr": ("g", 1), "gr.": ("g", 1), "grs": ("g", 1),
    "gramo": ("g", 1), "gramos": ("g", 1),
    "kg": ("g", 1000), "kilo": ("g", 1000), "kilos": ("g", 1000),
    "ml": ("mL", 1), "cl": ("mL", 10), "dl": ("mL", 100),
    "l": ("mL", 1000), "litro": ("mL", 1000), "litros": ("mL", 1000),
    "cuch": ("cuch", 1), "cuch.": ("cuch", 1), "cda": ("cuch", 1), "cdas": ("cuch", 1),
    "cucharada": ("cuch", 1), "cucharadas": ("cuch", 1),
    "cdta": ("cuch", 1 / 3), "cucharadita": ("cuch", 1 / 3), "cucharaditas": ("cuch", 1 / 3),
}
UNIT_ORDER = ["uds", "g", "mL", "cuch"]

# Conversiones seguras para la compra: 1 cucharada = 15 mL, y peso de una cucharada rasa.
_SPOON_ML = ["Esencia de vainilla", "Leche", "Mirin", "Nata líquida", "Sake", "Salsa de soja",
             "Vinagre blanco", "Vinagre de jerez", "Vinagre de módena", "Vino blanco", "Zumo de limón"]
_SPOON_G = {"Arroz": 15, "Azúcar": 15, "Azúcar moreno": 15, "Harina": 10, "Harina de maíz": 10}

CATALOG = [n.strip() for n in """
Aceite de girasol; Aceite de oliva; Aceitunas; Aceitunas negras; Agua; Agua con gas;
Ajo en polvo; Ajos frescos; Albahaca; Alcachofa; Alcaparras; Aleta de ternera; Alioli;
Almejas; Almendra; Almendra molida; Almidón de tapioca; Alubias blancas; Alubias negras;
Alubias rojas cocidas; Arándanos; Arroz; Arroz basmati; Arroz integral; Arroz largo; Atún;
Atún en lata; Azafrán; Azúcar; Azúcar glas; Azúcar moreno; Bacalao; Berenjena; Bicarbonato;
Boletus; Bonito; Borraja; Brandy; Butifarra blanca; Cabeza de ajos; Cacao en polvo;
Calabacín; Calabaza; Calamar; Caldo de ave; Caldo de carne; Caldo de pescado; Caldo de pollo;
Caldo de verduras; Canela; Canónigos; Carne de cordero picada; Carne de pimiento choricero;
Carne picada; Carne picada mixta; Carrilleras de ternera; Cayena; Cayena en polvo; Cebolla;
Cebolla dulce; Cebolla en polvo; Cebolla roja; Cebolleta; Cebollino; Cerezas; Chalota;
Champiñones; Chícharos; Chile en copos; Chocolate blanco de cobertura;
Chocolate de cobertura; Chocolate negro de cobertura; Chorizo; Cilantro; Cintas de pasta;
Codillo de cerdo; Coles de bruselas; Comino; Conejo; Copos de avena; Corteza de limón;
Corteza de naranja; Costilla de cerdo; Crocanti de almendra; Cúrcuma; Curry;
Cuscús precocido; Diente de ajo; Dorada; Eneldo; Escarola; Esencia de vainilla; Espaguetis;
Espárragos verdes; Espinacas; Espirales; Estragón; Fabes; Fettuccini; Fideos; Fideos udon;
Filetes de anchoas; Frambuesas; Fresas; Galletas; Galletas rectangulares; Gamba;
Gamba cocida; Garbanzos; Garbanzos cocidos; Garrofón; Gotas de chocolate;
Gotas de cuajo líquido de farmacia; Guindilla; Guisantes; Gulas; Harina; Harina de fuerza;
Harina de garbanzo; Harina de maíz; Harina de tempura; Harina integral; Helado;
Helado de vainilla; Hinojo; Hoja de col; Hojas de lechuga; Hueso de cañada; Hueso de jamón;
Huevas de trucha; Huevo; Huevos de codorniz; Jamón; Jamón cocido; Jamón serrano;
Jarrete de cordero; Jengibre; Judías verdes; Kétchup; Lacón; Lagarto de cerdo;
Lámina de hojaldre; Láminas de lasaña; Láminas de pasta brick; Láminas para canelones;
Laurel; Leche; Leche condensada; Leche de coco; Leche de oveja; Leche evaporada; Lechuga;
Lentejas; Lentejas cocidas; Levadura fresca; Levadura química; Levadura seca de panadero;
Lima; Limón; Lomo adobado; Lomo de cerdo; Lonchas de panceta; Lubina; Macarrones; Maíz;
Mango maduro; Manteca de cerdo; Mantequilla; Manzana; Masa madre; Mayonesa; Mejillones;
Menta; Merluza; Mermelada de albaricoque; Mezcla para rebozar; Miel; Miga de pan; Mirin;
Morcilla; Morcilla de verduras; Mostaza; Muslo de pavo; Muslo de pollo;
Muslo de pollo deshuesado; Naranja; Nata líquida; Nata para montar; Nueces;
Nueces de macadamia; Nuez moscada; Orégano; Pan de hamburguesa; Pan del día anterior;
Pan rallado; Panceta; Panceta gruesa; Pasas; Pasta corta; Pastilla de caldo de pollo; Patata;
Paté; Pechuga de pavo; Pechuga de pollo; Pedro Ximénez; Pepinillos; Pepino; Peras; Perejil;
Picatostes; Pimentón dulce; Pimentón picante; Pimienta; Pimienta en grano; Pimiento morrón;
Pimiento rojo; Pimiento verde; Pimientos del padrón; Pimientos del piquillo; Piñones;
Pipas de calabaza; Pistacho pelado; Plátano; Polenta; Pollo; Puerro; Pulpo; Queso;
Queso azul; Queso crema; Queso curado de oveja; Queso de cabra; Queso en polvo;
Queso mascarpone; Queso parmesano; Queso rallado; Ralladura de lima; Ralladura de limón;
Rama de apio; Rape; Rebanada de pan; Rigatoni; Rodajas de tomate; Romero; Sake; Sal;
Sal gruesa; Salmón; Salmón ahumado; Salmonete; Salsa de soja; Salsa de tomate; Sepia; Setas;
Sidra; Sofrito de tomate y cebolla; Solomillo de cerdo; Tagliatelle; Tahini; Tallarines;
Tapioca; Ternera; Tinta de calamar; Tomate; Tomate cherry; Tomate concentrado; Tomate frito;
Tomate maduro; Tomate pera; Tomate seco; Tomate triturado; Tomate troceado; Tomillo;
Uvas verdes; Vainilla; Vermut blanco; Vinagre; Vinagre blanco; Vinagre de jerez;
Vinagre de módena; Vino blanco; Vino de jerez; Vino de oporto; Vino tinto; Yema de huevo;
Yogur griego natural; Yogur natural; Zanahoria; Zancarrón; Zumo de limón
""".replace("\n", " ").split(";") if n.strip()]


def strip_accents(text):
    """Minúsculas y sin tildes (la ñ se conserva)."""
    text = str(text).lower().replace("ñ", "\0")
    text = "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c))
    return text.replace("\0", "ñ")


def sort_key(text):
    """Orden alfabético español: las tildes no cuentan y la ñ va tras la n."""
    return strip_accents(text).replace("ñ", "n￿")


def _fold(name):
    """Clave de comparación: sin mayúsculas, tildes, espacios de más ni plurales."""
    words = []
    for w in strip_accents(name).split():
        if len(w) > 3:
            w = w.rstrip("s")
            w = w[:-1] if w.endswith("e") else w
            w = w[:-1] + "z" if w.endswith("c") else w   # nueces / nuez
        words.append(w)
    return " ".join(words)


_CANONICAL = {_fold(n): n for n in CATALOG + PANTRY_NAMES + TO_TASTE_NAMES}
_CANONICAL.update({_fold(k): v for k, v in ALIASES.items()})
PANTRY = frozenset(PANTRY_NAMES)
COUNTABLE = frozenset(COUNTABLE_NAMES)
TO_TASTE = PANTRY | frozenset(TO_TASTE_NAMES)
SHOPPING_UNITS = {(n, "cuch"): ("mL", 15) for n in _SPOON_ML}
SHOPPING_UNITS.update({(n, "cuch"): ("g", g) for n, g in _SPOON_G.items()})


def canonical_name(name):
    """«tomates  Pera» -> «Tomate pera». Un nombre desconocido se devuelve igual."""
    name = re.sub(r"\s+", " ", str(name if name is not None else "")).strip()
    return _CANONICAL.get(_fold(name), name)


def is_pantry(name):
    return canonical_name(name) in PANTRY


def is_to_taste(name):
    """True si el ingrediente sin cantidad se muestra como «Al gusto»."""
    return canonical_name(name) in TO_TASTE


def _number(text):
    try:
        return float(text.replace(",", "."))
    except ValueError:
        return None


def normalize_ingredient(ing):
    """Copia de {nombre, cantidad, unidad} con nombre y unidad canónicos (todo strings)."""
    name = canonical_name(ing.get("nombre", ""))
    qty = str(ing.get("cantidad", "") if ing.get("cantidad") is not None else "").strip()
    unit = str(ing.get("unidad", "") if ing.get("unidad") is not None else "").strip()

    unit, factor = UNIT_ALIASES.get(unit.lower(), (unit, 1))
    number = _number(qty)
    if factor != 1 and number is not None:
        qty = f"{number * factor:.2f}".rstrip("0").rstrip(".")

    if qty.lower() in _TO_TASTE_TEXTS or qty.lower() == "nan":
        qty = unit = ""
    elif name in TO_TASTE and unit in ("uds", ""):
        # «1 ud» de sal no es una cantidad; «2 uds» de laurel (hojas), sí.
        if name not in COUNTABLE or (name == "Azafrán" and number == 1):
            qty = unit = ""
    if not qty:
        unit = ""
    return {"nombre": name, "cantidad": qty, "unidad": unit}


def unit_rank(unit):
    """Orden en que se escriben las unidades de una misma línea: «3 uds + 800 g»."""
    return UNIT_ORDER.index(unit) if unit in UNIT_ORDER else len(UNIT_ORDER)


def shopping_amount(name, qty, unit):
    """Convierte (cantidad, unidad) a la unidad en que se compra, si hay conversión segura."""
    unit_to, factor = SHOPPING_UNITS.get((name, unit), (unit, 1))
    return qty * factor, unit_to
