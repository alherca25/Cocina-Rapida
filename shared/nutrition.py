"""Nutrición por ración, total del menú y límites de kcal (sin interfaz).

Cada receta puede llevar "raciones" y "nutricion" (valores de UNA ración), que calcula
tools/nutricion.py. Son estimaciones: las kcal se redondean a decenas nada más leerlas, y con
ese valor se muestran, se suman y se comparan con los límites, para que las cuentas cuadren.

El menú cuenta como un día y de cada plato se come una ración.
"""
import random

from i18n import _

NOTE = "Valores estimados. No son consejo médico."
SOURCE = "Datos: U.S. Department of Agriculture, FoodData Central (fdc.nal.usda.gov)."

MACROS = ("proteinas", "grasas", "hidratos")
LIMIT_RANGES = {"dia": (1200, 6000), "plato": (200, 2000)}   # kcal
NO_LIMITS = {"dia": 0, "plato": 0}                           # 0 = sin límite


# ---------------------------------------------------------------------------
# Valores
# ---------------------------------------------------------------------------
def serving(recipe):
    """{"kcal", "proteinas", "grasas", "hidratos"} de una ración, en enteros; None si no hay datos."""
    data = recipe.get("nutricion")
    try:
        return {"kcal": 10 * round(float(data["kcal"]) / 10),
                **{name: round(float(data[name])) for name in MACROS}}
    except (KeyError, TypeError, ValueError, OverflowError):
        return None


def kcal(recipe):
    values = serving(recipe)
    return values["kcal"] if values else None


def menu_total(dishes):
    """(suma de una ración de cada plato, platos sin datos). La suma es None si no hay ninguno con datos."""
    known = [v for v in map(serving, dishes) if v]
    total = {name: sum(v[name] for v in known) for name in ("kcal", *MACROS)} if known else None
    return total, len(dishes) - len(known)


def over_limit(dishes, limits):
    """kcal que el menú pasa del límite del día (0 si no se pasa o no hay límite)."""
    total, _missing = menu_total(dishes)
    if not total or not limits["dia"]:
        return 0
    return max(0, total["kcal"] - limits["dia"])


def fill_missing(db, reference):
    """Completa las recetas de `db` sin datos con los de `reference` (ambas normalizadas).

    La base publicada puede no llevar todavía estos campos, o haberlos perdido al guardarla con
    un Gestor antiguo. Sólo se copian si la receta tiene los mismos ingredientes.
    """
    index = {(category, r["nombre"]): r for category, recipes in reference.items() for r in recipes}
    for category, recipes in db.items():
        for recipe in recipes:
            known = index.get((category, recipe["nombre"]))
            if (known and "nutricion" in known and "nutricion" not in recipe
                    and recipe["ingredientes"] == known["ingredientes"]
                    and recipe.get("raciones", known["raciones"]) == known["raciones"]):
                recipe["raciones"] = known["raciones"]
                recipe["nutricion"] = dict(known["nutricion"])


# ---------------------------------------------------------------------------
# Textos
# ---------------------------------------------------------------------------
def values_text(values):
    """≈ 520 kcal · proteínas 30 g · grasas 20 g · hidratos 45 g"""
    return _("≈ {kcal} kcal · proteínas {p} g · grasas {g} g · hidratos {h} g").format(
        kcal=values["kcal"], p=values["proteinas"], g=values["grasas"], h=values["hidratos"])


def servings_text(recipe):
    n = recipe.get("raciones")
    if not n:
        return ""
    return _("La receta es para 1 ración.") if n == 1 else _("La receta es para {n} raciones.").format(n=n)


def missing_text(missing):
    if not missing:
        return ""
    return (_("1 plato sin datos: no está sumado.") if missing == 1
            else _("{n} platos sin datos: no están sumados.").format(n=missing))


def limit_text(dishes, limits):
    """Cómo queda el menú frente al límite del día ("" si no hay límite o no hay datos)."""
    total, _missing = menu_total(dishes)
    if not total or not limits["dia"]:
        return ""
    left = limits["dia"] - total["kcal"]
    text = _("Límite de {limit} kcal al día: quedan {n}.") if left >= 0 \
        else _("Límite de {limit} kcal al día: te pasas {n}.")
    return text.format(limit=limits["dia"], n=abs(left))


# ---------------------------------------------------------------------------
# Límites
# ---------------------------------------------------------------------------
def parse_limit(text, name):
    """kcal escritas por el usuario; vacío = 0 (sin límite). ValueError, con el motivo, si no valen."""
    text = str(text if text is not None else "").strip()
    if text in ("", "0"):
        return 0
    low, high = LIMIT_RANGES[name]
    value = int(text) if text.isascii() and text.isdigit() and len(text) <= 5 else -1
    if not low <= value <= high:
        message = (_("El límite por día debe estar entre {low} y {high} kcal.") if name == "dia"
                   else _("El tope por plato debe estar entre {low} y {high} kcal."))
        raise ValueError(message.format(low=low, high=high))
    return value


def saved_limits(data):
    """Límites leídos de un archivo: lo que falte o no valga queda sin límite."""
    limits = dict(NO_LIMITS)
    for name in limits:
        try:
            limits[name] = parse_limit((data or {}).get(name), name)
        except (AttributeError, ValueError):
            pass
    return limits


def within_limits(recipes, limits):
    """Recetas que pueden entrar en el menú. Con un límite puesto, las que no tienen datos no
    entran: no se puede saber si lo cumplen."""
    active = [value for value in limits.values() if value]
    if not active:
        return list(recipes)
    return [r for r in recipes if kcal(r) is not None and kcal(r) <= min(active)]


def pick_dishes(pools, amounts, day_limit):
    """Elige al azar amounts[c] recetas de cada pools[c] sin pasar de day_limit kcal en total.

    Si ninguna combinación cabe, devuelve la de menos kcal.
    """
    pools = {c: sorted(recipes, key=kcal) for c, recipes in pools.items()}
    amounts = {c: min(amounts[c], len(pools[c])) for c in pools}

    def lowest(skip_category=None, skip=None):
        """Mínimo de kcal de los platos que faltan, sin contar con la receta `skip`."""
        total = 0
        for c, n in amounts.items():
            pool = [r for r in pools[c] if r is not skip] if c == skip_category else pools[c]
            total += sum(kcal(r) for r in pool[:n])
        return total

    if lowest() > day_limit:
        return {c: pools[c][:n] for c, n in amounts.items()}
    chosen = {c: [] for c in pools}
    left = day_limit
    slots = [c for c, n in amounts.items() for _i in range(n)]
    random.shuffle(slots)   # que la primera categoría no se lleve siempre más kcal
    for c in slots:
        amounts[c] -= 1
        # Siempre queda alguna: la de menos kcal cabe, porque cabía el mínimo.
        dish = next(r for r in random.sample(pools[c], len(pools[c]))
                    if kcal(r) + lowest(c, r) <= left)
        pools[c] = [r for r in pools[c] if r is not dish]
        chosen[c].append(dish)
        left -= kcal(dish)
    return chosen
