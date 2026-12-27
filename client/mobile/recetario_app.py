"""
Recetario «Cocina Rápida» — app móvil (Kivy / Android).

Pantallas:
  - Planificar: filtro + cuántos platos de cada categoría.
  - Mi menú:    platos elegidos (pestaña Platos) y lista de la compra (pestaña Compra).
  - Receta:     detalle de una receta.
  - Recetario:  buscador de todas las recetas.

Además: actualización de la app desde GitHub Releases (updater.py) e idiomas
(interfaz: i18n.py; recetas: recipe_translation.py).

Nota: en este archivo `_` es la función de traducción; no usarlo como variable
(los lambdas usan `*a`).
"""
import json
import os
import random
import sys
import threading
import time
from datetime import datetime

__version__ = "1.6.0"

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import Screen, ScreenManager, SlideTransition
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget

# Desde el repositorio, los módulos comunes están en ../../shared; en el APK/.exe van junto a este archivo.
_SHARED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared")
if os.path.isdir(_SHARED):
    sys.path.insert(0, os.path.abspath(_SHARED))

import functions  # noqa: E402
import i18n  # noqa: E402
import nutrition  # noqa: E402
import recipe_translation  # noqa: E402
import updater  # noqa: E402
from i18n import _  # noqa: E402
from mobile_ui import (AppBar, AutoLabel, Busy, C, Card, Chip, Dialog, Field,  # noqa: E402
                       LinkLabel, RoundButton, Stepper, TabBar, TickBox, Toast, asset_path, confirm,
                       empty_state, muted_label, recipe_tags, setup_window, share_text,
                       show_info, spacer, tag_row, title_label, user_dir)

LOGO = "icon_main.png"
APK_PREFIX = "recetario-"
FILTER_LABELS = {"Todo": "Todo", "Vegetariano": "Vegetariano", "Gluten Free": "Sin gluten"}


def is_android():
    from kivy.utils import platform
    return platform == "android"


# ===========================================================================
# LÓGICA (sin widgets)
# ===========================================================================
class PlannerLogic:
    """Estado de la app: recetas, selección, menú generado, compra marcada e idioma."""

    def __init__(self, data_dir):
        self.data_dir = data_dir
        self.db_es = {}            # BD original (español, normalizada)
        self.translation = {}      # traducción de las recetas al idioma activo
        self.db = {}               # BD que se muestra (traducida si hace falta)
        self.source = ""
        self.active_filter = "Todo"
        self.limits = dict(nutrition.NO_LIMITS)   # kcal por día y por plato (0 = sin límite)
        self.selection = {}        # {categoría: cantidad}
        self.menu = []             # recetas elegidas (con clave "Tipo")
        self.menu_date = ""
        self.checked = set()       # claves de ingredientes ya comprados
        self.hide_checked = False  # lista de la compra sin lo ya comprado
        self.language = ""         # "" = idioma del móvil
        self.update_checked = ""   # fecha (AAAA-MM-DD) de la última búsqueda de versión nueva
        self.load_state()

    # --- persistencia -----------------------------------------------------
    @property
    def cache_path(self):
        return os.path.join(self.data_dir, "CocinaArguinyano.json")

    def translation_cache(self, lang):
        return os.path.join(self.data_dir, recipe_translation.translation_file(lang))

    @property
    def state_path(self):
        return os.path.join(self.data_dir, "estado.json")

    def load_state(self):
        try:
            with open(self.state_path, "r", encoding="utf-8") as f:
                st = json.load(f)
            self.active_filter = st.get("filter", "Todo")
            self.limits = nutrition.saved_limits(st.get("limits"))
            self.selection = {k: int(v) for k, v in st.get("selection", {}).items()}
            self.menu = st.get("menu", [])
            self.menu_date = st.get("menu_date", "")
            self.checked = functions.migrate_checked(st.get("checked", []), self.menu)
            self.hide_checked = bool(st.get("hide_checked", False))
            self.language = st.get("language", "")
            self.update_checked = st.get("update_checked", "")
        except (OSError, ValueError):
            pass

    def save_state(self):
        try:
            with open(self.state_path, "w", encoding="utf-8") as f:
                json.dump({"filter": self.active_filter, "limits": self.limits,
                           "selection": self.selection,
                           "menu": self.menu, "menu_date": self.menu_date,
                           "checked": sorted(self.checked),
                           "hide_checked": self.hide_checked, "language": self.language,
                           "update_checked": self.update_checked}, f, ensure_ascii=False)
        except OSError as exc:
            print(f"No se pudo guardar el estado: {exc}")

    # --- recetas ----------------------------------------------------------
    def load_recipes(self):
        db, self.source = functions.load_recipes_with_cache(self.cache_path, [functions.LOCAL_DB])
        self.db_es = functions.normalize_db(db)
        functions.fill_nutrition(self.db_es)
        self.load_translation()
        self.apply_language()

    def load_translation(self):
        """Descarga (o lee de la caché) la traducción de las recetas al idioma activo."""
        lang = i18n.get_language()
        self.translation = {}
        if lang == "es":
            return
        name = recipe_translation.translation_file(lang)
        local = os.path.join(os.path.dirname(functions.LOCAL_DB), name)
        try:
            self.translation, _src = functions.load_recipes_with_cache(
                self.translation_cache(lang), [local], repo_path=name)
        except Exception as exc:  # sin traducción: las recetas se ven en español
            print(f"Sin traducción de recetas ({lang}): {exc}")

    def apply_language(self):
        """Recalcula la BD visible y el menú guardado en el idioma activo."""
        self.db = recipe_translation.translate_db(self.db_es, self.translation)
        self.relink_menu()
        self.clamp_selection()

    def relink_menu(self):
        """Sustituye los platos del menú guardado por su versión actual (y traducida)."""
        index = {(cat, r["_id"]): r for cat, recipes in self.db.items() for r in recipes}
        menu = []
        for dish in self.menu:
            key = (dish.get("Tipo", ""), dish.get("_id") or dish.get("nombre", ""))
            current = index.get(key)
            menu.append(dict(current, Tipo=key[0]) if current else dish)
        self.menu = menu

    @property
    def categories(self):
        return list(self.db.keys())

    @property
    def total_recipes(self):
        return sum(len(v) for v in self.db.values())

    def available(self, category):
        return functions.count_available(self.db, category, self.active_filter, self.limits)

    def set_filter(self, value):
        self.active_filter = value
        return self.clamp_selection()

    def set_limits(self, limits):
        self.limits = dict(limits)
        return self.clamp_selection()

    def clamp_selection(self):
        """Ajusta las cantidades a lo disponible con el filtro y los límites. Devuelve lo ajustado."""
        adjusted = []
        for cat in list(self.selection):
            if cat not in self.db:
                del self.selection[cat]
                continue
            maximum = self.available(cat)
            if self.selection[cat] > maximum:
                self.selection[cat] = maximum
                adjusted.append(cat)
            if self.selection[cat] <= 0:
                del self.selection[cat]
        return adjusted

    def set_amount(self, category, qty):
        if qty > 0:
            self.selection[category] = min(qty, self.available(category))
        else:
            self.selection.pop(category, None)

    @property
    def total_selected(self):
        return sum(self.selection.values())

    # --- menú -------------------------------------------------------------
    def generate_menu(self):
        if not self.selection:
            raise ValueError(_("Elige al menos un plato."))
        self.menu = functions.build_menu(self.db, self.selection, self.active_filter, self.limits)
        self.menu_date = datetime.now().strftime("%d/%m/%Y")
        self.uncheck_all()

    def reroll(self, index):
        """Cambia un plato del menú por otro de la misma categoría que no esté ya y quepa en los límites."""
        options = functions.swap_options(self.db, self.menu, index, self.active_filter, self.limits)
        if not options:
            return False
        self.menu[index] = dict(random.choice(options), Tipo=self.menu[index].get("Tipo", ""))
        self.save_state()
        return True

    def shopping_list(self):
        return functions.aggregate_ingredients(self.menu)

    def toggle_checked(self, key, value):
        (self.checked.add if value else self.checked.discard)(key)
        self.save_state()

    def uncheck_all(self):
        self.checked = set()
        self.hide_checked = False
        self.save_state()

    def toggle_hide_checked(self):
        self.hide_checked = not self.hide_checked
        self.save_state()


