"""Exporta o cliente do jogo para um pacote de dados (SQLite + folhas de ícones).

Lê com os mesmos leitores de ``gamedata`` (o único lugar que conhece o formato do cliente).
Os ícones dos itens fabricáveis e dos seus ingredientes vão nas primeiras folhas: a
calculadora de craft quase sempre carrega só uma ou duas.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from ..gamedata import classes as classes_mod
from ..gamedata import items as items_mod
from ..gamedata import recipes as recipes_mod
from ..gamedata.icons import ICON_DIR
from . import DB_NAME, ICON_SIZE, INFO_NAME, PACK_SCHEMA, SHEET_CAPACITY, SHEET_COLUMNS
from .models import PackCounts, PackInfo

SCHEMA_SQL = """
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE items (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, description TEXT NOT NULL, icon TEXT NOT NULL,
    type INTEGER NOT NULL, level INTEGER NOT NULL, quality INTEGER NOT NULL,
    class_mask INTEGER NOT NULL, durability INTEGER NOT NULL, stats TEXT NOT NULL
);
CREATE TABLE recipes (
    id INTEGER NOT NULL, output INTEGER NOT NULL, position INTEGER NOT NULL,
    time_seconds INTEGER NOT NULL, sprite_min INTEGER NOT NULL, sprite_max INTEGER NOT NULL,
    ingredients TEXT NOT NULL
);
CREATE INDEX recipes_output ON recipes(output, position);
CREATE TABLE classes (id INTEGER PRIMARY KEY, name TEXT NOT NULL, lineage INTEGER NOT NULL, min_level INTEGER NOT NULL);
CREATE TABLE icons (name TEXT PRIMARY KEY, sheet INTEGER NOT NULL, x INTEGER NOT NULL, y INTEGER NOT NULL);
"""


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while chunk := handle.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def _icon_order(items: dict[int, items_mod.Item], recipes: dict[int, list[recipes_mod.Recipe]]) -> list[str]:
    """Ícones únicos: primeiro os do craft (produtos e ingredientes), depois o resto."""
    craft_ids: set[int] = set()
    for output, options in recipes.items():
        craft_ids.add(output)
        for recipe in options:
            craft_ids.update(item for item, _ in recipe.ingredients)
    ordered: list[str] = []
    seen: set[str] = set()
    for group in (sorted(craft_ids), sorted(set(items) - craft_ids)):
        for item_id in group:
            item = items.get(item_id)
            if item and item.icon and item.icon.lower() not in seen:
                seen.add(item.icon.lower())
                ordered.append(item.icon)
    return ordered


def _write_sheets(game_dir: Path, icons: list[str], out_dir: Path) -> tuple[dict[str, tuple[int, int, int]], int]:
    from PIL import Image

    positions: dict[str, tuple[int, int, int]] = {}
    sheet: Image.Image | None = None
    sheet_index = -1
    slot = 0

    def flush() -> None:
        if sheet is not None:
            rows = -(-slot // SHEET_COLUMNS)  # última folha: só as linhas usadas
            used = sheet.crop((0, 0, SHEET_COLUMNS * ICON_SIZE, rows * ICON_SIZE))
            used.save(out_dir / f"icons-{sheet_index:02d}.webp", "WEBP", lossless=True, quality=100, method=6)

    for name in icons:
        source = game_dir / ICON_DIR / f"{name}.dds"
        try:
            with Image.open(source) as image:
                icon = image.convert("RGBA")
        except Exception:  # noqa: BLE001 - ícone ausente/corrompido: o item fica sem ícone
            continue
        if icon.size != (ICON_SIZE, ICON_SIZE):
            icon = icon.resize((ICON_SIZE, ICON_SIZE), Image.NEAREST)
        if sheet is None or slot == SHEET_CAPACITY:
            flush()
            sheet_index += 1
            slot = 0
            sheet = Image.new("RGBA", (SHEET_COLUMNS * ICON_SIZE, SHEET_COLUMNS * ICON_SIZE), (0, 0, 0, 0))
        x, y = slot % SHEET_COLUMNS, slot // SHEET_COLUMNS
        sheet.paste(icon, (x * ICON_SIZE, y * ICON_SIZE))
        positions[name] = (sheet_index, x, y)
        slot += 1
    flush()
    return positions, sheet_index + 1


def export(game_dir: Path, out_dir: Path, version: str | None = None, source: str = "") -> PackInfo:
    """Gera o pacote em ``out_dir`` (apagando um pacote anterior lá)."""
    game_dir = Path(game_dir)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in [*out_dir.glob("icons-*.webp"), out_dir / DB_NAME, out_dir / INFO_NAME]:
        old.unlink(missing_ok=True)

    items = items_mod.load(game_dir)
    recipes = recipes_mod.load(game_dir)
    classes = classes_mod.load(game_dir)
    positions, sheets = _write_sheets(game_dir, _icon_order(items, recipes), out_dir)

    db = sqlite3.connect(out_dir / DB_NAME)
    try:
        db.executescript(SCHEMA_SQL)
        db.executemany(
            "INSERT INTO items VALUES (?,?,?,?,?,?,?,?,?,?)",
            [
                (i.id, i.name, i.description, i.icon, i.type, i.level, i.quality,
                 # máscara usa até o bit 61: cabe num INTEGER com sinal do SQLite
                 i.class_mask, i.durability, json.dumps(i.stats, separators=(",", ":")))
                for i in items.values()
            ],
        )
        db.executemany(
            "INSERT INTO recipes VALUES (?,?,?,?,?,?,?)",
            [
                (r.id, output, position, r.time_seconds, r.sprite_level[0], r.sprite_level[1],
                 json.dumps(r.ingredients, separators=(",", ":")))
                for output, options in recipes.items()
                for position, r in enumerate(options)
            ],
        )
        db.executemany("INSERT INTO classes VALUES (?,?,?,?)", [(c.id, c.name, c.lineage, c.min_level) for c in classes])
        db.executemany("INSERT INTO icons VALUES (?,?,?,?)", [(n, s, x, y) for n, (s, x, y) in positions.items()])
        db.execute("INSERT INTO meta VALUES ('schema', ?)", (str(PACK_SCHEMA),))
        db.commit()
        db.execute("VACUUM")
    finally:
        db.close()

    now = datetime.now(UTC)
    info = PackInfo(
        schema=PACK_SCHEMA,
        version=version or now.strftime("%Y.%m.%d"),
        created=now.isoformat(timespec="seconds"),
        source=source,
        counts=PackCounts(
            items=len(items),
            recipes=sum(len(o) for o in recipes.values()),
            craftable=len(recipes),
            icons=len(positions),
            sheets=sheets,
        ),
        files={path.name: _sha256(path) for path in sorted(out_dir.iterdir()) if path.name != INFO_NAME},
    )
    (out_dir / INFO_NAME).write_text(info.model_dump_json(by_alias=True, indent=2), encoding="utf-8")
    return info
