"""Exporta o cliente do jogo para um pacote de dados (SQLite + folhas de ícones).

Lê com os mesmos leitores de ``gamedata`` (o único lugar que conhece o formato do cliente).
Os ícones dos itens fabricáveis e dos seus ingredientes vão nas primeiras folhas: a
calculadora de craft quase sempre carrega só uma ou duas.

Textos por idioma: o launcher troca ``data/Translate`` inteiro ao mudar de idioma. Então
``export`` grava os dados fixos + os textos do idioma atual do cliente, e ``add_language``
acrescenta outro idioma depois (troque no launcher, atualize e rode de novo).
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
from ..gamedata.game_dir import client_language
from ..gamedata.icons import ICON_DIR
from ..gamedata.tables import clean_text
from . import DB_NAME, ICON_SIZE, INFO_NAME, PACK_SCHEMA, SHEET_CAPACITY, SHEET_COLUMNS
from .loader import read_info
from .models import PackCounts, PackInfo

SCHEMA_SQL = """
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE items (
    id INTEGER PRIMARY KEY, icon TEXT NOT NULL,
    type INTEGER NOT NULL, level INTEGER NOT NULL, quality INTEGER NOT NULL,
    class_mask INTEGER NOT NULL, durability INTEGER NOT NULL, stats TEXT NOT NULL
);
CREATE TABLE recipes (
    id INTEGER NOT NULL, output INTEGER NOT NULL, position INTEGER NOT NULL,
    time_seconds INTEGER NOT NULL, sprite_min INTEGER NOT NULL, sprite_max INTEGER NOT NULL,
    ingredients TEXT NOT NULL
);
CREATE INDEX recipes_output ON recipes(output, position);
CREATE TABLE classes (id INTEGER PRIMARY KEY, lineage INTEGER NOT NULL, min_level INTEGER NOT NULL);
CREATE TABLE item_texts (lang TEXT NOT NULL, id INTEGER NOT NULL, name TEXT NOT NULL, description TEXT NOT NULL, PRIMARY KEY (lang, id));
CREATE TABLE class_texts (lang TEXT NOT NULL, id INTEGER NOT NULL, name TEXT NOT NULL, PRIMARY KEY (lang, id));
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


# ---- textos por idioma --------------------------------------------------------------

def resolve_language(game_dir: Path, lang: str | None) -> str:
    """``auto`` (ou nada) = o idioma configurado no launcher do cliente."""
    if lang and lang != "auto":
        return lang
    detected = client_language(game_dir)
    if detected is None:
        raise ValueError("idioma do cliente não identificado (Launcher.ini); informe --lang")
    return detected


def _client_texts(game_dir: Path) -> tuple[dict[int, tuple[str, str]], dict[int, str]]:
    raw = items_mod.load_names(game_dir)
    items = {
        item_id: (clean_text(fields[0]) if fields else "", clean_text(fields[1]) if len(fields) > 1 else "")
        for item_id, fields in raw.items()
    }
    classes = {c.id: c.name for c in classes_mod.load(game_dir)}
    return items, classes


def _write_texts(db: sqlite3.Connection, lang: str, items: dict[int, tuple[str, str]], classes: dict[int, str]) -> None:
    db.execute("DELETE FROM item_texts WHERE lang = ?", (lang,))
    db.execute("DELETE FROM class_texts WHERE lang = ?", (lang,))
    db.executemany("INSERT INTO item_texts VALUES (?,?,?,?)", [(lang, i, n, d) for i, (n, d) in items.items() if n])
    db.executemany("INSERT INTO class_texts VALUES (?,?,?)", [(lang, i, n) for i, n in classes.items()])


def _languages(db: sqlite3.Connection) -> list[str]:
    return [row[0] for row in db.execute("SELECT DISTINCT lang FROM item_texts ORDER BY lang")]


def next_version(current: str | None, today: str | None = None) -> str:
    """Data de hoje; se já for a versão atual, acrescenta .1, .2… (o pacote precisa ficar 'mais novo')."""
    today = today or datetime.now(UTC).strftime("%Y.%m.%d")
    if not current or not current.startswith(today):
        return today
    parts = current.split(".")
    return f"{today}.{int(parts[3]) + 1 if len(parts) > 3 else 1}"


def _write_info(out_dir: Path, version: str, source: str, counts: PackCounts, languages: list[str]) -> PackInfo:
    info = PackInfo(
        schema=PACK_SCHEMA,
        version=version,
        created=datetime.now(UTC).isoformat(timespec="seconds"),
        source=source,
        languages=languages,
        counts=counts,
        files={path.name: _sha256(path) for path in sorted(out_dir.iterdir()) if path.is_file() and path.name != INFO_NAME},
    )
    (out_dir / INFO_NAME).write_text(info.model_dump_json(by_alias=True, indent=2), encoding="utf-8")
    return info


def add_language(game_dir: Path, pack_dir: Path, lang: str | None = None) -> PackInfo:
    """Acrescenta (ou atualiza) os textos de um idioma num pacote existente."""
    game_dir, pack_dir = Path(game_dir), Path(pack_dir)
    lang = resolve_language(game_dir, lang)
    current = read_info(pack_dir)
    items, classes = _client_texts(game_dir)
    db = sqlite3.connect(pack_dir / DB_NAME)
    try:
        known = {row[0] for row in db.execute("SELECT id FROM items")}
        _write_texts(db, lang, {i: t for i, t in items.items() if i in known}, classes)
        db.commit()
        db.execute("VACUUM")
        languages = _languages(db)
    finally:
        db.close()
    return _write_info(pack_dir, next_version(current.version), current.source, current.counts, languages)


# ---- pacote completo ----------------------------------------------------------------

def export(game_dir: Path, out_dir: Path, version: str | None = None, source: str = "", lang: str | None = None) -> PackInfo:
    """Gera o pacote em ``out_dir`` (apagando um pacote anterior lá) com os textos do idioma do cliente."""
    game_dir = Path(game_dir)
    out_dir = Path(out_dir)
    lang = resolve_language(game_dir, lang)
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
            "INSERT INTO items VALUES (?,?,?,?,?,?,?,?)",
            [
                # máscara usa até o bit 61: cabe num INTEGER com sinal do SQLite
                (i.id, i.icon, i.type, i.level, i.quality, i.class_mask, i.durability, json.dumps(i.stats, separators=(",", ":")))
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
        db.executemany("INSERT INTO classes VALUES (?,?,?)", [(c.id, c.lineage, c.min_level) for c in classes])
        _write_texts(db, lang, {i.id: (i.name, i.description) for i in items.values()}, {c.id: c.name for c in classes})
        db.executemany("INSERT INTO icons VALUES (?,?,?,?)", [(n, s, x, y) for n, (s, x, y) in positions.items()])
        db.execute("INSERT INTO meta VALUES ('schema', ?)", (str(PACK_SCHEMA),))
        db.commit()
        db.execute("VACUUM")
    finally:
        db.close()

    counts = PackCounts(
        items=len(items),
        recipes=sum(len(o) for o in recipes.values()),
        craftable=len(recipes),
        icons=len(positions),
        sheets=sheets,
    )
    return _write_info(out_dir, version or next_version(None), source, counts, [lang])
