"""kcal y macros en la app: total del menú, límites y datos que faltan en la base publicada."""
import copy
import json
import os
import random
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "shared"))
sys.path.insert(0, os.path.join(ROOT, "client", "mobile"))
os.environ.setdefault("KIVY_NO_ARGS", "1")
os.environ.setdefault("KIVY_NO_CONSOLELOG", "1")

import functions  # noqa: E402
import nutrition  # noqa: E402
import recipe_translation  # noqa: E402

try:
    import kivy  # noqa: F401
    from kivy.core.window import Window
    HAS_WINDOW = Window is not None
except ImportError:
    HAS_WINDOW = False


def recipe(name, kcal=None, servings=4):
    r = {"nombre": name, "filtros": {}, "ingredientes": [{"nombre": "Arroz", "cantidad": "1", "unidad": "g"}]}
    if kcal is not None:
        r.update(raciones=servings,
                 nutricion={"kcal": kcal, "proteinas": 10.4, "grasas": 5.5, "hidratos": 20})
    return functions.normalize_recipe(r)


def limits(dia=0, plato=0):
    return {"dia": dia, "plato": plato}


DB = {"Sopas": [recipe("S1", 200), recipe("S2", 400), recipe("S3", 900), recipe("S?")],
      "Carnes": [recipe("C1", 500), recipe("C2", 700), recipe("C3", 1100)]}


class ValuesTests(unittest.TestCase):
    def test_serving_is_rounded(self):
        self.assertEqual(nutrition.serving(recipe("X", 604)),
                         {"kcal": 600, "proteinas": 10, "grasas": 6, "hidratos": 20})

    def test_missing_or_broken_data(self):
        for data in (None, {}, {"kcal": 100}, {"kcal": "x", "proteinas": 1, "grasas": 1, "hidratos": 1}, "x",
                     {"kcal": float("nan"), "proteinas": 1, "grasas": 1, "hidratos": 1}):
            with self.subTest(data=data):
                self.assertIsNone(nutrition.serving({"nutricion": data}))

    def test_total_adds_what_is_shown(self):
        total, missing = nutrition.menu_total([recipe("A", 604), recipe("B", 604), recipe("C")])
        self.assertEqual((total["kcal"], total["proteinas"], missing), (1200, 20, 1))
        self.assertEqual(nutrition.menu_total([recipe("C")]), (None, 1))
        self.assertEqual(nutrition.menu_total([]), (None, 0))

    def test_limit_text(self):
        menu = [recipe("A", 700), recipe("B", 700)]
        self.assertIn("quedan 100", nutrition.limit_text(menu, limits(dia=1500)))
        self.assertIn("te pasas 200", nutrition.limit_text(menu, limits(dia=1200)))
        self.assertEqual(nutrition.limit_text(menu, limits()), "")
        self.assertEqual(nutrition.over_limit(menu, limits(dia=1400)), 0)

    def test_shared_text(self):
        text = functions.menu_to_text([recipe("A", 700), recipe("B")])
        self.assertIn("Por ración: ≈ 700 kcal · proteínas 10 g", text)
        self.assertIn("La receta es para 4 raciones.", text)
        self.assertIn("1 plato sin datos", text)
        self.assertIn(nutrition.NOTE, text)
        self.assertNotIn("Total", functions.menu_to_text([recipe("A", 700)]))
        self.assertNotIn(nutrition.NOTE, functions.menu_to_text([recipe("B")]))