# ===========================================================================
# PANTALLAS
# ===========================================================================
def scroll_list(padding=None):
    scroll = ScrollView(do_scroll_x=False, bar_width=dp(4), bar_color=C.INK_SOFT)
    box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(10),
                    padding=padding if padding is not None else [dp(16), dp(14), dp(16), dp(24)])
    box.bind(minimum_height=box.setter("height"))
    scroll.add_widget(box)
    return scroll, box


def bottom_bar(*widgets):
    bar = BoxLayout(size_hint_y=None, height=dp(76), padding=[dp(16), dp(12)], spacing=dp(10))
    from kivy.graphics import Color, Rectangle
    with bar.canvas.before:
        Color(*C.SURFACE)
        rect = Rectangle()
        Color(*C.BORDER)
        line = Rectangle()

    def redraw(*a):
        rect.pos, rect.size = bar.pos, bar.size
        line.pos, line.size = (bar.x, bar.top - 1), (bar.width, 1)
    bar.bind(pos=redraw, size=redraw)
    for w in widgets:
        bar.add_widget(w)
    return bar


def plural(n, one, many):
    return (one if n == 1 else many).format(n=n)


def dish_tags(recipe):
    """Etiquetas de una receta en las listas: primero las kcal por ración, si se conocen."""
    kcal = nutrition.kcal(recipe)
    return ([(f"≈ {kcal} kcal", "peach")] if kcal is not None else []) + recipe_tags(recipe)


def auto_card(**kwargs):
    """Tarjeta tan alta como su contenido."""
    card = Card(size_hint_y=None, **kwargs)
    card.bind(minimum_height=card.setter("height"))
    return card


def macro_row(values):
    """kcal y macros en cuatro columnas."""
    row = BoxLayout(size_hint_y=None, height=dp(44))
    for text, label in ((f"≈ {values['kcal']}", _("kcal")),
                        (f"{values['proteinas']} g", _("proteínas")),
                        (f"{values['grasas']} g", _("grasas")),
                        (f"{values['hidratos']} g", _("hidratos"))):
        column = BoxLayout(orientation="vertical", spacing=dp(2))
        column.add_widget(AutoLabel(text=text, bold=True, font_size=sp(17), halign="center", color=C.ACCENT))
        column.add_widget(muted_label(label, size=12, halign="center"))
        row.add_widget(column)
    return row


