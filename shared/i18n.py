"""Idiomas de la interfaz.

Las claves son el texto en español: _("Generar menú") devuelve la traducción del
idioma activo o el propio texto si no hay traducción (el español es el original,
así que una frase sin traducir nunca rompe la app).

Las recetas (nombres, pasos, ingredientes) se traducen aparte: recipe_translation.py.
Para añadir un idioma: crea su tabla aquí, añádelo a LANGUAGES y genera la traducción
de las recetas con tools/translate_db.py.
"""
import locale

LANGUAGES = {"es": "Español", "en": "English"}
DEFAULT = "es"
_current = DEFAULT

EN = {
    # Categorías (claves de la BD) y filtros
    "Sopas": "Soups",
    "Cremas": "Cream soups",
    "Verduras": "Vegetables",
    "Legumbres": "Legumes",
    "Huevos": "Eggs",
    "Arroces": "Rice dishes",
    "Pastas": "Pasta",
    "Carnes": "Meat",
    "Pescados": "Fish",
    "Postres": "Desserts",
    "Panes": "Breads",
    "Todas": "All",
    "Todo": "All",
    "Vegetariano": "Vegetarian",
    "Sin gluten": "Gluten-free",
    # Unidades
    "uds": "pcs",
    "g": "g",
    "mL": "mL",
    "cuch": "tbsp",
    "Al gusto": "To taste",
    # Comunes (mobile_ui / functions)
    "Aceptar": "OK",
    "Cancelar": "Cancel",
    "Sí": "Yes",
    "Cargando...": "Loading...",
    "Compartir": "Share",
    "Copiado al portapapeles.": "Copied to clipboard.",
    "Personales": "Personal",
    "Ingredientes": "Ingredients",
    "Elaboración": "Method",
    # Nutrición (nutrition / functions)
    "Valores estimados. No son consejo médico.": "Estimated values. Not medical advice.",
    "Datos: U.S. Department of Agriculture, FoodData Central (fdc.nal.usda.gov).":
        "Data: U.S. Department of Agriculture, FoodData Central (fdc.nal.usda.gov).",
    "≈ {kcal} kcal · proteínas {p} g · grasas {g} g · hidratos {h} g":
        "≈ {kcal} kcal · protein {p} g · fat {g} g · carbs {h} g",
    "La receta es para 1 ración.": "The recipe makes 1 serving.",
    "La receta es para {n} raciones.": "The recipe makes {n} servings.",
    "1 plato sin datos: no está sumado.": "1 dish without data: not included.",
    "{n} platos sin datos: no están sumados.": "{n} dishes without data: not included.",
    "Límite de {limit} kcal al día: quedan {n}.": "Limit of {limit} kcal a day: {n} left.",
    "Límite de {limit} kcal al día: te pasas {n}.": "Limit of {limit} kcal a day: {n} over.",
    "El límite por día debe estar entre {low} y {high} kcal.":
        "The daily limit must be between {low} and {high} kcal.",
    "El tope por plato debe estar entre {low} y {high} kcal.":
        "The limit per dish must be between {low} and {high} kcal.",
    "Por ración: {values}": "Per serving: {values}",
    "Total del menú, una ración de cada plato: {values}": "Menu total, one serving of each dish: {values}",
    "kcal": "kcal",
    "proteínas": "protein",
    "grasas": "fat",
    "hidratos": "carbs",
    "Por ración": "Per serving",
    "Sin datos de kcal para esta receta.": "No kcal data for this recipe.",
    "Total: una ración de cada plato": "Total: one serving of each dish",
    "Límites de kcal": "kcal limits",
    "Límite por día (kcal)": "Limit per day (kcal)",
    "Tope por plato (kcal)": "Limit per dish (kcal)",
    "Sin límite": "No limit",
    "sin límite": "no limit",
    "Por día: {value}": "Per day: {value}",
    "Por plato: {value}": "Per dish: {value}",
    "Guardar": "Save",
    "El menú cuenta como un día y de cada plato se come una ración. Lo que comas aparte no está "
    "incluido. Déjalo vacío para no poner límite.":
        "The menu counts as one day, with one serving of each dish. Anything else you eat is not "
        "included. Leave it empty for no limit.",
    "No cabe en el límite": "Over the limit",
    "Ninguna combinación de los platos que has pedido cabe en {limit} kcal. Este es el menú con "
    "menos: {total} kcal. Pide menos platos o sube el límite.":
        "No combination of the dishes you asked for fits in {limit} kcal. This is the lowest one: "
        "{total} kcal. Ask for fewer dishes or raise the limit.",
    # Planificar
    "Recetario": "Recipes",
    "Cargando recetas...": "Loading recipes...",
    "Generar menú": "Create menu",
    "Descargando el recetario...": "Downloading recipes...",
    "Reintentar": "Try again",
    "Tu último menú": "Your last menu",
    "{n} plato": "{n} dish",
    "{n} platos": "{n} dishes",
    "Abrir": "Open",
    "Tipo de dieta": "Diet",
    "¿Cuántos platos de cada tipo?": "How many dishes of each kind?",
    "{n} disponibles": "{n} available",
    "Ninguna con este filtro": "None with this filter",
    "Idioma": "Language",
    "Buscar actualizaciones": "Check for updates",
    "Versión {v}": "Version {v}",
    "{n} plato\nseleccionado": "{n} dish\nselected",
    "{n} platos\nseleccionados": "{n} dishes\nselected",
    "Elige al menos un plato.": "Choose at least one dish.",
    # Mi menú
    "Mi menú": "My menu",
    "Platos": "Dishes",
    "Compra": "Shopping",
    "Nuevo menú": "New menu",
    "Todavía no has generado ningún menú.": "You haven't created a menu yet.",
    "«Ver receta» muestra ingredientes y pasos. «Cambiar» elige otro plato de la misma categoría.":
        "“View recipe” shows ingredients and steps. “Swap” picks another dish from the same category.",
    "{n} ingredientes": "{n} ingredients",
    "Cambiar": "Swap",
    "Ver receta": "View recipe",
    "Plato cambiado": "Dish swapped",
    "Sin alternativas": "No alternatives",
    "No hay más recetas de esta categoría con el filtro y los límites actuales.":
        "There are no more recipes in this category with the current filter and limits.",
    "{pending} por comprar · {done} en el carro. Marca lo que ya tengas.":
        "{pending} to buy · {done} in the cart. Tick what you already have.",
    "Desmarcar todo": "Untick all",
    "Ocultar lo comprado": "Hide bought items",
    "Mostrar lo comprado": "Show bought items",
    "Ya lo tienes todo.": "You already have everything.",
    "Origen: {name}": "Source: {name}",
    "Toca la dirección para abrir la página.": "Tap the address to open the page.",
    "No se pudo abrir la página.": "Could not open the page.",
    "Menú {date}": "Menu {date}",
    "Compra {date}": "Shopping {date}",
    "No se pudo compartir": "Couldn't share",
    # Receta
    "Receta": "Recipe",
    "Compartir receta": "Share recipe",
    "Recetario Cocina Rápida": "Cocina Rápida recipes",
    "Sin elaboración registrada.": "No method recorded.",
    # Recetario
    "Buscar receta o ingrediente...": "Search recipe or ingredient...",
    "{n} recetas · filtro: {f}": "{n} recipes · filter: {f}",
    "No hay recetas que coincidan.": "No matching recipes.",
    # Carga de datos
    "Buscando novedades...": "Checking for news...",
    "actualizado": "up to date",
    "sin conexión (copia guardada)": "offline (saved copy)",
    "copia incluida": "built-in copy",
    "{n} recetas · {origin}": "{n} recipes · {origin}",
    "Sin conexión: usando la última copia guardada": "Offline: using the last saved copy",
    "Recetario actualizado: {n} recetas": "Recipes updated: {n} recipes",
    "{n} recetas · sin conexión": "{n} recipes · offline",
    "No se pudo actualizar el recetario": "Couldn't update the recipes",
    "Sin recetas": "No recipes",
    "No se pudieron cargar las recetas.": "Couldn't load the recipes.",
    # Actualización de la app
    "No se pudo comprobar si hay una versión nueva.": "Couldn't check for a new version.",
    "Tienes la última versión ({v}).": "You have the latest version ({v}).",
    "Se descargará la nueva versión{size} y Android te pedirá confirmar la instalación. "
    "Tu menú y tu lista de la compra se conservan.":
        "The new version{size} will be downloaded and Android will ask you to confirm the "
        "installation. Your menu and shopping list are kept.",
    "Nueva versión {v}": "New version {v}",
    "Actualizar": "Update",
    "Más tarde": "Later",
    "Un permiso más": "One more permission",
    "Para instalar la nueva versión, Android necesita que permitas a Cocina Rápida instalar "
    "aplicaciones. Activa «Permitir de esta fuente» y vuelve a la app: la descarga empezará sola.":
        "To install the new version, Android needs you to allow Cocina Rápida to install apps. "
        "Turn on “Allow from this source” and come back to the app: the download will start "
        "by itself.",
    "Abrir ajustes": "Open settings",
    "Descargando... 0 %": "Downloading... 0 %",
    "Descargando... {p} %": "Downloading... {p} %",
    "No se pudo descargar": "Download failed",
    "No se pudo abrir el instalador": "Couldn't open the installer",
    # Acciones
    "Cantidades ajustadas: ": "Amounts adjusted: ",
    "¿Nuevo menú?": "New menu?",
    "Se sustituirá el menú actual y su lista de la compra.":
        "The current menu and its shopping list will be replaced.",
    "Generar": "Create",
}

_TABLES = {"en": EN}


def set_language(code):
    global _current
    _current = code if code in LANGUAGES else DEFAULT


def get_language():
    return _current


def _(text):
    """Traduce un texto de la interfaz al idioma activo."""
    return _TABLES.get(_current, {}).get(text, text)


def device_language():
    """Idioma del móvil/PC: "es" para español (y catalán, euskera, gallego), si no "en"."""
    code = ""
    try:
        from kivy.utils import platform
        if platform == "android":
            from jnius import autoclass
            code = autoclass("java.util.Locale").getDefault().getLanguage()
    except Exception:
        code = ""
    if not code:
        try:
            code = locale.getlocale()[0] or ""
        except Exception:
            code = ""
    code = code.lower()
    if code.startswith(("es", "ca", "eu", "gl", "spanish", "catalan", "basque", "galician")):
        return "es"
    if not code:
        return DEFAULT
    return "en"
