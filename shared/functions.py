"""
Lógica común (sin dependencias de interfaz) para todas las apps de Cocina Rápida.

Se usa tanto en escritorio (PyInterface / RecipeManager) como en Android
(MvInterface / MvRecipeManager), por lo que sólo depende de la librería
estándar (+ certifi opcional para HTTPS en Android).
"""
import base64
import json
import os
import random
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request

import ingredients
import nutrition
from i18n import _

# ---------------------------------------------------------------------------
# Constantes del proyecto
# ---------------------------------------------------------------------------
DB_REPO = "alherca25/BaseDatosRecetas"
DB_PATH = "CocinaArguinyano.json"
DB_BRANCH = "main"
DB_RAW_URL = f"https://raw.githubusercontent.com/{DB_REPO}/{DB_BRANCH}/{DB_PATH}"

FILTERS = ["Todo", "Vegetariano", "Gluten Free"]
UNITS = ["uds", "g", "mL", "cuch"]
DEFAULT_CATEGORIES = ["Sopas", "Cremas", "Verduras", "Legumbres", "Huevos", "Arroces",
                      "Pastas", "Carnes", "Pescados", "Postres", "Panes"]

# Origen de las recetas (ver recipe_origin).
BOOK_ORIGIN = "Recetas Arguiñano"
PERSONAL_ORIGIN = "Personales"
BAD_URL = "La URL debe ser una dirección completa (https://...)."
SITE_NAMES = {"bonviveur.com": "Bon Viveur"}   # webs con nombre propio; de las demás se muestra el dominio

HTTP_TIMEOUT = 20

# Copia de la BD incluida con las apps (primer arranque sin conexión).
LOCAL_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "CocinaArguinyano.json")


# ---------------------------------------------------------------------------
# Red
# ---------------------------------------------------------------------------
def _ssl_context():
    """Contexto SSL con los certificados de certifi si está disponible.

    En Android, Python no encuentra los certificados del sistema, así que sin
    certifi las peticiones HTTPS fallan con CERTIFICATE_VERIFY_FAILED.
    """
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def http_request(url, headers=None, data=None, method=None, timeout=HTTP_TIMEOUT):
    """Petición HTTP(S). Devuelve (status, bytes). Lanza urllib.error.* si falla."""
    req = urllib.request.Request(url, headers=headers or {}, data=data, method=method)
    with urllib.request.urlopen(req, timeout=timeout, context=_ssl_context()) as resp:
        return resp.status, resp.read()


def load_recipes(source_path, is_local=False):
    """Carga el recetario JSON desde un archivo local o una URL."""
    if is_local:
        if not os.path.exists(source_path):
            raise FileNotFoundError(f"No se encontró el archivo {source_path}")
        with open(source_path, "r", encoding="utf-8") as f:
            return json.load(f)
    _, body = http_request(source_path)
    return json.loads(body.decode("utf-8"))


def _api_url(path):
    return f"https://api.github.com/repos/{DB_REPO}/contents/{path}?ref={DB_BRANCH}"


def _raw_url(path):
    return f"https://raw.githubusercontent.com/{DB_REPO}/{DB_BRANCH}/{path}"


DB_API_URL = _api_url(DB_PATH)


def download_json(path=DB_PATH):
    """Descarga la versión más reciente de un JSON de BaseDatosRecetas.

    raw.githubusercontent.com guarda el archivo en caché 5 minutos, así que primero
    se usa la API de GitHub (siempre al día). Si la API falla (p. ej. límite de 60
    peticiones/hora por IP sin token), se usa la URL raw con un parámetro que evita
    la caché.
    """
    try:
        _, body = http_request(_api_url(path), headers={
            "Accept": "application/vnd.github.raw+json", "User-Agent": "CocinaRapida"})
        return json.loads(body.decode("utf-8"))
    except Exception as exc:
        print(f"API de GitHub no disponible ({exc}); se usa la URL raw")
    _, body = http_request(f"{_raw_url(path)}?t={int(time.time())}",
                           headers={"Cache-Control": "no-cache"})
    return json.loads(body.decode("utf-8"))


