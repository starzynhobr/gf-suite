from gf_suite.gamedata.recipes import Recipe
from gf_suite.tools.craft.planner import PlanInput, build


def recipes(*rows):
    result = {}
    for output, ingredients in rows:
        result.setdefault(output, []).append(Recipe(len(result) + 1, output, tuple(ingredients), 10, (1, 99)))
    return result


# A = B + C + 75 M ; B = C + 10 N ; C = 7 N + 27 P
CHAIN = recipes(
    ("A", [("B", 1), ("C", 1), ("M", 75)]),
    ("B", [("C", 1), ("N", 10)]),
    ("C", [("N", 7), ("P", 27)]),
)


def materials(plan):
    return {row["item"]: (row["need"], row["missing"]) for row in plan.materials}


def test_full_chain_totals():
    plan = build(PlanInput(targets=(("A", 1),)), CHAIN)
    # C é pedido duas vezes (por A e por B) e só então expandido
    assert materials(plan) == {"M": (75, 75), "N": (24, 24), "P": (54, 54)}
    assert [(s["item"], s["count"]) for s in plan.steps] == [("C", 2), ("B", 1), ("A", 1)]
    assert plan.craft_seconds == 40


def test_quantity_multiplies():
    plan = build(PlanInput(targets=(("A", 3),)), CHAIN)
    assert materials(plan)["P"] == (162, 162)


def test_owned_intermediate_cuts_subtree():
    plan = build(PlanInput(targets=(("A", 1),), owned={"B": 1}), CHAIN)
    assert materials(plan) == {"M": (75, 75), "N": (7, 7), "P": (27, 27)}
    assert ("B", 0) not in [(s["item"], s["count"]) for s in plan.steps]


def test_owned_base_material_and_progress():
    plan = build(PlanInput(targets=(("A", 1),), owned={"M": 100}), CHAIN)
    assert materials(plan)["M"] == (75, 0)
    assert 0 < plan.progress < 1


def test_as_base_treats_craftable_as_material():
    plan = build(PlanInput(targets=(("A", 1),), as_base=frozenset({"B"})), CHAIN)
    assert materials(plan) == {"B": (1, 1), "M": (75, 75), "N": (7, 7), "P": (27, 27)}


def test_recipe_choice():
    alt = dict(CHAIN)
    alt["C"] = CHAIN["C"] + recipes(("C", [("Q", 2)]))["C"]
    plan = build(PlanInput(targets=(("C", 1),), choices={"C": 1}), alt)
    assert materials(plan) == {"Q": (2, 2)}
    assert plan.trees[0]["recipes"] == 2


def test_cycle_is_cut():
    loop = recipes(("X", [("Y", 1)]), ("Y", [("X", 2), ("Z", 1)]))
    plan = build(PlanInput(targets=(("X", 1),)), loop)
    assert materials(plan) == {"X": (2, 2), "Z": (1, 1)}


def test_tree_has_raw_quantities():
    tree = build(PlanInput(targets=(("A", 2),), owned={"B": 5}), CHAIN).trees[0]
    b = tree["children"][0]
    assert (b["item"], b["qty"]) == ("B", 2)
    assert [c["qty"] for c in b["children"]] == [2, 20]