class LimitsTests(unittest.TestCase):
    def test_parse(self):
        for text in ("", " ", "0", None, 0):
            self.assertEqual(nutrition.parse_limit(text, "dia"), 0)
        self.assertEqual(nutrition.parse_limit(" 2000 ", "dia"), 2000)
        for text in ("1199", "6001", "-2000", "2.000", "dos mil", "²", "9" * 5000):
            with self.subTest(text=text[:9]), self.assertRaises(ValueError):
                nutrition.parse_limit(text, "dia")

    def test_saved_limits_ignore_bad_values(self):
        self.assertEqual(nutrition.saved_limits({"dia": 2000, "plato": 5}), limits(dia=2000))
        for data in (None, {}, [], "x"):
            self.assertEqual(nutrition.saved_limits(data), nutrition.NO_LIMITS)

    def test_dish_limit_leaves_out_unknown_and_heavier(self):
        names = [r["nombre"] for r in functions.menu_options(DB, "Sopas", "Todo", limits(plato=400))]
        self.assertEqual(names, ["S1", "S2"])
        self.assertEqual(functions.count_available(DB, "Sopas", "Todo"), 4)

    def test_menu_never_exceeds_a_reachable_limit(self):
        seen = set()
        for seed in range(300):
            random.seed(seed)
            menu = functions.build_menu(DB, {"Sopas": 2, "Carnes": 1}, "Todo", limits(dia=1300))
            self.assertEqual([d["Tipo"] for d in menu], ["Sopas", "Sopas", "Carnes"])
            self.assertEqual(len({d["nombre"] for d in menu}), 3)
            self.assertLessEqual(nutrition.menu_total(menu)[0]["kcal"], 1300)
            seen.add(frozenset(d["nombre"] for d in menu))
        self.assertEqual(seen, {frozenset(("S1", "S2", "C1")), frozenset(("S1", "S2", "C2"))})

    def test_unreachable_limit_gives_the_lowest_menu(self):
        menu = functions.build_menu(DB, {"Sopas": 2, "Carnes": 2}, "Todo", limits(dia=1200))
        self.assertEqual({d["nombre"] for d in menu}, {"S1", "S2", "C1", "C2"})
        self.assertEqual(nutrition.over_limit(menu, limits(dia=1200)), 600)

    def test_real_recipes(self):
        db = functions.normalize_db(functions.load_recipes(functions.LOCAL_DB, is_local=True))
        for seed in range(30):
            random.seed(seed)
            menu = functions.build_menu(db, {c: 1 for c in list(db)[:4]}, "Todo", limits(1500, 600))
            self.assertEqual(len(menu), 4)
            self.assertFalse(nutrition.over_limit(menu, limits(dia=1500)))
            self.assertTrue(all(nutrition.kcal(d) <= 600 for d in menu))
        every = {c: len(r) for c, r in db.items()}   # el caso más pesado no se queda colgado
        self.assertEqual(len(functions.build_menu(db, every, "Todo", limits(dia=6000))), sum(every.values()))

    def test_swap_respects_the_day(self):
        menu = [dict(DB["Sopas"][0], Tipo="Sopas"), dict(DB["Carnes"][1], Tipo="Carnes")]
        names = lambda lim: [r["nombre"] for r in functions.swap_options(DB, menu, 0, "Todo", lim)]  # noqa: E731
        self.assertEqual(names(limits()), ["S2", "S3", "S?"])
        self.assertEqual(names(limits(dia=1200)), ["S2"])


class MissingDataTests(unittest.TestCase):
    def test_filled_only_with_same_ingredients(self):
        reference = {"Sopas": [recipe("A", 300), recipe("B", 300), recipe("C", 300), recipe("D", 300)]}
        db = {"Sopas": [recipe("A"), recipe("B"), recipe("C", 500), recipe("D"), recipe("E")], "Otra": [recipe("A")]}
        db["Sopas"][1]["ingredientes"][0]["cantidad"] = "2"
        db["Sopas"][3]["raciones"] = 2
        nutrition.fill_missing(db, reference)
        self.assertEqual([nutrition.kcal(r) for r in db["Sopas"]], [300, None, 500, None, None])
        self.assertIsNone(nutrition.kcal(db["Otra"][0]))

    def test_published_db_without_the_new_fields(self):
        """La app descarga una base sin kcal y las toma de la copia incluida."""
        bundled = functions.load_recipes(functions.LOCAL_DB, is_local=True)
        db = copy.deepcopy(bundled)
        for recipes in db.values():
            for r in recipes:
                del r["raciones"], r["nutricion"]
        db = functions.normalize_db(db)
        functions.fill_nutrition(db)
        self.assertEqual(db, functions.normalize_db(bundled))

    def test_translation_keeps_the_values(self):
        self.assertEqual(nutrition.kcal(recipe_translation.translate_recipe(recipe("A", 300), {})), 300)


@unittest.skipUnless(HAS_WINDOW, "kivy no instalado o sin pantalla")
class AppTests(unittest.TestCase):
    def setUp(self):
        import recetario_app
        self.mod = recetario_app
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name

    def logic(self):
        logic = self.mod.PlannerLogic(self.dir)
        logic.db_es = copy.deepcopy(DB)
        logic.apply_language()
        return logic

    def test_limits_are_saved_and_adjust_the_amounts(self):
        logic = self.logic()
        logic.set_amount("Sopas", 4)
        self.assertEqual(logic.set_limits(limits(2000, 400)), ["Sopas"])
        self.assertEqual(logic.selection, {"Sopas": 2})
        logic.save_state()
        self.assertEqual(self.logic().limits, limits(2000, 400))

    def test_state_from_older_versions(self):
        with open(os.path.join(self.dir, "estado.json"), "w", encoding="utf-8") as f:
            json.dump({"filter": "Todo", "selection": {"Sopas": 2}, "menu": [], "checked": []}, f)
        logic = self.logic()
        self.assertEqual((logic.selection, logic.limits), ({"Sopas": 2}, nutrition.NO_LIMITS))

    def test_dialog_rejects_bad_values(self):
        saved = []
        dialog = self.mod.LimitsDialog(limits(2000), saved.append)
        dialog.fields["plato"].text = "50"
        with mock.patch.object(dialog, "dismiss") as dismiss:
            dialog._press(dialog.save)
            self.assertEqual((saved, dismiss.called), ([], False))
            self.assertIn("200", dialog.error.text)
            dialog.fields["plato"].text = "600"
            dialog._press(dialog.save)
            self.assertEqual((saved, dismiss.called), ([limits(2000, 600)], True))


if __name__ == "__main__":
    unittest.main()