def download_recipes():
    return download_json(DB_PATH)


def load_recipes_with_cache(cache_path=None, fallback_paths=(), repo_path=DB_PATH):
    """Descarga un JSON de GitHub; si falla usa la caché y después copias locales.

    Devuelve (datos, origen) donde origen es "online", "cache" o "local".
    Lanza RuntimeError si no hay ninguna fuente disponible.
    """
    try:
        db = download_recipes() if repo_path == DB_PATH else download_json(repo_path)
        if cache_path:
            try:
                os.makedirs(os.path.dirname(cache_path), exist_ok=True)
                with open(cache_path, "w", encoding="utf-8") as f:
                    json.dump(db, f, ensure_ascii=False)
            except OSError as exc:
                print(f"No se pudo escribir la caché: {exc}")
        return db, "online"
    except Exception as exc:
        print(f"Descarga fallida: {exc}")

    for path, origin in [(cache_path, "cache")] + [(p, "local") for p in fallback_paths]:
        if path and os.path.exists(path):
            try:
                return load_recipes(path, is_local=True), origin
            except Exception as exc:
                print(f"No se pudo leer {path}: {exc}")
    raise RuntimeError("Sin conexión y sin copia local de las recetas.")


# ---------------------------------------------------------------------------
# GitHub API (para el gestor de recetas)
# ---------------------------------------------------------------------------
class GitHubError(Exception):
    pass


class GitHubConflict(GitHubError):
    """El archivo cambió en GitHub desde que se cargó."""


def _gh_headers(token):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "CocinaRapida"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _gh_error_message(exc):
    try:
        return json.loads(exc.read().decode("utf-8")).get("message", str(exc))
    except Exception:
        return str(exc)


def github_check_access(token, repo=DB_REPO):
    """Comprueba que el token es válido y que su usuario puede escribir en el repositorio.

    Devuelve el login del usuario. Lanza GitHubError con un mensaje claro si no hay acceso.
    (Con tokens «fine-grained», que el token tenga permiso Contents: write se comprueba al guardar.)
    """
    if not token:
        raise GitHubError("Introduce un token.")
    try:
        _, body = http_request(f"https://api.github.com/repos/{repo}", headers=_gh_headers(token))
    except urllib.error.HTTPError as exc:
        if exc.code == 401:
            raise GitHubError("Token inválido o caducado.") from exc
        if exc.code in (403, 404):
            raise GitHubError("Este token no tiene acceso a la base de datos de recetas.") from exc
        raise GitHubError(f"GitHub {exc.code}: {_gh_error_message(exc)}") from exc
    perms = json.loads(body.decode("utf-8")).get("permissions") or {}
    if not (perms.get("push") or perms.get("admin") or perms.get("maintain")):
        raise GitHubError("Tu usuario no tiene permiso de escritura en la base de datos de recetas.")
    try:
        _, user = http_request("https://api.github.com/user", headers=_gh_headers(token))
        return json.loads(user.decode("utf-8")).get("login", "")
    except Exception:
        return ""


def github_get_json(token=None, repo=DB_REPO, path=DB_PATH, branch=DB_BRANCH):
    """Lee el JSON y su sha mediante la API de GitHub. Devuelve (datos, sha)."""
    url = f"https://api.github.com/repos/{repo}/contents/{path}?ref={branch}"
    try:
        _, body = http_request(url, headers=_gh_headers(token))
    except urllib.error.HTTPError as exc:
        raise GitHubError(f"GitHub {exc.code}: {_gh_error_message(exc)}") from exc
    meta = json.loads(body.decode("utf-8"))
    if meta.get("content"):
        raw = base64.b64decode(meta["content"])
    else:  # archivos > 1 MB: la API no incluye el contenido
        _, raw = http_request(meta["download_url"], headers=_gh_headers(token))
    return json.loads(raw.decode("utf-8")), meta["sha"]


