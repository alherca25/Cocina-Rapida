"""Origen de las recetas: de dónde sale, cómo se muestra y cómo lo guarda el Gestor."""
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for sub in ("shared", os.path.join("client", "mobile"), os.path.join("manager", "mobile")):
    sys.path.insert(0, os.path.join(ROOT, sub))
os.environ.setdefault("KIVY_NO_ARGS", "1")
os.environ.setdefault("KIVY_NO_CONSOLELOG", "1")

import functions  # noqa: E402
import i18n  # noqa: E402

WEB = "https://bonviveur.com/es/recetas/hummus"


def recipe(**extra):
    return dict({"nombre": "Plato", "elaboracion": "x", "filtros": {},
                 "ingredientes": [{"nombre": "Ajo", "cantidad": "1", "unidad": "uds"}]}, **extra)


class OriginTests(unittest.TestCase):
    def setUp(self):
        i18n.set_language("es")
        self.addCleanup(i18n.set_language, "es")

    def test_deduced_origin(self):
        cases = [
            ({"pagina": "185.0"}, ("Recetas Arguiñano", "")),
            ({"fuente": WEB}, ("Bon Viveur", WEB)),
            ({"fuente": "https://www.bonviveur.com/x"}, ("Bon Viveur", "https://www.bonviveur.com/x")),
            ({"fuente": "https://www.otra.es/r"}, ("otra.es", "https://www.otra.es/r")),
            ({"fuente": WEB, "pagina": "3"}, ("Bon Viveur", WEB)),
            ({}, ("Personales", "")),
            ({"origen": "Ana", "pagina": "3"}, ("Ana", "")),
            ({"origen": "Ana", "fuente": WEB}, ("Ana", WEB)),
            ({"fuente": "Libro de la abuela"}, ("Libro de la abuela", "")),
        ]
        for data, expected in cases:
            self.assertEqual(functions.recipe_origin(data), expected, data)

    def test_only_web_addresses_open(self):
        for bad in ("", None, "bonviveur.com", "javascript:alert(1)", "file:///c:/x.y", "https://",
                    "https://a b.com", "intent://x.y", "https://[mal"):
            self.assertFalse(functions.is_web_url(bad), bad)
        self.assertTrue(functions.is_web_url(WEB))

    def test_only_personal_is_translated(self):
        i18n.set_language("en")
        self.assertEqual(functions.origin_label({}), "Personal")
        self.assertEqual(functions.origin_label({"pagina": "3"}), "Recetas Arguiñano")

    def test_shared_text(self):
        text = functions.menu_to_text([recipe(Tipo="Sopas", pagina="12"), recipe(fuente=WEB)])
        self.assertIn("Sopas · Recetas Arguiñano", text)
        self.assertIn(f"  Bon Viveur\n  {WEB}", text)
        self.assertNotIn("pág", text)

    def test_normalize_keeps_new_fields(self):
        nutrition = {"kcal": 300}
        r = functions.normalize_recipe(recipe(origen=" Ana ", raciones="4", nutricion=nutrition))
        self.assertEqual((r["origen"], r["raciones"], r["nutricion"]), ("Ana", 4, nutrition))
        for key in ("origen", "raciones", "nutricion"):
            self.assertNotIn(key, functions.normalize_recipe(recipe(origen="", raciones="", nutricion={})))


class EditedRecipeTests(unittest.TestCase):
    def edit(self, old, origin, url, **form):
        return functions.edited_recipe(old, recipe(**form), origin, url)

    def test_untouched_origin_is_not_stored(self):
        for old in (recipe(pagina="12"), recipe(fuente=WEB), recipe()):
            name = functions.recipe_origin(old)[0]
            self.assertEqual(self.edit(old, name, old.get("fuente", "")), functions.normalize_recipe(old))

    def test_written_origin_is_stored(self):
        r = self.edit(recipe(pagina="12"), "Ana", "")
        self.assertEqual((r["origen"], r["pagina"]), ("Ana", "12"))

    def test_changing_the_web_renames_the_origin(self):
        r = self.edit(recipe(fuente=WEB), "Bon Viveur", "https://otra.es/r")
        self.assertEqual(functions.recipe_origin(r)[0], "otra.es")
        r = self.edit(recipe(), "Personales", WEB)
        self.assertEqual(functions.recipe_origin(r)[0], "Bon Viveur")

    def test_book_recipe_with_web_is_still_from_the_book(self):
        r = self.edit(recipe(pagina="12"), "Recetas Arguiñano", WEB)
        self.assertEqual(functions.recipe_origin(r), ("Recetas Arguiñano", WEB))

    def test_nutrition_is_dropped_only_if_ingredients_change(self):
        old = recipe(raciones=4, nutricion={"kcal": 300})
        self.assertEqual(self.edit(old, "", "", nombre="Otro")["nutricion"], {"kcal": 300})
        r = self.edit(old, "", "", ingredientes=[{"nombre": "Ajo", "cantidad": "2", "unidad": "uds"}])
        self.assertNotIn("nutricion", r)
        self.assertEqual(r["raciones"], 4)


try:
    from kivy.core.window import Window
    HAS_WINDOW = Window is not None
except ImportError:
    HAS_WINDOW = False


@unittest.skipUnless(HAS_WINDOW, "kivy no instalado o sin pantalla")
class OriginScreenTests(unittest.TestCase):
    def test_recipe_screen_link(self):
        import recetario_app
        from mobile_ui import LinkLabel
        screen = recetario_app.RecipeScreen(mock.Mock())
        screen.show(functions.normalize_recipe(recipe(fuente=WEB)), "menu")
        links = [w for w in screen.walk() if isinstance(w, LinkLabel)]
        self.assertEqual([w.url for w in links], [WEB])
        with mock.patch("webbrowser.open", return_value=True) as opened:
            links[0].dispatch("on_release")
        opened.assert_called_once_with(WEB)
        screen.show(functions.normalize_recipe(recipe(pagina="12")), "menu")
        texts = [getattr(w, "text", "") for w in screen.walk()]
        self.assertIn("Origen: Recetas Arguiñano", texts)
        self.assertFalse([w for w in screen.walk() if isinstance(w, LinkLabel)])

    def test_manager_form_round_trip(self):
        import gestor_app
        with tempfile.TemporaryDirectory() as tmp:
            app = mock.Mock()
            app.logic = gestor_app.ManagerLogic(tmp)
            old = functions.normalize_recipe(recipe(pagina="12", raciones=4, nutricion={"kcal": 1}))
            app.logic.db, app.logic.sha = {"Sopas": [old]}, "sha"
            screen = gestor_app.ManagerScreen(app)
            screen.change_mode("edit")
            screen.load_recipe("Sopas", 0)
            self.assertEqual(screen.f_origin.text, "Recetas Arguiñano")
            self.assertEqual(screen.collect(), (old, []))
            screen.f_url.text = "sin protocolo"
            self.assertEqual(screen.collect()[1], [functions.BAD_URL])


if __name__ == "__main__":
    unittest.main()
