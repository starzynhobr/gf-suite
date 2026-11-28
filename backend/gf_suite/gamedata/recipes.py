"""Receitas da fabricação do sprite (``C_ElfCombine.ini``).

Colunas: 0 id da receita, 3/4 faixa de nível do sprite, 9 tempo (s), 10 item produzido,
e até três ingredientes (12/14, 15/17, 18/20) = (item, quantidade). Alguns itens têm mais
de uma receita (≈130); a ordem do arquivo é mantida e a primeira é a padrão.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from .tables import DB_DIR, int_field, read_db

INGREDIENT_COLUMNS = ((12, 14), (15, 17), (18, 20))


@dataclass(frozen=True)
class Recipe:
    id: int
    output: int
    ingredients: tuple[tuple[int, int], ...]  # (item, quantidade)
    time_seconds: int
    sprite_level: tuple[int, int]


def load(game_dir: Path) -> dict[int, list[Recipe]]:
    """Item produzido → receitas, na ordem do arquivo."""
    by_output: dict[int, list[Recipe]] = defaultdict(list)
    path = game_dir / DB_DIR / "C_ElfCombine.ini"
    if not path.is_file():
        return {}
    for fields in read_db(path):
        output = int_field(fields, 10)
        if not output:
            continue
        ingredients = tuple(
            (item, int_field(fields, qty_col, 1) or 1)
            for item_col, qty_col in INGREDIENT_COLUMNS
            if (item := int_field(fields, item_col))
        )
        if not ingredients:
            continue
        by_output[output].append(Recipe(
            id=int_field(fields, 0),
            output=output,
            ingredients=ingredients,
            time_seconds=int_field(fields, 9),
            sprite_level=(int_field(fields, 3), int_field(fields, 4)),
        ))
    return dict(by_output)


def used_in(recipes: dict[int, list[Recipe]]) -> dict[int, list[int]]:
    """Ingrediente → itens que o usam (o "Usado para criar" do jogo)."""
    result: dict[int, set[int]] = defaultdict(set)
    for output, options in recipes.items():
        for recipe in options:
            for item, _ in recipe.ingredients:
                result[item].add(output)
    return {item: sorted(outputs) for item, outputs in result.items()}