def github_put_json(token, data, sha, message, repo=DB_REPO, path=DB_PATH, branch=DB_BRANCH):
    """Sube el JSON. Usa `sha` para no pisar cambios ajenos. Devuelve el nuevo sha."""
    if not token:
        raise GitHubError("Falta el token de GitHub.")
    content = json.dumps(data, indent=4, ensure_ascii=False).encode("utf-8")
    payload = {"message": message, "content": base64.b64encode(content).decode("ascii"),
               "branch": branch, "sha": sha}
    url = f"https://api.github.com/repos/{repo}/contents/{path}"
    headers = dict(_gh_headers(token), **{"Content-Type": "application/json"})
    try:
        _, body = http_request(url, headers=headers, method="PUT",
                               data=json.dumps(payload).encode("utf-8"))
    except urllib.error.HTTPError as exc:
        msg = _gh_error_message(exc)
        if exc.code == 409 or (exc.code == 422 and "sha" in msg.lower()):
            raise GitHubConflict("La base de datos ha cambiado en GitHub. Recarga y vuelve a intentarlo.") from exc
        if exc.code in (401, 403):
            raise GitHubError(f"Token sin permisos o inválido ({exc.code}): {msg}") from exc
        raise GitHubError(f"GitHub {exc.code}: {msg}") from exc
    return json.loads(body.decode("utf-8"))["content"]["sha"]


# ---------------------------------------------------------------------------
# Recetas
# ---------------------------------------------------------------------------
def normalize_recipe(recipe):
    """Devuelve una copia con el formato canónico (filtros anidados, strings, ingredientes
    con nombre y unidad unificados).

    Campos que sólo aparecen si tienen valor: "fuente" (URL de origen), "origen" (nombre del
    origen, si no es el que se deduce: ver recipe_origin), "raciones" y "nutricion" (por ración;
    los calcula tools/nutricion.py)."""
    filtros = dict(recipe.get("filtros") or {})
    for key in ("vegetariano", "gluten_free"):  # formato antiguo del gestor móvil
        if key in recipe and key not in filtros:
            filtros[key] = bool(recipe[key])
    out = {
        "nombre": str(recipe.get("nombre", "")).strip(),
        "pagina": format_page(recipe.get("pagina", "")),
        "elaboracion": str(recipe.get("elaboracion", "")).strip(),
        "filtros": {"vegetariano": bool(filtros.get("vegetariano", False)),
                    "gluten_free": bool(filtros.get("gluten_free", False))},
        "ingredientes": [
            ingredients.normalize_ingredient(i)
            for i in recipe.get("ingredientes", []) if str(i.get("nombre", "")).strip()
        ],
    }
    source = str(recipe.get("fuente") or "").strip()
    if source:
        out["fuente"] = source
    origin = str(recipe.get("origen") or "").strip()
    if origin:
        out["origen"] = origin
    servings = parse_quantity(recipe.get("raciones"))
    if servings and servings >= 1:
        out["raciones"] = int(servings)
    if isinstance(recipe.get("nutricion"), dict) and recipe["nutricion"]:
        out["nutricion"] = dict(recipe["nutricion"])
    return out


def normalize_db(db):
    return {category: [normalize_recipe(r) for r in recipes] for category, recipes in db.items()}


def fill_nutrition(db):
    """Completa los datos nutricionales que falten en `db` (normalizada) con la copia incluida."""
    try:
        nutrition.fill_missing(db, normalize_db(load_recipes(LOCAL_DB, is_local=True)))
    except (OSError, ValueError) as exc:
        print(f"Sin datos nutricionales incluidos: {exc}")


def is_web_url(url):
    """True si es una dirección http(s) completa, la única que se abre en el navegador."""
    try:
        parts = urllib.parse.urlsplit(str(url or "").strip())
    except ValueError:
        return False
    return (parts.scheme.lower() in ("http", "https") and "." in (parts.hostname or "")
            and not any(c.isspace() for c in str(url).strip()))