class LimitsDialog(Dialog):
    """Pide el límite de kcal por día y el tope por plato. on_save({"dia", "plato"})."""

    def __init__(self, limits, on_save):
        self.on_save = on_save
        self.fields = {}
        box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(6))
        box.bind(minimum_height=box.setter("height"))
        for name, label in (("dia", _("Límite por día (kcal)")), ("plato", _("Tope por plato (kcal)"))):
            box.add_widget(AutoLabel(text=label, bold=True))
            field = Field(text=str(limits[name] or ""), hint_text=_("Sin límite"),
                          input_filter="int", input_type="number")
            self.fields[name] = field
            box.add_widget(field)
        self.error = AutoLabel(text="", height=dp(18), color=C.DANGER, font_size=sp(13))
        box.add_widget(self.error)
        super().__init__(_("Límites de kcal"),
                         _("El menú cuenta como un día y de cada plato se come una ración. "
                           "Lo que comas aparte no está incluido. Déjalo vacío para no poner límite."),
                         content=box,
                         buttons=((_("Cancelar"), "ghost", None), (_("Guardar"), "primary", self.save)))

    def _press(self, callback):
        if callback is None or callback():   # con un valor que no vale, sigue abierto
            self.dismiss()

    def save(self):
        try:
            limits = {name: nutrition.parse_limit(field.text, name) for name, field in self.fields.items()}
        except ValueError as exc:
            self.error.text = str(exc)
            return False
        self.on_save(limits)
        return True


class PlannerScreen(Screen):
    def __init__(self, app, **kwargs):
        super().__init__(name="planner", **kwargs)
        self.app = app
        root = BoxLayout(orientation="vertical")

        self.btn_book = RoundButton(text=_("Recetario"), variant="secondary", size_hint_x=None,
                                    width=dp(108), height=dp(40), font_size=sp(14))
        self.btn_book.bind(on_release=lambda *a: app.open_browse())
        self.bar = AppBar("Cocina Rápida", _("Cargando recetas..."), logo=LOGO,
                          actions=[self.btn_book])
        root.add_widget(self.bar)

        scroll, self.body = scroll_list()
        root.add_widget(scroll)

        self.lbl_total = AutoLabel(text="", bold=True, size_hint_x=0.42)
        self.btn_menu = RoundButton(text=_("Generar menú"))
        self.btn_menu.bind(on_release=lambda *a: app.generate_menu())
        root.add_widget(bottom_bar(self.lbl_total, self.btn_menu))
        self.add_widget(root)
        self.steppers = {}
        self.show_loading()

    def show_loading(self):
        self.body.clear_widgets()
        self.body.add_widget(empty_state(_("Descargando el recetario..."), LOGO))
        self.btn_menu.disabled = True

    def show_error(self, message):
        self.body.clear_widgets()
        self.body.add_widget(empty_state(message, LOGO))
        retry = RoundButton(text=_("Reintentar"), variant="ghost")
        retry.bind(on_release=lambda *a: self.app.load_data())
        self.body.add_widget(retry)

    def build(self):
        logic = self.app.logic
        self.body.clear_widgets()
        self.steppers = {}

        # Último menú
        if logic.menu:
            card = Card(size_hint_y=None, height=dp(86), orientation="horizontal",
                        fill=C.PEACH, border=False)
            texts = BoxLayout(orientation="vertical")
            texts.add_widget(title_label(_("Tu último menú"), size=16))
            texts.add_widget(muted_label(
                plural(len(logic.menu), _("{n} plato"), _("{n} platos")) + f" · {logic.menu_date}"))
            card.add_widget(texts)
            btn = RoundButton(text=_("Abrir"), variant="primary", size_hint_x=None, width=dp(92),
                              height=dp(44), pos_hint={"center_y": 0.5})
            btn.bind(on_release=lambda *a: self.app.open_menu())
            card.add_widget(btn)
            self.body.add_widget(card)

        # Filtro
        self.body.add_widget(title_label(_("Tipo de dieta"), size=17))
        chips = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(8))
        for value in functions.FILTERS:
            chip = Chip(text=_(FILTER_LABELS[value]), group="filter",
                        state="down" if value == logic.active_filter else "normal")
            chip.bind(on_release=lambda c, v=value: self.app.change_filter(v))
            chips.add_widget(chip)
        self.body.add_widget(chips)

        # Límites de kcal
        self.body.add_widget(spacer(dp(4)))
        self.body.add_widget(title_label(_("Límites de kcal"), size=17))
        card = Card(orientation="horizontal", size_hint_y=None, height=dp(74), padding=[dp(16), dp(10)])
        texts = BoxLayout(orientation="vertical", spacing=dp(4))
        texts.add_widget(Widget())
        for text, value in ((_("Por día: {value}"), logic.limits["dia"]),
                            (_("Por plato: {value}"), logic.limits["plato"])):
            texts.add_widget(AutoLabel(bold=bool(value), color=C.INK if value else C.INK_SOFT,
                                       text=text.format(value=f"{value} kcal" if value else _("sin límite"))))
        texts.add_widget(Widget())
        card.add_widget(texts)
        btn = RoundButton(text=_("Cambiar"), variant="secondary", size_hint_x=None, width=dp(92),
                          height=dp(42), font_size=sp(14), pos_hint={"center_y": 0.5})
        btn.bind(on_release=lambda *a: LimitsDialog(logic.limits, self.app.change_limits).open())
        card.add_widget(btn)
        self.body.add_widget(card)

        # Categorías
        self.body.add_widget(spacer(dp(4)))
        self.body.add_widget(title_label(_("¿Cuántos platos de cada tipo?"), size=17))
        for cat in logic.categories:
            card = Card(orientation="horizontal", size_hint_y=None, height=dp(74),
                        padding=[dp(16), dp(10)])
            texts = BoxLayout(orientation="vertical", spacing=dp(2))
            texts.add_widget(Widget())
            texts.add_widget(AutoLabel(text=_(cat), bold=True, font_size=sp(16)))
            avail = logic.available(cat)
            texts.add_widget(muted_label(_("{n} disponibles").format(n=avail) if avail
                                         else _("Ninguna con este filtro")))
            texts.add_widget(Widget())
            card.add_widget(texts)
            stepper = Stepper(on_change=lambda v, c=cat: self.app.change_amount(c, v),
                              pos_hint={"center_y": 0.5})
            stepper.maximum = avail
            stepper.value = logic.selection.get(cat, 0)
            self.steppers[cat] = stepper
            card.add_widget(stepper)
            self.body.add_widget(card)

        # Ajustes: idioma y actualizaciones
        self.body.add_widget(spacer(dp(6)))
        self.body.add_widget(title_label(_("Idioma"), size=17))
        langs = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(8))
        for code, label in i18n.LANGUAGES.items():
            chip = Chip(text=label, group="lang",
                        state="down" if code == i18n.get_language() else "normal")
            chip.bind(on_release=lambda c, lc=code: self.app.change_language(lc))
            langs.add_widget(chip)
        self.body.add_widget(langs)
        self.body.add_widget(spacer(dp(4)))
        refresh = RoundButton(text=_("Buscar actualizaciones"), variant="ghost")
        refresh.bind(on_release=lambda *a: self.app.load_data(silent=True, manual=True))
        self.body.add_widget(refresh)
        version = muted_label(_("Versión {v}").format(v=__version__), size=12)
        version.halign = "center"
        self.body.add_widget(version)
        self.update_total()

    def update_total(self):
        total = self.app.logic.total_selected
        self.lbl_total.text = plural(total, _("{n} plato\nseleccionado"), _("{n} platos\nseleccionados"))
        self.btn_menu.disabled = total == 0


