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

FALLBACK_LANGUAGES = ("pt-BR", "en-US")


def read_info(pack_dir: Path) -> PackInfo:
    return PackInfo.model_validate_json((Path(pack_dir) / INFO_NAME).read_text(encoding="utf-8"))


def _connect(pack_dir: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"file:{Path(pack_dir) / DB_NAME}?mode=ro", uri=True)


def _language_order(db: sqlite3.Connection, language: str) -> list[str]:
    """Pedido → pt-BR → en-US → qualquer outro do pacote (o primeiro que tiver o texto vence)."""
    available = [row[0] for row in db.execute("SELECT DISTINCT lang FROM item_texts")]
    order = [language, *FALLBACK_LANGUAGES, *sorted(available)]
    return [lang for i, lang in enumerate(order) if lang in available and lang not in order[:i]]


def _texts(db: sqlite3.Connection, table: str, columns: str, order: list[str]) -> dict[int, tuple]:
    result: dict[int, tuple] = {}
    for lang in reversed(order):  # o mais preferido por último sobrescreve
        for row in db.execute(f"SELECT id, {columns} FROM {table} WHERE lang = ?", (lang,)):  # noqa: S608 - nomes fixos
            result[row[0]] = row[1:]
    return result


def load_tables(pack_dir: Path, language: str = "pt-BR") -> tuple[dict[int, Item], dict[int, list[Recipe]], list[classes_mod.GameClass]]:
    db = _connect(pack_dir)
    try:
        order = _language_order(db, language)
        item_texts = _texts(db, "item_texts", "name, description", order)
        class_texts = _texts(db, "class_texts", "name", order)
        items = {}
        for item_id, icon, type_, level, quality, mask, durability, stats in db.execute(
            "SELECT id, icon, type, level, quality, class_mask, durability, stats FROM items"
        ):
            name, description = item_texts.get(item_id, ("", ""))
            items[item_id] = Item(
                id=item_id, name=name, description=description, icon=icon, type=type_, level=level,
                quality=quality, class_mask=mask, durability=durability, stats=json.loads(stats),
            )
        recipes: dict[int, list[Recipe]] = {}
        query = "SELECT id, output, time_seconds, sprite_min, sprite_max, ingredients FROM recipes ORDER BY output, position"
        for recipe_id, output, seconds, low, high, ingredients in db.execute(query):
            recipes.setdefault(output, []).append(
                Recipe(recipe_id, output, tuple((int(i), int(q)) for i, q in json.loads(ingredients)), seconds, (low, high))
            )
        classes = [
            classes_mod.GameClass(class_id, (class_texts.get(class_id) or (f"#{class_id}",))[0], lineage, min_level)
            for class_id, lineage, min_level in db.execute("SELECT id, lineage, min_level FROM classes ORDER BY id")
        ]
    finally:
        db.close()
    return items, recipes, classes


class IconSheets:
    """Posição de cada ícone e as folhas (arquivo local ou data URL)."""

    def __init__(self, pack_dir: Path) -> None:
        self._dir = Path(pack_dir)
        self._lock = threading.Lock()
        self._inline: dict[int, str] = {}
        db = _connect(self._dir)
        try:
            self._positions = {
                name.lower(): (sheet, x, y) for name, sheet, x, y in db.execute("SELECT name, sheet, x, y FROM icons")
            }
        finally:
            db.close()

    def position(self, icon: str) -> tuple[int, int, int] | None:
        return self._positions.get(icon.lower()) if icon else None

    def path(self, index: int) -> Path | None:
        path = self._dir / f"icons-{int(index):02d}.webp"
        return path if path.is_file() else None

    def sheet(self, index: int, inline: bool = False) -> str | None:
        """URL da folha. Na janela do app (página em file://) o navegador lê o arquivo direto do
        disco: nada passa pela ponte. ``inline`` (data URL) é para páginas servidas por http (dev)."""
        path = self.path(index)
        if path is None:
            return None
        if not inline:
            return path.as_uri()
        with self._lock:
            if index in self._inline:
                return self._inline[index]
        url = "data:image/webp;base64," + base64.b64encode(path.read_bytes()).decode("ascii")
        with self._lock:
            self._inline[index] = url
        return url