def recipe_origin(recipe):
    """Origen de una receta: (nombre, url). La url es "" si no hay página que abrir.

    El nombre sale del campo "origen" si lo tiene; ahí irá más adelante el de la persona que
    pidió la receta. Si no, se deduce, y así las recetas antiguas no necesitan cambios: la web
    de "fuente", el libro si tiene "pagina", o «Personales».
    """
    source = str(recipe.get("fuente") or "").strip()
    url = source if is_web_url(source) else ""
    name = str(recipe.get("origen") or "").strip()
    if not name and url:
        host = urllib.parse.urlsplit(url).hostname.lower().removeprefix("www.")
        name = SITE_NAMES.get(host, host)
    if not name:
        name = source or (BOOK_ORIGIN if format_page(recipe.get("pagina", "")) else PERSONAL_ORIGIN)
    return name, url


def origin_label(recipe):
    """Nombre del origen tal como se muestra (sólo «Personales» se traduce)."""
    name = recipe_origin(recipe)[0]
    return _("Personales") if name == PERSONAL_ORIGIN else name


def edited_recipe(old, form, origin, url):
    """Receta que guarda el Gestor: lo escrito en el formulario más lo que no se ve en él.

    `old` es la receta antes de editarla ({} si es nueva). "origen" sólo se guarda si no es el
    que se deduce de la receta. Si cambian los ingredientes, los datos nutricionales dejan de
    valer y se quitan hasta volver a calcularlos.
    """
    old, origin, url = old or {}, origin.strip(), url.strip()
    recipe = dict(old, **form)
    recipe["fuente"] = url
    automatic = {recipe_origin(dict(recipe, origen=""))[0]}
    if url != str(old.get("fuente") or "").strip():
        # Ha cambiado la web: el nombre de la anterior, si no se ha tocado, tampoco vale.
        automatic.add(recipe_origin({"fuente": old.get("fuente", "")})[0])
    recipe["origen"] = "" if origin in automatic else origin
    recipe = normalize_recipe(recipe)
    if recipe["ingredientes"] != normalize_recipe(old)["ingredientes"]:
        recipe.pop("nutricion", None)
    return recipe


def filter_recipes(recipes_list, active_filter):
    """Filtra recetas: active_filter es "Todo", "Vegetariano" o "Gluten Free"."""
    if active_filter in (None, "", "Todo"):
        return list(recipes_list)
    key = {"Vegetariano": "vegetariano", "Gluten Free": "gluten_free"}.get(active_filter)
    if key is None:
        return list(recipes_list)
    return [r for r in recipes_list if (r.get("filtros") or {}).get(key, r.get(key, False))]


def menu_options(recipes_db, category, active_filter, limits=nutrition.NO_LIMITS):
    """Recetas de la categoría que pueden entrar en el menú, por filtro y por kcal."""
    return nutrition.within_limits(filter_recipes(recipes_db.get(category, []), active_filter), limits)


def count_available(recipes_db, category, active_filter, limits=nutrition.NO_LIMITS):
    return len(menu_options(recipes_db, category, active_filter, limits))


def build_menu(recipes_db, selection, active_filter, limits=nutrition.NO_LIMITS):
    """Menú al azar, sin repetir: lista de recetas con clave "Tipo". selection = {categoría: cantidad}.

    Si hay menos recetas de las pedidas, pone las que haya. Si no hay forma de cumplir el límite
    del día, devuelve el menú de menos kcal: se comprueba con nutrition.over_limit().
    """
    options = {c: menu_options(recipes_db, c, active_filter, limits) for c in selection}
    amounts = {c: int(qty) for c, qty in selection.items()}
    if limits["dia"]:
        chosen = nutrition.pick_dishes(options, amounts, limits["dia"])
    else:
        chosen = {c: random.sample(o, min(amounts[c], len(o))) for c, o in options.items()}
    return [dict(d, Tipo=c) for c, dishes in chosen.items() for d in dishes]


