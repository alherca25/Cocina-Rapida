"""Datos nutricionales: tablas completas, cálculo y escritura en la base."""
import argparse
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for sub in ("shared", "tools"):
    sys.path.insert(0, os.path.join(ROOT, sub))

import functions  # noqa: E402
import nutricion  # noqa: E402


class NutritionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = nutricion.load_db(functions.LOCAL_DB)
        cls.data = nutricion.Nutrition(cls.source)
        cls.recipes = dict(cls.data.recipes())

    def test_tables_match_the_recipes(self):
        used = {i["nombre"] for r in self.recipes.values() for i in r["ingredientes"]}
        self.assertEqual(used, set(self.data.foods))
        self.assertEqual(set(self.recipes), set(self.data.servings))
        self.assertLessEqual(set(self.data.changes), set(self.recipes))

    def test_servings_table(self):
        for key, row in self.data.servings.items():
            with self.subTest(receta=key[1]):
                self.assertGreater(int(row["raciones"]), 0)
                self.assertIn(row["confirmada"], ("", *nutricion.CONFIRMED))
                if not row["confirmada"]:
                    self.assertIn(row["revisar"], ("1", "2"))
                    self.assertTrue(row["motivo"])

    def test_every_recipe_has_plausible_values(self):
        for key, recipe in self.recipes.items():
            with self.subTest(receta=key[1]):
                v = self.data.per_serving(key, recipe)
                self.assertTrue(80 <= v["kcal"] <= 1200, v)
                macros = 4 * v["proteinas"] + 9 * v["grasas"] + 4 * v["hidratos"]
                # El resto es alcohol (peras al vino), fibra y el redondeo de USDA.
                self.assertAlmostEqual(macros / v["kcal"], 1, delta=0.2)

    def test_grams(self):
        self.assertEqual(self.data.grams("Arroz", "150", "g"), 150)
        self.assertAlmostEqual(self.data.grams("Aceite de oliva", "100", "mL"), 92)
        self.assertEqual(self.data.grams("Sal", "", ""), 0)
        for name, quantity, unit in (("Arroz", "", "g"), ("Arroz", "1", ""), ("No existe", "1", "g")):
            with self.subTest(name=name, unit=unit), self.assertRaises(ValueError):
                self.data.grams(name, quantity, unit)

    def test_adjustment_replaces_and_adds(self):
        data = nutricion.Nutrition({"Sopas": [{"nombre": "X", "elaboracion": "x", "filtros": {}, "ingredientes": [
            {"nombre": "Arroz", "cantidad": "100", "unidad": "g"},
            {"nombre": "Aceite de oliva", "cantidad": "500", "unidad": "mL"}]}]})
        key, recipe = next(data.recipes())
        data.changes = {key: {n: {"ingrediente": n, "cantidad": q, "unidad": "g"}
                              for n, q in (("Aceite de oliva", "20"), ("Mantequilla", "10"))}}
        self.assertEqual(dict(data.amounts(key, recipe)), {"Arroz": 100, "Aceite de oliva": 20, "Mantequilla": 10})

    def test_apply_writes_only_confirmed_recipes(self):
        with tempfile.TemporaryDirectory() as folder:
            out = os.path.join(folder, "salida.json")
            with open(functions.LOCAL_DB, "rb") as f:
                before = f.read()
            with contextlib.redirect_stdout(io.StringIO()):
                nutricion.apply(argparse.Namespace(bd=functions.LOCAL_DB, salida=out))
            with open(functions.LOCAL_DB, "rb") as f:
                self.assertEqual(before, f.read())
            with open(out, encoding="utf-8") as f:
                result = json.load(f)
        for category, recipes in result.items():
            for old, new in zip(self.source[category], recipes, strict=True):
                row = self.data.servings[(category, functions.normalize_recipe(old)["nombre"])]
                self.assertEqual("nutricion" in new, row["confirmada"] in nutricion.CONFIRMED)
                self.assertEqual(*({k: v for k, v in r.items() if k not in ("raciones", "nutricion")}
                                   for r in (old, new)))

    def test_unconfirmed_recipes_are_skipped(self):
        rows = nutricion.read_table("recetas.csv")
        rows[0]["confirmada"] = ""
        tables = {"recetas.csv": rows}
        read = nutricion.read_table
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(nutricion, "read_table", lambda name: tables.get(name) or read(name)), \
                contextlib.redirect_stdout(io.StringIO()):
            source, out = (os.path.join(folder, n) for n in ("bd.json", "salida.json"))
            clean = {c: [{k: v for k, v in r.items() if k not in ("raciones", "nutricion")} for r in recipes]
                     for c, recipes in self.source.items()}
            with open(source, "w", encoding="utf-8") as f:
                json.dump(clean, f)
            nutricion.apply(argparse.Namespace(bd=source, salida=out))
            result = nutricion.load_db(out)
        without = [r["nombre"] for recipes in result.values() for r in recipes if "nutricion" not in r]
        self.assertEqual(without, [rows[0]["receta"]])

    def test_bundled_db_is_up_to_date(self):
        """La copia incluida en la app lleva los datos de las tablas actuales."""
        for key, recipe in self.recipes.items():
            with self.subTest(receta=key[1]):
                self.assertEqual(recipe["raciones"], int(self.data.servings[key]["raciones"]))
                self.assertEqual(recipe["nutricion"], self.data.per_serving(key, recipe))

    def test_apply_refuses_to_overwrite_the_input(self):
        with self.assertRaises(SystemExit):
            nutricion.apply(argparse.Namespace(bd=functions.LOCAL_DB, salida=functions.LOCAL_DB))

    def test_report_is_up_to_date(self):
        with open(nutricion.REPORT, encoding="utf-8") as f:
            text = f.read()
        for (_category, name), row in self.data.servings.items():
            with self.subTest(receta=name):
                self.assertRegex(text, rf"\| {nutricion.re.escape(name)} \| [^|]+ \| {row['raciones']} \|")


if __name__ == "__main__":
    unittest.main()