def set_children(box, widgets):
    """Deja en la caja esos widgets, en ese orden; si ya están, no la toca."""
    if box.children[::-1] != widgets:
        box.clear_widgets()
        for w in widgets:
            box.add_widget(w)


class ShoppingRow(BoxLayout):
    """Fila de la lista de la compra: casilla, ingrediente y cantidad."""

    def __init__(self, item, on_check, **kwargs):
        super().__init__(size_hint_y=None, height=dp(48), spacing=dp(12), **kwargs)
        self.item_name = item["nombre"]
        self.box = TickBox(pos_hint={"center_y": 0.5})
        self.name_lbl = AutoLabel(text=self.item_name, markup=True, pos_hint={"center_y": 0.5})
        self.qty_lbl = AutoLabel(text=functions.amount_text(item), halign="right", bold=True,
                                 size_hint_x=0.38, color=C.ACCENT, pos_hint={"center_y": 0.5})
        for w in (self.box, self.name_lbl, self.qty_lbl):
            self.add_widget(w)
        self.box.bind(active=lambda b, value: on_check(value))

    def show_checked(self, checked):
        self.box.active = checked
        self.name_lbl.text = f"[s]{self.item_name}[/s]" if checked else self.item_name
        self.name_lbl.color = C.INK_SOFT if checked else C.INK
        self.qty_lbl.color = C.INK_SOFT if checked else C.ACCENT