def swap_options(recipes_db, menu, index, active_filter, limits=nutrition.NO_LIMITS):
    """Recetas por las que se puede cambiar menu[index]: misma categoría, que no estén ya en el
    menú y que no hagan pasar del límite del día."""
    category = menu[index].get("Tipo", "")
    used = {d.get("_id") or d["nombre"] for d in menu if d.get("Tipo") == category}
    options = [r for r in menu_options(recipes_db, category, active_filter, limits)
               if (r.get("_id") or r["nombre"]) not in used]
    if limits["dia"]:
        others = sum(nutrition.kcal(d) or 0 for i, d in enumerate(menu) if i != index)
        options = [r for r in options if others + nutrition.kcal(r) <= limits["dia"]]
    return options


# ---------------------------------------------------------------------------
# Formato
# ---------------------------------------------------------------------------
def parse_quantity(value):
    """Convierte "1", "0.5", "1,5" en float. Devuelve None si no es numérico."""
    text = str(value if value is not None else "").strip().replace(",", ".")
    if not text or text.lower() == "nan":
        return None
    try:
        return float(text)
    except ValueError:
        return None


def format_quantity(value):
    """1.0 -> "1", 0.5 -> "0.5", texto -> texto."""
    num = parse_quantity(value) if not isinstance(value, (int, float)) else float(value)
    if num is None:
        text = str(value if value is not None else "").strip()
        return "" if text.lower() == "nan" else text
    if num.is_integer():
        return str(int(num))
    return f"{num:.2f}".rstrip("0").rstrip(".")


def format_page(value):
    """Las páginas migradas desde Excel vienen como "185.0": se muestran como "185"."""
    text = str(value if value is not None else "").strip()
    if not text or text.lower() == "nan":
        return ""
    num = parse_quantity(text)
    return format_quantity(num) if num is not None else text


def _original_name(ing):
    """Nombre en español del ingrediente, aunque la receta esté traducida."""
    return str(ing.get("_id") or ing.get("nombre", "")).strip()


def _join_amount(qty, unit):
    return " ".join(p for p in (qty, _(unit) if unit else "") if p)


def amount_text(ing):
    """Cantidad de un ingrediente tal como se muestra: "2 uds", "Al gusto" o ""."""
    qty = format_quantity(ing.get("cantidad", ""))
    if not qty and ingredients.is_to_taste(_original_name(ing)):
        return _("Al gusto")
    return _join_amount(qty, str(ing.get("unidad", "")).strip())


def format_ingredient(ing):
    """{"nombre": "Tomate", "cantidad": "2", "unidad": "uds"} -> "2 uds Tomate"."""
    nombre = str(ing.get("nombre", "")).strip()
    amount = amount_text(ing)
    if amount == _("Al gusto"):
        return f"{nombre} ({amount.lower()})"
    return f"{amount} {nombre}".strip()


def aggregate_ingredients(dishes):
    """Lista de la compra: una sola línea por ingrediente, en orden alfabético.

    Devuelve dicts {"nombre", "cantidad", "unidad"} (strings):
      - Las cantidades de la misma unidad se suman, y las convertibles (cucharadas de
        harina a gramos) también. Si quedan unidades que no se pueden convertir con
        seguridad, van juntas: cantidad "3 uds + 800 g" y unidad "".
      - Las especias y básicos de despensa no llevan cantidad (ver amount_text).
    """
    grouped = {}
    for recipe in dishes:
        for raw in recipe.get("ingredientes", []):
            original = _original_name(raw)
            if not original:
                continue
            ing = ingredients.normalize_ingredient(dict(raw, nombre=original))
            name = ing["nombre"]
            shown = str(raw.get("nombre", "")).strip()
            entry = grouped.setdefault(item_key({"nombre": name}), {
                "nombre": name if shown == original else shown, "totals": {}, "texts": [],
                "_id": name if raw.get("_id") else ""})
            if ingredients.is_pantry(name):
                continue
            qty = parse_quantity(ing["cantidad"])
            if qty is not None:
                qty, unit = ingredients.shopping_amount(name, qty, ing["unidad"])
                entry["totals"][unit] = entry["totals"].get(unit, 0.0) + qty
            elif ing["cantidad"] and ing["cantidad"] not in entry["texts"]:
                entry["texts"].append(ing["cantidad"])

    result = []
    for e in grouped.values():
        amounts = [(format_quantity(q), u) for u, q in sorted(
            e["totals"].items(), key=lambda kv: ingredients.unit_rank(kv[0]))]
        amounts += [(text, "") for text in e["texts"]]
        if len(amounts) == 1:
            qty, unit = amounts[0]
        else:
            qty, unit = " + ".join(_join_amount(q, u) for q, u in amounts), ""
        item = {"nombre": e["nombre"], "cantidad": qty, "unidad": unit}
        if e["_id"]:  # nombre original (español) si la receta estaba traducida
            item["_id"] = e["_id"]
        result.append(item)
    result.sort(key=lambda x: ingredients.sort_key(x["nombre"]))
    return result


