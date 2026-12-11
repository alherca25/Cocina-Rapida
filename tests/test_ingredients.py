"""Nombres y unidades de los ingredientes, lista de la compra y contenido de la BD."""
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path[:0] = [os.path.join(ROOT, "shared"), os.path.join(ROOT, "client", "mobile")]

import functions
import ingredients
import recipe_translation

# Con alguno de estos una receta no puede llevar «Sin gluten» (docs/INGREDIENTES.md).
GLUTEN_OR_DOUBT = (
    "harina|pan |pan rallado|rebanada|fideos|pasta|espagueti|macarrones|tallarines|cuscús|avena|"
    "galleta|hojaldre|soja|caldo|chorizo|morcilla|butifarra|jamón|panceta|lacón|adobado|"
    "tomate frito|salsa de tomate|mostaza|mayonesa|alioli|queso rallado|azúcar glas|cacao|"
    "chocolate|curry|polenta|tapioca|levadura|carne picada|gulas").split("|")
MEAT = ("pollo|pavo|ternera|cerdo|cordero|conejo|jamón|panceta|chorizo|butifarra|bacalao|salmón|"
        "atún|bonito|merluza|gamba|calamar|sepia|pulpo|dorada|lubina|rape|mejill|caldo de carne|"
        "caldo de ave|caldo de pollo|caldo de pescado").split("|")


def ing(name, qty="", unit=""):
    return {"nombre": name, "cantidad": qty, "unidad": unit}


def shopping(*ings):
    return functions.aggregate_ingredients([{"ingredientes": list(ings)}])


class NormalizeTests(unittest.TestCase):
    def test_names(self):
        for raw, name in [("tomates  Pera", "Tomate pera"), ("Alachofa", "Alcachofa"),
                          ("Fiedos", "Fideos"), ("SAL FINA", "Sal"), ("Huevos", "Huevo"),
                          ("Ingrediente nuevo", "Ingrediente nuevo")]:
            self.assertEqual(ingredients.canonical_name(raw), name)

    def test_units(self):
        self.assertEqual(ingredients.normalize_ingredient(ing("Patata", "1,5", "kg")), ing("Patata", "1500", "g"))
        self.assertEqual(ingredients.normalize_ingredient(ing("Leche", "2", "dl")), ing("Leche", "200", "mL"))
        self.assertEqual(ingredients.normalize_ingredient(ing("Tomate", "2", "unidades")), ing("Tomate", "2", "uds"))

    def test_pantry_unit_means_to_taste(self):
        self.assertEqual(ingredients.normalize_ingredient(ing("Sal", "1", "uds")), ing("Sal"))
        self.assertEqual(ingredients.normalize_ingredient(ing("Sal", "Al gusto")), ing("Sal"))
        # ... pero 2 hojas de laurel o 7 g de sal sí son un dato de la receta.
        self.assertEqual(ingredients.normalize_ingredient(ing("Laurel", "2", "uds")), ing("Laurel", "2", "uds"))
        self.assertEqual(ingredients.normalize_ingredient(ing("Sal", "7", "g")), ing("Sal", "7", "g"))

    def test_is_idempotent(self):
        once = ingredients.normalize_ingredient(ing("Pimentón", "1", "cucharadita"))
        self.assertEqual(ingredients.normalize_ingredient(once), once)

    def test_source_survives(self):
        recipe = {"nombre": "A", "fuente": " https://x ", "ingredientes": []}
        self.assertEqual(functions.normalize_recipe(recipe)["fuente"], "https://x")
        self.assertNotIn("fuente", functions.normalize_recipe({"nombre": "A"}))


class ShoppingTests(unittest.TestCase):
    def test_pantry_is_one_line_without_quantity(self):
        items = shopping(ing("Sal", "1", "uds"), ing("sal", "2", "cuch"), ing("Sal fina", "7", "g"))
        self.assertEqual(items, [ing("Sal")])
        self.assertEqual(functions.amount_text(items[0]), "Al gusto")

    def test_convertible_units_are_added(self):
        self.assertEqual(shopping(ing("Harina", "2", "cuch"), ing("harina", "100", "g")), [ing("Harina", "120", "g")])

    def test_other_units_share_the_line(self):
        self.assertEqual(shopping(ing("Zanahoria", "800", "g"), ing("Zanahorias", "3", "uds")),
                         [ing("Zanahoria", "3 uds + 800 g")])

    def test_real_amount_of_coarse_salt(self):
        self.assertEqual(shopping(ing("Sal gruesa", "3000", "g")), [ing("Sal gruesa", "3000", "g")])

    def test_alphabetical_order_ignores_accents(self):
        names = [i["nombre"] for i in shopping(ing("Ñora"), ing("Zumo"), ing("Nueces"), ing("Ánade"), ing("Ajo"))]
        self.assertEqual(names, ["Ajo", "Ánade", "Nueces", "Ñora", "Zumo"])

    def test_old_marks_are_kept_only_if_all_were_ticked(self):
        menu = [{"ingredientes": [ing("Sal", "1", "uds"), ing("Sal", "1", "cuch"), ing("Tomate", "2", "uds"),
                                  ing("Tomate", "100", "g"), ing("Agua caliente", "1", "mL")]}]
        old = ["sal|uds", "sal|cuch", "tomate|uds", "agua caliente|mL"]
        self.assertEqual(functions.migrate_checked(old, menu), {"sal", "agua"})
        self.assertEqual(functions.migrate_checked(["sal"], menu), {"sal"})


class HideCheckedTests(unittest.TestCase):
    def setUp(self):
        try:
            from recetario_app import PlannerLogic
        except ImportError as exc:
            self.skipTest(f"sin Kivy: {exc}")
        self.logic = PlannerLogic
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name

    def test_persists_and_resets(self):
        logic = self.logic(self.dir)
        logic.toggle_checked("sal", True)
        logic.toggle_hide_checked()
        again = self.logic(self.dir)
        self.assertTrue(again.hide_checked)
        self.assertEqual(again.checked, {"sal"})
        again.uncheck_all()
        self.assertFalse(self.logic(self.dir).hide_checked)


class DatabaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(functions.LOCAL_DB, encoding="utf-8") as f:
            cls.db = json.load(f)
        with open(os.path.splitext(functions.LOCAL_DB)[0] + ".en.json", encoding="utf-8") as f:
            cls.en = json.load(f)
        cls.recipes = [r for recipes in cls.db.values() for r in recipes]

    def test_already_normalized(self):
        for r in self.recipes:
            self.assertEqual(functions.normalize_recipe(r), r)

    def test_names_are_in_the_catalog(self):
        known = set(ingredients.CATALOG)
        self.assertEqual({i["nombre"] for r in self.recipes for i in r["ingredientes"]} - known, set())
        self.assertEqual(len({ingredients._fold(n) for n in known}), len(known))

    def test_gluten_free_labels(self):
        for r in self.recipes:
            if r["filtros"]["gluten_free"]:
                bad = [i["nombre"] for i in r["ingredientes"]
                       if any(w in i["nombre"].lower() + " " for w in GLUTEN_OR_DOUBT)]
                self.assertEqual(bad, [], r["nombre"])

    def test_vegetarian_labels(self):
        for r in self.recipes:
            if r["filtros"]["vegetariano"]:
                bad = [i["nombre"] for i in r["ingredientes"] if any(w in i["nombre"].lower() for w in MEAT)]
                self.assertEqual(bad, [], r["nombre"])

    def test_english_is_complete(self):
        self.assertEqual(recipe_translation.stale_entries(self.db, self.en), ([], []))


if __name__ == "__main__":
    unittest.main()
