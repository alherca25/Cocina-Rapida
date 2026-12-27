"""Datos nutricionales de las recetas: kcal, proteínas, grasas e hidratos por ración.

Uso:
    python tools/nutricion.py calcular                      # tabla por receta, en pantalla
    python tools/nutricion.py lista                         # rehace docs/RACIONES.md
    python tools/nutricion.py aplicar <bd.json> <salida.json>
    python tools/nutricion.py importar <carpeta CSV de USDA>   # rehace los valores por 100 g

Tablas, en tools/nutricion/ (se editan a mano; separador «;»):
    ingredientes.csv  valores por 100 g comestibles, de dónde salen y cuánto pesa una unidad
    recetas.csv       raciones de cada receta; "confirmada": texto (lo dice la receta), sí o vacío
    ajustes.csv       cantidad que de verdad se come cuando no es la de la receta (aceite de freír,
                      ingredientes sin cantidad...); sustituye a todas las líneas de ese ingrediente
                      o lo añade si la receta lo usa y no lo tiene en la lista

«aplicar» sólo escribe las recetas con las raciones confirmadas y nunca modifica el archivo de
entrada. Las reglas de cálculo y las fuentes están en docs/NUTRICION.md.
"""
import argparse
import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "shared"))

import functions  # noqa: E402

TABLES = os.path.join(ROOT, "tools", "nutricion")
REPORT = os.path.join(ROOT, "docs", "RACIONES.md")
VALUES = ("kcal", "proteinas", "grasas", "hidratos")
SPOON_ML = 15
CONFIRMED = ("texto", "sí")

# USDA FoodData Central: número de cada nutriente en food_nutrient.csv.
KCAL, PROTEIN, FAT, CARBS, FIBER, ALCOHOL = "1008", "1003", "1004", "1005", "1079", "1018"
ALCOHOL_KCAL = 6.93       # kcal por gramo
ALCOHOL_RETAINED = 0.35   # parte del alcohol que queda tras cocinar