class MenuScreen(Screen):
    TABS = ["Platos", "Compra"]

    def __init__(self, app, **kwargs):
        super().__init__(name="menu", **kwargs)
        self.app = app
        self.tab = "Platos"
        root = BoxLayout(orientation="vertical")
        self.bar = AppBar(_("Mi menú"), "", on_back=app.go_home)
        root.add_widget(self.bar)
        self.tabs = TabBar(self.TABS, self.select_tab, group="menu_tabs",
                           padding=[dp(16), 0])
        root.add_widget(spacer(dp(12)))
        root.add_widget(self.tabs)
        scroll, self.body = scroll_list()
        self.scroll = scroll
        root.add_widget(scroll)

        self.btn_share = RoundButton(text=_("Compartir"), variant="primary")
        self.btn_share.bind(on_release=lambda *a: self.share())
        self.btn_new = RoundButton(text=_("Nuevo menú"), variant="ghost")
        self.btn_new.bind(on_release=lambda *a: app.go_home())
        root.add_widget(bottom_bar(self.btn_new, self.btn_share))
        self.add_widget(root)

    def on_pre_enter(self, *a):
        self.refresh()

    def select_tab(self, name):
        self.tab = name
        self.tabs.select(name)
        self.refresh()
        self.scroll.scroll_y = 1

    def refresh(self):
        logic = self.app.logic
        self.bar.set_subtitle(plural(len(logic.menu), _("{n} plato"), _("{n} platos"))
                              + f" · {logic.menu_date}")
        self.body.clear_widgets()
        if not logic.menu:
            self.body.add_widget(empty_state(_("Todavía no has generado ningún menú."), LOGO))
            return
        if self.tab == "Platos":
            self._build_dishes()
        else:
            self._build_shopping()

    def _build_dishes(self):
        logic = self.app.logic
        self.body.add_widget(muted_label(_("«Ver receta» muestra ingredientes y pasos. "
                                           "«Cambiar» elige otro plato de la misma categoría.")))
        self._build_total()
        for idx, dish in enumerate(logic.menu):
            card = auto_card(spacing=dp(8))
            card.add_widget(AutoLabel(text=dish["nombre"], bold=True, font_size=sp(17)))
            n_ing = len(dish.get("ingredientes", []))
            card.add_widget(tag_row(dish_tags(dish)
                                    + [(_("{n} ingredientes").format(n=n_ing), "plain")]))
            row = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
            swap = RoundButton(text=_("Cambiar"), variant="ghost", height=dp(40), font_size=sp(14))
            swap.bind(on_release=lambda *a, i=idx: self.reroll(i))
            see = RoundButton(text=_("Ver receta"), variant="secondary", height=dp(40), font_size=sp(14))
            see.bind(on_release=lambda *a, d=dish: self.app.open_recipe(d))
            row.add_widget(swap)
            row.add_widget(see)
            card.add_widget(row)
            self.body.add_widget(card)

    def _build_total(self):
        """Tarjeta con la suma de kcal y macros del menú y cómo queda frente al límite."""
        logic = self.app.logic
        total, missing = nutrition.menu_total(logic.menu)
        if not total:
            return
        card = auto_card(spacing=dp(8))
        card.add_widget(title_label(_("Total: una ración de cada plato"), size=16))
        card.add_widget(macro_row(total))
        limit = nutrition.limit_text(logic.menu, logic.limits)
        if limit:
            over = nutrition.over_limit(logic.menu, logic.limits)
            card.add_widget(AutoLabel(text=limit, bold=True, font_size=sp(14),
                                      color=C.DANGER if over else C.GREEN))
        if missing:
            card.add_widget(muted_label(nutrition.missing_text(missing)))
        card.add_widget(muted_label(_(nutrition.NOTE), size=12))
        self.body.add_widget(card)

    def reroll(self, index):
        if self.app.logic.reroll(index):
            self.refresh()
            Toast.show(_("Plato cambiado"))
        else:
            show_info(_("Sin alternativas"),
                      _("No hay más recetas de esta categoría con el filtro y los límites actuales."))

    def _build_shopping(self):
        """Crea la lista de la compra. Los cambios posteriores los aplica _update_shopping."""
        logic = self.app.logic
        self._shopping_menu = list(logic.menu)
        self._items = {functions.item_key(i): i for i in logic.shopping_list()}
        self._rows = {}  # clave -> ShoppingRow; las filas ocultas se crean al mostrarlas
        self._summary = muted_label("")
        self._btn_hide = RoundButton(variant="secondary", height=dp(42), font_size=sp(14))
        self._btn_hide.bind(on_release=lambda *a: self._toggle_hide())
        self._card = auto_card(spacing=dp(2), padding=[dp(14), dp(8)])
        self._all_done = muted_label(_("Ya lo tienes todo."))
        self._btn_clear = RoundButton(text=_("Desmarcar todo"), variant="flat", height=dp(42))
        self._btn_clear.bind(on_release=lambda *a: self._uncheck_all())
        self._update_shopping()

    def _update_shopping(self):
        """Refleja lo marcado y lo oculto reutilizando las filas.

        Reconstruir la lista en cada marca bloqueaba la app un par de segundos en el móvil.
        """
        logic = self.app.logic
        if self.tab != "Compra":
            return
        if logic.menu != self._shopping_menu:  # el recetario se ha recargado: otra lista
            self.refresh()
            return
        done = {key for key in self._items if key in logic.checked}
        visible = []  # siempre en orden alfabético: lo marcado se tacha sin moverse
        for key, item in self._items.items():
            if logic.hide_checked and key in done:
                continue
            if key not in self._rows:
                self._rows[key] = ShoppingRow(item, lambda v, k=key: self._on_check(k, v))
            self._rows[key].show_checked(key in done)
            visible.append(self._rows[key])
        self._summary.text = _(
            "{pending} por comprar · {done} en el carro. Marca lo que ya tengas.").format(
                pending=len(self._items) - len(done), done=len(done))
        self._btn_hide.text = (_("Mostrar lo comprado") if logic.hide_checked
                               else _("Ocultar lo comprado"))
        set_children(self._card, visible)
        set_children(self.body, [self._summary]
                     + ([self._btn_hide] if done else [])
                     + [self._card if visible else self._all_done]
                     + ([self._btn_clear] if done else []))

    def _on_check(self, key, value):
        logic = self.app.logic
        if value == (key in logic.checked):  # la casilla sólo refleja lo ya guardado
            return
        logic.toggle_checked(key, value)
        if logic.hide_checked:  # deja ver la marca antes de que la fila desaparezca
            Clock.schedule_once(lambda *a: self._update_shopping(), 0.15)
        else:
            self._update_shopping()

    def _uncheck_all(self):
        self.app.logic.uncheck_all()
        self._update_shopping()

    def _toggle_hide(self):
        self.app.logic.toggle_hide_checked()
        self._update_shopping()

    def share(self):
        logic = self.app.logic
        if not logic.menu:
            return
        if self.tab == "Platos":
            text = functions.menu_to_text(logic.menu, _("Menú {date}").format(date=logic.menu_date))
        else:
            text = functions.shopping_to_text(logic.shopping_list(),
                                              _("Compra {date}").format(date=logic.menu_date),
                                              logic.checked)
        try:
            msg = share_text(text, subject=f"Cocina Rápida — {_(self.tab)}")
            if msg:
                Toast.show(msg)
        except Exception as exc:
            show_info(_("No se pudo compartir"), str(exc))


