"""Lê um pacote de dados para as estruturas de ``gamedata`` (as ferramentas não notam a diferença)."""

from __future__ import annotations

import base64
import json
import sqlite3
import threading
from pathlib import Path

from ..gamedata import classes as classes_mod
from ..gamedata.items import Item
from ..gamedata.recipes import Recipe
from . import DB_NAME, INFO_NAME
from .models import PackInfo


def read_info(pack_dir: Path) -> PackInfo:
    return PackInfo.model_validate_json((Path(pack_dir) / INFO_NAME).read_text(encoding="utf-8"))


def load_tables(pack_dir: Path) -> tuple[dict[int, Item], dict[int, list[Recipe]], list[classes_mod.GameClass]]:
    db = sqlite3.connect(f"file:{Path(pack_dir) / DB_NAME}?mode=ro", uri=True)
    try:
        items = {
            row[0]: Item(
                id=row[0], name=row[1], description=row[2], icon=row[3], type=row[4], level=row[5],
                quality=row[6], class_mask=row[7], durability=row[8], stats=json.loads(row[9]),
            )
            for row in db.execute("SELECT id, name, description, icon, type, level, quality, class_mask, durability, stats FROM items")
        }
        recipes: dict[int, list[Recipe]] = {}
        query = "SELECT id, output, time_seconds, sprite_min, sprite_max, ingredients FROM recipes ORDER BY output, position"
        for recipe_id, output, seconds, low, high, ingredients in db.execute(query):
            recipes.setdefault(output, []).append(
                Recipe(recipe_id, output, tuple((int(i), int(q)) for i, q in json.loads(ingredients)), seconds, (low, high))
            )
        classes = [
            classes_mod.GameClass(*row) for row in db.execute("SELECT id, name, lineage, min_level FROM classes ORDER BY id")
        ]
    finally:
        db.close()
    return items, recipes, classes


class IconSheets:
    """Posição de cada ícone e as folhas como data URL (carregadas sob demanda, uma vez)."""

    def __init__(self, pack_dir: Path) -> None:
        self._dir = Path(pack_dir)
        self._lock = threading.Lock()
        self._sheets: dict[int, str] = {}
        db = sqlite3.connect(f"file:{self._dir / DB_NAME}?mode=ro", uri=True)
        try:
            self._positions = {
                name.lower(): (sheet, x, y) for name, sheet, x, y in db.execute("SELECT name, sheet, x, y FROM icons")
            }
        finally:
            db.close()

    def position(self, icon: str) -> tuple[int, int, int] | None:
        return self._positions.get(icon.lower()) if icon else None

    def sheet(self, index: int) -> str | None:
        with self._lock:
            if index in self._sheets:
                return self._sheets[index]
        path = self._dir / f"icons-{int(index):02d}.webp"
        try:
            data = path.read_bytes()
        except OSError:
            return None
        url = "data:image/webp;base64," + base64.b64encode(data).decode("ascii")
        with self._lock:
            self._sheets[index] = url
        return url
