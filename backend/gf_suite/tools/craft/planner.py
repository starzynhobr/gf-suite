"""Planejador de fabricação: da lista de alvos até os materiais base, sem interface.

Regras:
- cada receita produz 1 item; um item pode ter várias receitas (``choices`` escolhe qual);
- ``owned`` (o que a pessoa já tem) vale para qualquer item: ter 1 intermediário corta a
  sub-árvore dele daquela quantidade;
- ``as_base``: itens fabricáveis que a pessoa prefere tratar como material (comprar/farmar);
- ciclo de receitas (A usa B, B usa A) é cortado na aresta que volta: o que ela pede
  entra como material, o resto da receita segue normal.

A demanda é propagada em ordem topológica (quem usa antes de quem é usado), então um
intermediário pedido por vários pais soma tudo antes de descontar o que se tem.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, field

from ...gamedata.recipes import Recipe

MAX_TREE_NODES = 4000


@dataclass(frozen=True)
class PlanInput:
    targets: tuple[tuple[int, int], ...]
    owned: Mapping[int, int] = field(default_factory=dict)
    choices: Mapping[int, int] = field(default_factory=dict)
    as_base: frozenset[int] = frozenset()


@dataclass
class Plan:
    materials: list[dict]  # base: item, need, owned, missing
    intermediates: list[dict]  # fabricáveis no caminho: item, need, owned, craft
    steps: list[dict]  # ordem de fabricação: item, count, tier (0 = mais perto dos materiais)
    trees: list[dict]  # uma árvore por alvo (quantidades brutas, sem descontar o que se tem)
    progress: float  # 0..1 dos materiais base já reunidos
    craft_seconds: int


def _recipe(item: int, recipes: Mapping[int, list[Recipe]], plan_input: PlanInput) -> Recipe | None:
    if item in plan_input.as_base:
        return None
    options = recipes.get(item)
    if not options:
        return None
    index = plan_input.choices.get(item, 0)
    return options[index] if 0 <= index < len(options) else options[0]


def _order(plan_input: PlanInput, recipes: Mapping[int, list[Recipe]]) -> tuple[list[int], set[tuple[int, int]]]:
    """Itens fabricáveis alcançáveis em pós-ordem (filhos antes dos pais) e as arestas que fecham ciclo."""
    postorder: list[int] = []
    done: set[int] = set()
    on_stack: set[int] = set()
    back_edges: set[tuple[int, int]] = set()

    def visit(item: int) -> None:
        if item in done:
            return
        recipe = _recipe(item, recipes, plan_input)
        if recipe is None:
            return
        on_stack.add(item)
        for ingredient, _ in recipe.ingredients:
            if ingredient in on_stack:
                back_edges.add((item, ingredient))
                continue
            visit(ingredient)
        on_stack.discard(item)
        done.add(item)
        postorder.append(item)

    for target, _ in plan_input.targets:
        visit(target)
    return postorder, back_edges


def build(plan_input: PlanInput, recipes: Mapping[int, list[Recipe]]) -> Plan:
    postorder, back_edges = _order(plan_input, recipes)
    craftable = set(postorder)
    owned = {item: max(0, int(qty)) for item, qty in plan_input.owned.items()}

    need: Counter[int] = Counter()
    loop_need: Counter[int] = Counter()  # pedido por uma aresta de ciclo: entra como material
    for target, qty in plan_input.targets:
        need[target] += max(0, int(qty))

    crafts: dict[int, int] = {}
    seconds = 0
    for item in reversed(postorder):  # pais antes dos filhos
        recipe = _recipe(item, recipes, plan_input)
        assert recipe is not None
        count = max(0, need[item] - owned.get(item, 0))
        crafts[item] = count
        seconds += count * recipe.time_seconds
        for ingredient, qty in recipe.ingredients:
            if (item, ingredient) in back_edges:
                loop_need[ingredient] += count * qty
            else:
                need[ingredient] += count * qty

    targets = {target for target, _ in plan_input.targets}
    base_need: Counter[int] = Counter({item: total for item, total in need.items() if item not in craftable})
    base_need.update(loop_need)
    materials = []
    for item, total in base_need.items():
        if total <= 0:
            continue
        have = owned.get(item, 0)
        materials.append({"item": item, "need": total, "owned": have, "missing": max(0, total - have)})
    materials.sort(key=lambda row: (-row["need"], row["item"]))

    intermediates = [
        {"item": item, "need": need[item], "owned": owned.get(item, 0), "craft": crafts[item]}
        for item in reversed(postorder)
        if item in craftable and item not in targets and need[item] > 0
    ]

    tier = _tiers(postorder, craftable, recipes, plan_input)
    steps = [
        {"item": item, "count": crafts[item], "tier": tier[item]}
        for item in postorder
        if item in craftable and crafts.get(item, 0) > 0
    ]
    steps.sort(key=lambda row: row["tier"])  # estável: mantém a pós-ordem dentro do mesmo nível

    total_need = sum(row["need"] for row in materials)
    gathered = sum(min(row["owned"], row["need"]) for row in materials)
    return Plan(
        materials=materials,
        intermediates=intermediates,
        steps=steps,
        trees=[_tree(target, qty, recipes, plan_input) for target, qty in plan_input.targets],
        progress=gathered / total_need if total_need else 1.0,
        craft_seconds=seconds,
    )


def _tiers(postorder: list[int], craftable: set[int], recipes, plan_input: PlanInput) -> dict[int, int]:
    """Nível de cada fabricável: 0 se só usa materiais, senão 1 + o maior nível dos ingredientes."""
    tier: dict[int, int] = {}
    for item in postorder:
        if item not in craftable:
            continue
        recipe = _recipe(item, recipes, plan_input)
        below = [tier[i] for i, _ in recipe.ingredients if i in craftable and i in tier] if recipe else []
        tier[item] = 1 + max(below) if below else 0
    return tier


def _tree(target: int, qty: int, recipes, plan_input: PlanInput) -> dict:
    budget = [MAX_TREE_NODES]

    def node(item: int, amount: int, path: frozenset[int]) -> dict:
        budget[0] -= 1
        options = recipes.get(item) or []
        recipe = _recipe(item, recipes, plan_input)
        result: dict = {"item": item, "qty": amount, "recipes": len(options), "choice": plan_input.choices.get(item, 0)}
        if item in plan_input.as_base and options:
            result["as_base"] = True
        if recipe is None:
            return result
        if item in path:
            result["cycle"] = True
            return result
        if budget[0] <= 0:
            result["truncated"] = True
            return result
        result["children"] = [node(i, amount * q, path | {item}) for i, q in recipe.ingredients]
        return result

    return node(target, max(0, int(qty)), frozenset())