def menu_to_text(dishes, title="Menú"):
    """Texto plano de las recetas, apto para compartir."""
    lines = [title.upper(), ""]
    for d in dishes:
        lines.append(f"* {d.get('nombre', '')}")
        meta = _(d.get("Tipo", "")) if d.get("Tipo") else ""
        lines.append("  " + " · ".join(p for p in (meta, origin_label(d)) if p))
        url = recipe_origin(d)[1]
        if url:
            lines.append(f"  {url}")
        values = nutrition.serving(d)
        if values:
            lines.append("  " + _("Por ración: {values}").format(values=nutrition.values_text(values)))
            lines += ["  " + text for text in [nutrition.servings_text(d)] if text]
        lines.append("  " + _("Ingredientes") + ":")
        lines += [f"   - {format_ingredient(i)}" for i in d.get("ingredientes", [])]
        elab = str(d.get("elaboracion", "")).strip()
        if elab:
            lines += ["  " + _("Elaboración") + ":", "  " + elab.replace("\n", "\n  ")]
        lines.append("")
    total, missing = nutrition.menu_total(dishes)
    if total:
        if len(dishes) > 1:
            lines.append(_("Total del menú, una ración de cada plato: {values}").format(
                values=nutrition.values_text(total)))
            lines += [nutrition.missing_text(missing)] if missing else []
        lines += [_(nutrition.NOTE), _(nutrition.SOURCE)]
    return "\n".join(lines).strip() + "\n"


def item_key(item):
    """Clave estable de un ingrediente de la lista de la compra.

    Usa el nombre original en español ("_id") si existe, para que lo marcado no se
    pierda al cambiar de idioma.
    """
    return ingredients.canonical_name(_original_name(item)).lower()


def migrate_checked(checked, dishes):
    """Convierte las marcas antiguas ("sal|uds", "sal|g"...) en las actuales ("sal").

    Un ingrediente que antes ocupaba varias líneas sólo queda marcado si lo estaban todas,
    para no dar por comprado algo que falta.
    """
    if not any("|" in key for key in checked):
        return set(checked)
    old_keys = {}
    for dish in dishes:
        for ing in dish.get("ingredientes", []):
            name = _original_name(ing)
            if name:
                old = f"{name.lower()}|{str(ing.get('unidad', '')).strip()}"
                old_keys.setdefault(item_key(ing), set()).add(old)
    return {key for key, olds in old_keys.items() if key in checked or olds <= set(checked)}


def shopping_to_text(items, title="Lista de la compra", checked=()):
    """Texto plano de la lista de la compra; los ya marcados se omiten."""
    lines = [title.upper(), ""]
    for it in items:
        if item_key(it) in checked:
            continue
        qty = amount_text(it)
        lines.append(f"[ ] {it['nombre']}" + (f" — {qty}" if qty else ""))
    return "\n".join(lines).strip() + "\n"
