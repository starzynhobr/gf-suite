"""Classes do jogo e a máscara de classes dos itens.

Coluna 23 do ``C_Item.ini``: máscara em hexadecimal, um bit por classe. O número do bit é
a linha da classe no ``C_Classes.ini`` (0 = Novato … 61 = Cronos). Conferido no jogo: o
item 17576 tem os bits 58 e 60 e o tooltip mostra "Ronin / Mestre Dimensional".

Os nomes vêm do ``T_Class.ini`` (no idioma do cliente): cada linha é um nível e cada
coluna uma das 12 linhagens. ``CLASS_TABLE`` diz, para cada classe, de que nível e coluna
tirar o nome e a que linhagem ela pertence.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .tables import TRANSLATE_DIR, read_texts

# classe → (linha do T_Class.ini, coluna, linhagem 0..11; -1 = Novato)
CLASS_TABLE: dict[int, tuple[int, int, int]] = {
    0: (1, 0, -1),
    1: (6, 0, 0), 2: (16, 0, 0), 3: (31, 0, 0), 4: (31, 1, 1),
    5: (6, 2, 2), 6: (16, 2, 2), 7: (31, 2, 2), 8: (31, 3, 3),
    9: (6, 4, 4), 10: (16, 4, 4), 11: (31, 4, 4), 12: (31, 5, 5),
    13: (6, 6, 6), 14: (16, 6, 6), 15: (31, 6, 6), 16: (31, 7, 7),
    **{17 + i: (66, i, i) for i in range(8)},
    25: (6, 8, 8), 26: (16, 8, 8), 27: (31, 8, 8), 28: (31, 9, 9),
    29: (66, 8, 8), 30: (66, 9, 9),
    **{32 + i: (86, i, i) for i in range(8)},
    **{40 + i: (91, i, i) for i in range(8)},
    48: (86, 8, 8), 49: (86, 9, 9), 50: (91, 8, 8), 51: (91, 9, 9),
    52: (6, 10, 10), 53: (16, 10, 10), 54: (31, 10, 10), 55: (31, 11, 11),
    56: (66, 10, 10), 57: (66, 11, 11), 58: (86, 10, 10), 59: (86, 11, 11),
    60: (91, 10, 10), 61: (91, 11, 11),
}
# Linhagens que dividem a classe base (Lutador → Berserker / Paladino…): a base conta para as duas.
SHARED_BASE = {1: 0, 2: 0, 5: 2, 6: 2, 9: 4, 10: 4, 13: 6, 14: 6, 25: 8, 26: 8, 52: 10, 53: 10}
LINEAGES = 12
FINAL_TIER_ROW = 91


@dataclass(frozen=True)
class GameClass:
    id: int
    name: str
    lineage: int
    min_level: int


def load(game_dir: Path) -> list[GameClass]:
    texts = read_texts(game_dir / TRANSLATE_DIR / "T_Class.ini")
    result = []
    for class_id, (row, column, lineage) in CLASS_TABLE.items():
        fields = texts.get(row, [])
        name = fields[column].strip() if column < len(fields) else ""
        result.append(GameClass(class_id, name or f"#{class_id}", lineage, row))
    return result


def parse_mask(value: str) -> int:
    try:
        return int(value.strip(), 16) if value.strip() else 0
    except ValueError:
        return 0


def classes_in(mask: int) -> list[int]:
    return [bit for bit in CLASS_TABLE if mask >> bit & 1]


def lineages_of(mask: int) -> set[int]:
    """Linhagens que podem usar o item (as duas de uma base compartilhada contam)."""
    result: set[int] = set()
    for bit in classes_in(mask):
        lineage = CLASS_TABLE[bit][2]
        if lineage < 0:
            continue
        result.add(lineage)
        if bit in SHARED_BASE:
            result.add(lineage + 1)
    return result


def lineage_names(classes: list[GameClass]) -> list[dict]:
    """Uma entrada por linhagem, com o nome da classe final (nível 91) e a evolução."""
    rows = []
    for lineage in range(LINEAGES):
        members = sorted((c for c in classes if c.lineage == lineage), key=lambda c: c.min_level)
        final = next((c for c in members if c.min_level == FINAL_TIER_ROW), members[-1] if members else None)
        rows.append({
            "id": lineage,
            "name": final.name if final else f"#{lineage}",
            "path": [c.name for c in members],
        })
    return rows
