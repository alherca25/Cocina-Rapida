"""Tests de la pantalla de la compra: al marcar sólo cambia lo necesario (sin rehacer la lista)."""
import json
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "shared"))
sys.path.insert(0, os.path.join(ROOT, "client", "mobile"))
os.environ.setdefault("KIVY_NO_ARGS", "1")
os.environ.setdefault("KIVY_NO_CONSOLELOG", "1")

import functions  # noqa: E402

try:
    import kivy  # noqa: F401
    from kivy.core.window import Window
    HAS_WINDOW = Window is not None
except ImportError:
    HAS_WINDOW = False

NAMES = [f"Ingrediente {i:02d}" for i in range(80)]


def dish(name, names):
    return {"nombre": name, "Tipo": "Sopas", "pagina": "", "elaboracion": "", "filtros": {},
            "ingredientes": [{"nombre": n, "cantidad": "1", "unidad": "uds"} for n in names]}


@unittest.skipUnless(HAS_WINDOW, "kivy no instalado o sin pantalla")
class ShoppingScreenTests(unittest.TestCase):
    def setUp(self):
        import recetario_app
        self.mod = recetario_app
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        # El retardo de «Ocultar lo comprado» se ejecuta a mano con run_scheduled().
        self.scheduled = []
        patcher = mock.patch.object(recetario_app, "Clock", SimpleNamespace(
            schedule_once=lambda fn, delay=0: self.scheduled.append(fn)))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.logic = recetario_app.PlannerLogic(self.dir)
        self.logic.menu = [dish("A", NAMES[:40]), dish("B", NAMES[40:])]
        self.screen = recetario_app.MenuScreen(
            SimpleNamespace(logic=self.logic, go_home=lambda: None))
        self.screen.select_tab("Compra")

    def run_scheduled(self):
        pending, self.scheduled = self.scheduled, []
        for fn in pending:
            fn(0)

    def rows(self):
        """{nombre: fila} de las filas que se ven, en orden."""
        return {r.item_name: r for r in self.screen.walk()
                if isinstance(r, self.mod.ShoppingRow)}

    def tap(self, name):
        self.rows()[name].box.dispatch("on_release")

    def button(self, text):
        return next((w for w in self.screen.walk() if isinstance(w, self.mod.RoundButton)
                     and w.text == text), None)

    def texts(self):
        return [w.text for w in self.screen.walk() if isinstance(w, self.mod.AutoLabel)]

    def struck(self):
        return [n for n, r in self.rows().items() if r.name_lbl.text == f"[s]{n}[/s]"]

    def saved(self):
        with open(os.path.join(self.dir, "estado.json"), encoding="utf-8") as f:
            return set(json.load(f)["checked"])

    def test_tick_is_immediate_saved_and_reuses_rows(self):
        before = self.rows()
        with mock.patch.object(self.mod, "ShoppingRow", side_effect=AssertionError("fila rehecha")):
            row = before[NAMES[3]]
            row.box.dispatch("on_release")
        self.assertEqual(self.scheduled, [])             # sin esperas
        self.assertEqual(row.name_lbl.text, f"[s]{NAMES[3]}[/s]")
        self.assertEqual(list(row.name_lbl.color), self.mod.C.INK_SOFT)
        self.assertEqual(list(row.qty_lbl.color), self.mod.C.INK_SOFT)
        self.assertEqual(self.saved(), {NAMES[3].lower()})  # ya en disco
        after = self.rows()
        self.assertEqual(list(after), NAMES)
        self.assertTrue(all(after[n] is before[n] for n in NAMES))

    def test_summary_and_buttons_follow_the_marks(self):
        self.assertIsNone(self.button("Ocultar lo comprado"))
        self.tap(NAMES[0])
        self.tap(NAMES[1])
        self.assertIn("78 por comprar · 2 en el carro. Marca lo que ya tengas.", self.texts())
        self.assertIsNotNone(self.button("Ocultar lo comprado"))
        self.assertIsNotNone(self.button("Desmarcar todo"))
        self.tap(NAMES[0])
        self.tap(NAMES[1])
        self.assertEqual((self.struck(), self.saved()), ([], set()))
        self.assertIn("80 por comprar · 0 en el carro. Marca lo que ya tengas.", self.texts())
        self.assertIsNone(self.button("Ocultar lo comprado"))
        self.assertIsNone(self.button("Desmarcar todo"))

    def test_hide_and_show(self):
        self.tap(NAMES[5])
        self.button("Ocultar lo comprado").dispatch("on_release")
        self.assertNotIn(NAMES[5], self.rows())
        self.tap(NAMES[7])
        self.assertTrue(self.rows()[NAMES[7]].box.active)  # la marca se ve antes de irse
        self.assertEqual(self.saved(), {NAMES[5].lower(), NAMES[7].lower()})
        self.run_scheduled()
        self.assertEqual(len(self.rows()), 78)
        self.button("Mostrar lo comprado").dispatch("on_release")
        self.assertEqual(self.struck(), [NAMES[5], NAMES[7]])
        self.assertEqual(list(self.rows()), NAMES)  # cada una vuelve a su sitio

    def test_untick_before_hidden_row_leaves(self):
        self.logic.hide_checked = True
        self.screen.refresh()
        self.tap(NAMES[2])
        self.tap(NAMES[2])
        self.run_scheduled()
        self.assertIn(NAMES[2], self.rows())
        self.assertEqual(self.saved(), set())

    def test_change_of_tab_before_hidden_row_leaves(self):
        self.logic.hide_checked = True
        self.screen.refresh()
        self.tap(NAMES[2])
        self.screen.select_tab("Platos")
        self.run_scheduled()
        self.assertEqual(self.rows(), {})
        self.assertIn("A", self.texts())

    def test_everything_bought_and_uncheck_all(self):
        self.logic.checked = {n.lower() for n in NAMES[1:]}
        self.logic.hide_checked = True
        self.screen.refresh()
        self.tap(NAMES[0])
        self.run_scheduled()
        self.assertIn("Ya lo tienes todo.", self.texts())
        with mock.patch.object(self.logic, "save_state", wraps=self.logic.save_state) as save:
            self.button("Desmarcar todo").dispatch("on_release")
        save.assert_called_once()  # las casillas se limpian sin volver a guardar una a una
        self.assertEqual((list(self.rows()), self.struck()), (NAMES, []))
        self.assertFalse(any(r.box.active for r in self.rows().values()))

    def test_reopening_keeps_the_marks(self):
        self.tap(NAMES[9])
        self.screen.app.logic = self.mod.PlannerLogic(self.dir)
        self.screen.app.logic.menu = self.logic.menu
        self.screen.refresh()
        self.assertEqual(self.struck(), [NAMES[9]])
        self.assertTrue(self.rows()[NAMES[9]].box.active)

    def test_follows_the_menu_when_recipes_are_reloaded(self):
        # Mismas recetas, descargadas otra vez: no hay nada que rehacer.
        before = self.rows()
        self.logic.menu = json.loads(json.dumps(self.logic.menu))
        self.tap(NAMES[0])
        self.assertIs(self.rows()[NAMES[0]], before[NAMES[0]])
        # Una receta ha cambiado: la lista también.
        self.logic.menu = [self.logic.menu[0], dish("B", ["Ingrediente nuevo"])]
        self.tap(NAMES[1])
        self.assertEqual(sorted(self.rows()), sorted(NAMES[:40] + ["Ingrediente nuevo"]))
        self.assertEqual(self.struck(), NAMES[:2])
        self.assertEqual({functions.item_key(i) for i in self.logic.shopping_list()} & self.saved(),
                         {n.lower() for n in NAMES[:2]})


if __name__ == "__main__":
    unittest.main()