class RecipeScreen(Screen):
    def __init__(self, app, **kwargs):
        super().__init__(name="recipe", **kwargs)
        self.app = app
        self.back_to = "menu"
        root = BoxLayout(orientation="vertical")
        self.bar = AppBar(_("Receta"), "", on_back=lambda: app.go(self.back_to, back=True))
        root.add_widget(self.bar)
        scroll, self.body = scroll_list()
        self.scroll = scroll
        root.add_widget(scroll)
        btn = RoundButton(text=_("Compartir receta"), variant="secondary")
        btn.bind(on_release=lambda *a: self.share())
        root.add_widget(bottom_bar(btn))
        self.add_widget(root)
        self.recipe = None

    def show(self, recipe, back_to):
        self.recipe = recipe
        self.back_to = back_to
        self.bar.set_title(_(recipe["Tipo"]) if recipe.get("Tipo") else _("Receta"))
        self.bar.set_subtitle(_("Recetario Cocina Rápida"))
        b = self.body
        b.clear_widgets()
        b.add_widget(title_label(recipe["nombre"], size=22))
        b.add_widget(tag_row(recipe_tags(recipe, include_category=False)))

        values = nutrition.serving(recipe)
        if values:
            card = auto_card(spacing=dp(8))
            card.add_widget(title_label(_("Por ración"), size=17))
            card.add_widget(macro_row(values))
            if nutrition.servings_text(recipe):
                card.add_widget(muted_label(nutrition.servings_text(recipe)))
            card.add_widget(muted_label(f"{_(nutrition.NOTE)} {_(nutrition.SOURCE)}", size=12))
            b.add_widget(card)
        else:
            b.add_widget(muted_label(_("Sin datos de kcal para esta receta.")))

        ings = auto_card(spacing=dp(6))
        ings.add_widget(title_label(_("Ingredientes"), size=17))
        for ing in recipe.get("ingredientes", []):
            row = BoxLayout(size_hint_y=None, height=dp(30), spacing=dp(8))
            row.add_widget(AutoLabel(text=ing["nombre"]))
            row.add_widget(AutoLabel(text=functions.amount_text(ing), halign="right", bold=True, color=C.ACCENT,
                                     size_hint_x=0.4))
            ings.add_widget(row)
        b.add_widget(ings)

        elab = auto_card(spacing=dp(10))
        elab.add_widget(title_label(_("Elaboración"), size=17))
        text = recipe.get("elaboracion", "").strip() or _("Sin elaboración registrada.")
        for paragraph in (p for p in text.split("\n") if p.strip()):
            elab.add_widget(AutoLabel(text=paragraph.strip(), font_size=sp(15), line_height=1.25))
        b.add_widget(elab)

        url = functions.recipe_origin(recipe)[1]
        origin = auto_card(spacing=dp(2))
        origin.add_widget(AutoLabel(text=_("Origen: {name}").format(name=functions.origin_label(recipe)),
                                    bold=True))
        if url:
            origin.add_widget(LinkLabel(url))
            origin.add_widget(muted_label(_("Toca la dirección para abrir la página.")))
        b.add_widget(origin)
        self.scroll.scroll_y = 1

    def share(self):
        if self.recipe:
            msg = share_text(functions.menu_to_text([self.recipe], self.recipe["nombre"]))
            if msg:
                Toast.show(msg)


class BrowseScreen(Screen):
    ALL = "Todas"

    def __init__(self, app, **kwargs):
        super().__init__(name="browse", **kwargs)
        self.app = app
        self.category = self.ALL
        root = BoxLayout(orientation="vertical")
        self.bar = AppBar(_("Recetario"), "", on_back=app.go_home)
        root.add_widget(self.bar)
        top = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(112),
                        padding=[dp(16), dp(12), dp(16), 0], spacing=dp(10))
        self.search = Field(hint_text=_("Buscar receta o ingrediente..."))
        self.search.bind(text=lambda *a: self._schedule())
        top.add_widget(self.search)
        cat_scroll = ScrollView(do_scroll_y=False, size_hint_y=None, height=dp(40), bar_width=0)
        self.cat_row = BoxLayout(size_hint_x=None, spacing=dp(8))
        self.cat_row.bind(minimum_width=self.cat_row.setter("width"))
        cat_scroll.add_widget(self.cat_row)
        top.add_widget(cat_scroll)
        root.add_widget(top)
        scroll, self.body = scroll_list()
        root.add_widget(scroll)
        self.add_widget(root)
        self._ev = None

    def on_pre_enter(self, *a):
        self.cat_row.clear_widgets()
        for cat in [self.ALL] + self.app.logic.categories:
            chip = Chip(text=_(cat), group="browse_cat", size_hint_x=None,
                        state="down" if cat == self.category else "normal")
            chip.texture_update()
            chip.width = chip.texture_size[0] + dp(28)
            chip.bind(on_release=lambda c, name=cat: self._set_category(name))
            self.cat_row.add_widget(chip)
        self.refresh()

    def _set_category(self, cat):
        self.category = cat
        self.refresh()

    def _schedule(self):
        if self._ev:
            self._ev.cancel()
        self._ev = Clock.schedule_once(lambda *a: self.refresh(), 0.25)

    def refresh(self):
        logic = self.app.logic
        query = self.search.text.strip().lower()
        results = []
        for cat, recipes in logic.db.items():
            if self.category not in (self.ALL, cat):
                continue
            for r in functions.filter_recipes(recipes, logic.active_filter):
                haystack = " ".join([r["nombre"], r.get("_id", "")]
                                    + [i["nombre"] for i in r["ingredientes"]]).lower()
                if query in haystack:
                    results.append(dict(r, Tipo=cat))
        self.bar.set_subtitle(_("{n} recetas · filtro: {f}").format(
            n=len(results), f=_(FILTER_LABELS[logic.active_filter])))
        self.body.clear_widgets()
        if not results:
            self.body.add_widget(empty_state(_("No hay recetas que coincidan."), LOGO))
            return
        for r in results[:150]:
            card = auto_card(spacing=dp(6), padding=[dp(14), dp(12)])
            card.add_widget(AutoLabel(text=r["nombre"], bold=True, font_size=sp(16)))
            card.add_widget(tag_row(dish_tags(r)))
            card.bind(on_touch_up=lambda w, t, rec=r: self._tap(w, t, rec))
            self.body.add_widget(card)

    def _tap(self, widget, touch, recipe):
        if widget.collide_point(*touch.pos) and not touch.is_mouse_scrolling \
                and abs(touch.oy - touch.y) < dp(10):
            self.app.open_recipe(recipe, back_to="browse")


