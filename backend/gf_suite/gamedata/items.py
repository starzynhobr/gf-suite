"""Itens: ``C_Item.ini`` (+ ``C_ItemMall.ini``) com nomes de ``T_Item.ini`` / ``T_ItemMall.ini``.

Colunas conferidas com o tooltip do jogo (item 17576, Coroa da Dança Selvagem):
nível 90, VIT 24, INT 42, VON 30, Def. Física 700, Def. Mágica 701, durabilidade 104.
As colunas de ataque das armas ainda não foram confirmadas e ficam de fora.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .classes import parse_mask
from .tables import DB_DIR, TRANSLATE_DIR, clean_text, int_field, read_db, read_texts


class Col:
    ID = 0
    ICON = 1
    TYPE = 10
    LEVEL = 16
    CLASS_MASK = 23
    QUALITY = 24
    STR = 31
    VIT = 32
    INT = 33
    WIL = 34
    AGI = 35
    PDEF = 42
    MDEF = 44
    DURABILITY = 80
    AUCTION = 88


STAT_COLUMNS = {
    "pdef": Col.PDEF, "mdef": Col.MDEF,
    "str": Col.STR, "vit": Col.VIT, "int": Col.INT, "wil": Col.WIL, "agi": Col.AGI,
}

# Tipos de equipamento (coluna 10); o resto (materiais, consumíveis…) não entra no filtro de partes.
EQUIP_TYPES = frozenset({1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 54, 55, 56, 59, 60})


@dataclass(frozen=True)
class Item:
    id: int
    name: str
    description: str
    icon: str
    type: int
    level: int
    quality: int
    class_mask: int
    durability: int
    stats: dict[str, int] = field(default_factory=dict)

    @property
    def is_equipment(self) -> bool:
        return self.type in EQUIP_TYPES


def load_names(game_dir: Path) -> dict[int, list[str]]:
    names: dict[int, list[str]] = {}
    for file_name in ("T_ItemMall.ini", "T_Item.ini"):  # T_Item por último: vale sobre o Mall
        path = game_dir / TRANSLATE_DIR / file_name
        if path.is_file():
            names.update(read_texts(path))
    return names


def load(game_dir: Path) -> dict[int, Item]:
    names = load_names(game_dir)
    items: dict[int, Item] = {}
    for file_name in ("C_ItemMall.ini", "C_Item.ini"):
        path = game_dir / DB_DIR / file_name
        if not path.is_file():
            continue
        for fields in read_db(path):
            item_id = int(fields[Col.ID])
            text = names.get(item_id, [])
            stats = {key: v for key, column in STAT_COLUMNS.items() if (v := int_field(fields, column))}
            items[item_id] = Item(
                id=item_id,
                name=clean_text(text[0]) if text else "",
                description=clean_text(text[1]) if len(text) > 1 else "",
                icon=fields[Col.ICON].strip() if len(fields) > Col.ICON else "",
                type=int_field(fields, Col.TYPE),
                level=int_field(fields, Col.LEVEL),
                quality=int_field(fields, Col.QUALITY),
                class_mask=parse_mask(fields[Col.CLASS_MASK]) if len(fields) > Col.CLASS_MASK else 0,
                durability=int_field(fields, Col.DURABILITY),
                stats=stats,
            )
    return items