def read_table(name):
    with open(os.path.join(TABLES, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def write_table(name, rows):
    with open(os.path.join(TABLES, name), "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter=";", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def number(text, default=None):
    return float(text) if str(text or "").strip() else default


class Nutrition:
    def __init__(self, db):
        self.db = {cat: [functions.normalize_recipe(r) for r in recipes] for cat, recipes in db.items()}
        self.foods = {r["nombre"]: r for r in read_table("ingredientes.csv")}
        self.servings = {(r["categoria"], r["receta"]): r for r in read_table("recetas.csv")}
        self.changes = {}
        for r in read_table("ajustes.csv"):
            self.changes.setdefault((r["categoria"], r["receta"]), {})[r["ingrediente"]] = r

    def recipes(self):
        for category, recipes in self.db.items():
            for recipe in recipes:
                yield (category, recipe["nombre"]), recipe

    def grams(self, name, quantity, unit):
        """Gramos comestibles de una cantidad. Lanza ValueError si falta algún dato."""
        food = self.foods.get(name)
        if food is None:
            raise ValueError(f"«{name}» no está en ingredientes.csv")
        if food["usda"] == "0":
            return 0.0
        qty = functions.parse_quantity(quantity)
        if qty is None:
            raise ValueError(f"«{name}» no tiene cantidad: hace falta un ajuste")
        if unit == "g":
            weight = 1.0
        elif unit == "uds":
            weight = number(food["g_ud"])
        elif unit == "mL":
            weight = number(food["g_ml"])
        elif unit == "cuch":
            weight = number(food["g_cuch"]) or SPOON_ML * number(food["g_ml"], 0) or None
        else:
            weight = None
        if weight is None:
            raise ValueError(f"«{name}»: falta el peso de 1 {unit or '(sin unidad)'}")
        return qty * weight * number(food["comestible"], 1.0)

    def amounts(self, key, recipe):
        """[(ingrediente, gramos comestibles)] de toda la receta, con los ajustes aplicados."""
        changes = self.changes.get(key, {})
        lines = [i for i in recipe["ingredientes"] if i["nombre"] not in changes]
        lines += [{"nombre": c["ingrediente"], "cantidad": c["cantidad"], "unidad": c["unidad"]}
                  for c in changes.values()]
        try:
            return [(i["nombre"], self.grams(i["nombre"], i["cantidad"], i["unidad"])) for i in lines]
        except ValueError as exc:
            raise ValueError(f"{key[1]}: {exc}") from exc

    def total(self, key, recipe):
        """Valores de la receta entera."""
        out = dict.fromkeys(VALUES, 0.0)
        for name, grams in self.amounts(key, recipe):
            for value in VALUES:
                out[value] += grams / 100 * number(self.foods[name][value], 0.0)
        return out

    def per_serving(self, key, recipe, servings=None):
        servings = servings or int(self.servings[key]["raciones"])
        total = self.total(key, recipe)
        out = {value: round(total[value] / servings, 1) for value in VALUES}
        out["kcal"] = round(total["kcal"] / servings)
        return out


# ---------------------------------------------------------------------------
# Órdenes
# ---------------------------------------------------------------------------
def load_db(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def show(_args):
    data = Nutrition(load_db(functions.LOCAL_DB))
    for key, recipe in data.recipes():
        row, v = data.servings[key], data.per_serving(key, recipe)
        print(f"{key[0]:10} {recipe['nombre'][:48]:48} {row['raciones']:>3} rac. {v['kcal']:>5} kcal "
              f"P {v['proteinas']:>5} G {v['grasas']:>5} H {v['hidratos']:>5}  {row['confirmada']}")


def apply(args):
    """Copia de la base con «raciones» y «nutricion» en las recetas confirmadas."""
    if os.path.abspath(args.salida) == os.path.abspath(args.bd):
        sys.exit("La salida tiene que ser otro archivo.")
    source = load_db(args.bd)
    data = Nutrition(source)
    done, pending = 0, []
    for category, recipes in source.items():
        for raw, recipe in zip(recipes, data.db[category]):
            key = (category, recipe["nombre"])
            row = data.servings.get(key)
            if row is None or row["confirmada"] not in CONFIRMED:
                pending.append(recipe["nombre"])
                continue
            raw["raciones"] = int(row["raciones"])
            raw["nutricion"] = data.per_serving(key, recipe)
            done += 1
    with open(args.salida, "w", encoding="utf-8", newline="\n") as f:
        json.dump(source, f, indent=4, ensure_ascii=False)
    print(f"{done} recetas con datos en {args.salida}. Sin confirmar: {len(pending)}.")


def report(_args):
    data = Nutrition(load_db(functions.LOCAL_DB))
    groups = {"1": [], "2": [], "texto": []}
    for key, recipe in data.recipes():
        row = data.servings[key]
        v = data.per_serving(key, recipe)
        other = int(row["alternativa"]) if row["alternativa"] else None
        kcal_other = data.per_serving(key, recipe, other)["kcal"] if other else ""
        done = row["confirmada"] in CONFIRMED
        groups["texto" if done else row["revisar"]].append(
            (recipe["nombre"], key[0], row["raciones"], v, other or "", kcal_other, row["motivo"]))
    lines = [
        "# Raciones de las recetas: para confirmar", "",
        "Generado con `python tools/nutricion.py lista`; no editar a mano. Las raciones se cambian en "
        "`tools/nutricion/recetas.csv`.", "",
        "Las kcal son por ración y aproximadas. Cambiar las raciones cambia las kcal en proporción: "
        "con el doble de raciones, la mitad de kcal.", "",
        f"- **{len(groups['1'])} por revisar primero:** hay dos lecturas posibles o el resultado llama la atención.",
        f"- **{len(groups['2'])} con propuesta razonable:** la receta no lo dice, pero las cantidades encajan.",
        f"- **{len(groups['texto'])} ya resueltas:** el texto de la receta dice cuántas raciones son.", ""]
    for number_, group, title in ((1, "1", "Revisar primero"), (2, "2", "Propuesta razonable")):
        lines += [f"## {number_}. {title}", "",
                  "| N.º | Receta | Tipo | Propuesta | kcal | Otra opción | kcal | Por qué |",
                  "|--:|---|---|--:|--:|--:|--:|---|"]
        lines += [f"| {n} | {name} | {cat} | **{s}** | {v['kcal']} | {o} | {ko} | {why} |"
                  for n, (name, cat, s, v, o, ko, why) in enumerate(
                      groups[group], 1 if group == "1" else len(groups["1"]) + 1)]
        lines.append("")
    lines += ["## 3. Ya resueltas por el texto", "", "| Receta | Tipo | Raciones | kcal |", "|---|---|--:|--:|"]
    lines += [f"| {name} | {cat} | {s} | {v['kcal']} |" for name, cat, s, v, *_rest in groups["texto"]]
    with open(REPORT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{os.path.relpath(REPORT, ROOT)}: " + ", ".join(f"{k}={len(v)}" for k, v in groups.items()))


def parse_mix(expression):
    """"174036*0.5+167902*0.5" -> [("174036", 0.5), ("167902", 0.5)]."""
    parts = []
    for part in expression.split("+"):
        food_id, _sep, share = part.partition("*")
        if not re.fullmatch(r"\d+", food_id):
            raise ValueError(f"Identificador de USDA no válido: {part}")
        parts.append((food_id, float(share or 1)))
    return parts


def import_usda(args):
    """Rellena valores y descripción de ingredientes.csv a partir de la columna "usda"."""
    rows = read_table("ingredientes.csv")
    wanted = {i for r in rows if r["usda"] != "0" for i, _share in parse_mix(r["usda"])}

    def usda(name):
        with open(os.path.join(args.carpeta, name), encoding="utf-8", newline="") as f:
            yield from csv.DictReader(f)

    names = {r["fdc_id"]: r["description"] for r in usda("food.csv") if r["fdc_id"] in wanted}
    nutrients = {i: {} for i in wanted}
    for r in usda("food_nutrient.csv"):
        if r["fdc_id"] in wanted:
            nutrients[r["fdc_id"]][r["nutrient_id"]] = float(r["amount"])
    missing = [i for i in wanted if i not in names or KCAL not in nutrients[i]]
    if missing:
        sys.exit(f"No están en USDA: {', '.join(sorted(missing))}")
    for row in rows:
        mix = [] if row["usda"] == "0" else parse_mix(row["usda"])
        total = dict.fromkeys(VALUES, 0.0)
        for food_id, share in mix:
            n = nutrients[food_id]
            total["kcal"] += share * (n[KCAL] - n.get(ALCOHOL, 0) * ALCOHOL_KCAL * (1 - ALCOHOL_RETAINED))
            total["proteinas"] += share * n[PROTEIN]
            total["grasas"] += share * n[FAT]
            total["hidratos"] += share * max(0.0, n[CARBS] - n.get(FIBER, 0))
        for value in VALUES:
            row[value] = f"{total[value]:.1f}" if mix else "0"
        row["descripcion"] = " + ".join(names[i] for i, _share in mix) if mix else "No se cuenta"
    write_table("ingredientes.csv", rows)
    print(f"{len(rows)} ingredientes, {len(wanted)} alimentos de USDA.")


def main():
    parser = argparse.ArgumentParser(description="Datos nutricionales de las recetas.")
    commands = parser.add_subparsers(dest="orden", required=True)
    commands.add_parser("calcular").set_defaults(run=show)
    commands.add_parser("lista").set_defaults(run=report)
    p = commands.add_parser("aplicar")
    p.add_argument("bd")
    p.add_argument("salida")
    p.set_defaults(run=apply)
    p = commands.add_parser("importar")
    p.add_argument("carpeta")
    p.set_defaults(run=import_usda)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