# ===========================================================================
# APP
# ===========================================================================
class CocinaApp(App):
    title = "Cocina Rápida"
    RELOAD_AFTER = 60  # segundos en segundo plano antes de volver a descargar

    def build(self):
        setup_window()
        self.icon = asset_path(LOGO)
        self.logic = PlannerLogic(user_dir())
        i18n.set_language(self.logic.language or i18n.device_language())
        self._loading = False
        self._loaded_at = 0.0
        self._checking_update = False
        self._pending_update = None   # versión esperando a que el usuario permita instalar apps
        try:
            updater.clean_updates()
        except Exception as exc:
            print(f"No se pudo limpiar la carpeta de actualizaciones: {exc}")
        self.sm = ScreenManager(transition=SlideTransition(duration=0.22))
        self.create_screens()
        from kivy.core.window import Window
        Window.bind(on_keyboard=self._on_key)
        self.load_data()
        return self.sm

    def create_screens(self):
        """(Re)crea las pantallas; se usa también al cambiar de idioma."""
        self.sm.clear_widgets()
        self.planner = PlannerScreen(self)
        self.menu_screen = MenuScreen(self)
        self.recipe_screen = RecipeScreen(self)
        self.browse_screen = BrowseScreen(self)
        for s in (self.planner, self.menu_screen, self.recipe_screen, self.browse_screen):
            self.sm.add_widget(s)

    # --- navegación ---------------------------------------------------------
    def go(self, name, back=False):
        self.sm.transition.direction = "right" if back else "left"
        self.sm.current = name

    def go_home(self):
        self.go("planner", back=True)
        self.planner.build()

    def open_menu(self):
        self.go("menu")

    def open_browse(self):
        if self.logic.db:
            self.go("browse")

    def open_recipe(self, recipe, back_to="menu"):
        self.recipe_screen.show(recipe, back_to)
        self.go("recipe")

    def _on_key(self, window, key, *a):
        if key == 27:  # botón «atrás» de Android / Esc
            current = self.sm.current
            if current == "recipe":
                self.go(self.recipe_screen.back_to, back=True)
                return True
            if current in ("menu", "browse"):
                self.go_home()
                return True
        return False

    # --- datos ----------------------------------------------------------------
    def load_data(self, silent=False, manual=False):
        """Descarga el recetario en segundo plano.

        silent: si ya hay recetas, no tapa la pantalla con «Descargando...».
        manual: lo ha pedido el usuario (botón «Buscar actualizaciones»): al terminar
                busca también una versión nueva de la app.
        """
        if self._loading:
            return
        self._loading = True
        silent = silent and bool(self.logic.db)
        if silent:
            self.planner.bar.set_subtitle(_("Buscando novedades..."))
        else:
            self.planner.show_loading()
        before = self.logic.total_recipes
        threading.Thread(target=self._load_worker, args=(silent, manual, before), daemon=True).start()

    def _load_worker(self, silent, manual, before):
        try:
            self.logic.load_recipes()
            Clock.schedule_once(lambda *a: self._loaded(silent, manual, before), 0)
        except Exception as exc:
            msg = str(exc)
            Clock.schedule_once(lambda *a: self._load_failed(msg, silent, manual), 0)

    def _subtitle(self):
        origin = {"online": _("actualizado"), "cache": _("sin conexión (copia guardada)"),
                  "local": _("copia incluida")}.get(self.logic.source, "")
        return _("{n} recetas · {origin}").format(n=self.logic.total_recipes, origin=origin)

    def _loaded(self, silent=False, manual=False, before=0):
        self._loading = False
        self._loaded_at = time.time()
        logic = self.logic
        self.planner.bar.set_subtitle(self._subtitle())
        self.planner.build()
        if self.sm.current == "browse":
            self.browse_screen.on_pre_enter()
        recipes_msg = ""
        if logic.source != "online":
            recipes_msg = _("Sin conexión: usando la última copia guardada")
        elif silent and logic.total_recipes != before:
            recipes_msg = _("Recetario actualizado: {n} recetas").format(n=logic.total_recipes)
        if manual:
            self.check_update(manual=True, recipes_msg=recipes_msg)
        else:
            if recipes_msg:
                Toast.show(recipes_msg)
            if logic.source == "online" and logic.update_checked != datetime.now().strftime("%Y-%m-%d"):
                self.check_update()   # como mucho una vez al día, sin avisar si no hay nada

    def _load_failed(self, msg, silent=False, manual=False):
        self._loading = False
        if silent:  # se mantienen las recetas que ya había
            self.planner.bar.set_subtitle(
                _("{n} recetas · sin conexión").format(n=self.logic.total_recipes))
            Toast.show(_("No se pudo actualizar el recetario"))
            return
        self.planner.bar.set_subtitle(_("Sin recetas"))
        self.planner.show_error(_("No se pudieron cargar las recetas.") + f"\n{msg}")

    def on_resume(self):
        # Android mantiene la app en memoria: al volver a abrirla no pasa por build().
        if self._pending_update and is_android() and updater.can_install():
            info, self._pending_update = self._pending_update, None
            self._download_update(info)
            return
        if time.time() - self._loaded_at > self.RELOAD_AFTER:
            self.load_data(silent=True)

    # --- idioma -----------------------------------------------------------------
    def change_language(self, code):
        if code == i18n.get_language():
            return
        i18n.set_language(code)
        self.logic.language = code
        self.logic.save_state()
        self.create_screens()
        self.sm.current = "planner"
        self.load_data(silent=True)   # descarga la traducción de las recetas

    # --- actualización de la app ---------------------------------------------
    def check_update(self, manual=False, recipes_msg=""):
        if self._checking_update:
            return
        self._checking_update = True

        def worker():
            try:
                info = updater.check_latest(__version__, APK_PREFIX)
                error = ""
            except Exception as exc:
                info, error = None, str(exc)
            Clock.schedule_once(lambda *a: self._update_checked(info, error, manual, recipes_msg), 0)
        threading.Thread(target=worker, daemon=True).start()

    def _update_checked(self, info, error, manual, recipes_msg):
        self._checking_update = False
        if not error:
            self.logic.update_checked = datetime.now().strftime("%Y-%m-%d")
            self.logic.save_state()
        if info:
            self._offer_update(info)
            return
        if not manual:
            return
        if error:
            msg = _("No se pudo comprobar si hay una versión nueva.")
        else:
            msg = _("Tienes la última versión ({v}).").format(v=__version__)
        Toast.show(f"{recipes_msg}\n{msg}" if recipes_msg else msg, duration=3)

    def _offer_update(self, info):
        notes = info["notes"]
        if len(notes) > 500:
            notes = notes[:500].rsplit("\n", 1)[0] + "\n..."
        size = f" (~{info['size'] / 1e6:.0f} MB)" if info.get("size") else ""
        message = (notes + "\n\n" if notes else "") + _(
            "Se descargará la nueva versión{size} y Android te pedirá confirmar la instalación. "
            "Tu menú y tu lista de la compra se conservan.").format(size=size)
        confirm(_("Nueva versión {v}").format(v=info["version"]), message,
                lambda: self.start_update(info), yes_text=_("Actualizar"),
                variant="primary", no_text=_("Más tarde"))

    def start_update(self, info):
        if not is_android() or not info.get("url"):
            import webbrowser
            webbrowser.open(info["page"])
            return
        if not updater.can_install():
            self._pending_update = info
            Dialog(_("Un permiso más"),
                   _("Para instalar la nueva versión, Android necesita que permitas a "
                     "Cocina Rápida instalar aplicaciones. Activa «Permitir de esta fuente» "
                     "y vuelve a la app: la descarga empezará sola."),
                   buttons=((_("Cancelar"), "ghost", self._cancel_pending),
                            (_("Abrir ajustes"), "primary", updater.open_install_permission))).open()
            return
        self._download_update(info)

    def _cancel_pending(self):
        self._pending_update = None

    def _download_update(self, info):
        busy = Busy(_("Descargando... 0 %"))
        busy.open()
        dest = os.path.join(updater.updates_dir(), info["name"])

        def progress(done, total):
            if total:
                pct = int(done * 100 / total)
                Clock.schedule_once(lambda *a: busy.set_text(_("Descargando... {p} %").format(p=pct)), 0)

        def worker():
            try:
                updater.download(info["url"], dest, info.get("sha256", ""), progress)
                error = ""
            except Exception as exc:
                error = str(exc)
            Clock.schedule_once(lambda *a: self._downloaded(busy, dest, error), 0)
        threading.Thread(target=worker, daemon=True).start()

    def _downloaded(self, busy, path, error):
        busy.dismiss()
        if error:
            show_info(_("No se pudo descargar"), error)
            return
        try:
            updater.install_apk(path)
        except Exception as exc:
            show_info(_("No se pudo abrir el instalador"), str(exc))

    # --- acciones ---------------------------------------------------------------
    def change_filter(self, value):
        self._planner_changed(self.logic.set_filter(value))

    def change_limits(self, limits):
        self._planner_changed(self.logic.set_limits(limits))

    def _planner_changed(self, adjusted):
        self.logic.save_state()
        self.planner.build()
        if adjusted:
            Toast.show(_("Cantidades ajustadas: ") + ", ".join(_(c) for c in adjusted))

    def change_amount(self, category, value):
        self.logic.set_amount(category, value)
        self.logic.save_state()
        self.planner.update_total()

    def generate_menu(self):
        def do():
            self.logic.generate_menu()
            self.menu_screen.tab = "Platos"
            self.menu_screen.tabs.select("Platos")
            self.open_menu()
            total, _missing = nutrition.menu_total(self.logic.menu)
            if nutrition.over_limit(self.logic.menu, self.logic.limits):
                show_info(_("No cabe en el límite"),
                          _("Ninguna combinación de los platos que has pedido cabe en {limit} kcal. "
                            "Este es el menú con menos: {total} kcal. Pide menos platos o sube el límite.").format(
                              limit=self.logic.limits["dia"], total=total["kcal"]))
        if self.logic.menu and self.logic.checked:
            confirm(_("¿Nuevo menú?"), _("Se sustituirá el menú actual y su lista de la compra."),
                    do, yes_text=_("Generar"), variant="primary")
        else:
            do()

    def on_pause(self):
        self.logic.save_state()
        return True


if __name__ == "__main__":
    CocinaApp().run()
