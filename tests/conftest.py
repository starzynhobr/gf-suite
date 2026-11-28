"""Cliente de jogo falso, pequeno, com o mesmo formato dos arquivos reais."""

from __future__ import annotations

from pathlib import Path

import pytest


def _row(values: dict[int, object], width: int = 93) -> str:
    fields = [""] * width
    for index, value in values.items():
        fields[index] = str(value)
    return "|".join(fields) + "|"


def _item(item_id: int, icon: str, type_: int, level: int, quality: int, mask: str = "", **stats) -> str:
    cols = {0: item_id, 1: icon, 10: type_, 16: level, 23: mask, 24: quality, 80: 130 if type_ <= 5 else ""}
    stat_cols = {"str": 31, "vit": 32, "int": 33, "wil": 34, "agi": 35, "pdef": 42, "mdef": 44}
    for key, value in stats.items():
        cols[stat_cols[key]] = value
    return _row(cols)


def _recipe(recipe_id: int, output: int, *ingredients: tuple[int, int]) -> str:
    cols: dict[int, object] = {0: recipe_id, 2: 3, 3: 76, 4: 85, 9: 60, 10: output}
    for (item, qty), (item_col, qty_col) in zip(ingredients, ((12, 14), (15, 17), (18, 20)), strict=False):
        cols[item_col] = item
        cols[qty_col] = qty
    return _row(cols, 40)


# Cadeia do exemplo do Discord: Rugido(red) = Titã(roxo) + Berserker(amarelo) + 75 Gema
RUGIDO, TITA, BERSERKER, FOGO = 17596, 26658, 25623, 39727
GEMA, ELECTRO, ESSENCIA, PODER = 17712, 26326, 39238, 39261


@pytest.fixture
def game_dir(tmp_path: Path) -> Path:
    db = tmp_path / "data" / "db"
    tr = tmp_path / "data" / "Translate"
    icons = tmp_path / "UI" / "itemicon"
    for folder in (db, tr, icons):
        folder.mkdir(parents=True)
    items = [
        _item(RUGIDO, "A10949", 1, 90, 7, "10100000000", str=37, vit=31, pdef=830),
        _item(TITA, "A10445", 1, 90, 6, "10100000000"),
        _item(BERSERKER, "A10402", 1, 90, 5, "10100000000"),
        _item(FOGO, "A10346", 1, 90, 4, "10100000000"),
        _item(17576, "A10979", 1, 90, 7, "1400000000000000", vit=24, int=42, wil=30, pdef=700, mdef=701),
        _item(GEMA, "I01917", 23, 0, 7),
        _item(ELECTRO, "I01382", 23, 0, 6),
        _item(ESSENCIA, "I00690", 23, 0, 2),
        _item(PODER, "I00738", 23, 0, 4),
    ]
    (db / "C_Item.ini").write_bytes(("|V.16|93|\r\n" + "\r\n".join(items) + "\r\n").encode("cp950"))
    recipes = [
        _recipe(1, RUGIDO, (TITA, 1), (BERSERKER, 1), (GEMA, 75)),
        _recipe(2, TITA, (BERSERKER, 1), (FOGO, 1), (ELECTRO, 75)),
        _recipe(3, BERSERKER, (FOGO, 1), (ESSENCIA, 10)),
        _recipe(4, FOGO, (ESSENCIA, 7), (PODER, 27)),
    ]
    (db / "C_ElfCombine.ini").write_bytes(("|V.3|40|\r\n" + "\r\n".join(recipes) + "\r\n").encode("cp950"))
    names = {
        RUGIDO: "Elmo Rugido Terremoto do Rei da Batalha", TITA: "Capacete Titã Furioso",
        BERSERKER: "Elmo de Berserker Orgulhoso", FOGO: "Elmo Fogo Fanático",
        17576: "Coroa da Dança Selvagem do Mestre Dimensional", GEMA: "Gema de Fogo Suja",
        ELECTRO: "Electro Líquido", ESSENCIA: "Essência Divina", PODER: "Poder da Paraíso Profundo",
    }
    text = "".join(f"{i}|{n}|$7$Descrição de {n}.\r\nSegunda linha.|\r\n" for i, n in names.items())
    (tr / "T_Item.ini").write_bytes(text.encode("cp1252"))
    rows = {1: ["Novato"] * 12, 6: ["Lutador", "Lutador", "Caçador", "Caçador", "Acólito", "Acólito", "Bruxo", "Bruxo",
                                     "Maquinista Aprendiz", "Maquinista Aprendiz", "Viajante", "Viajante"]}
    rows[86] = ["Cavaleiro da Morte", "Cavaleiro Real", "Mercenário", "Ninja", "Arcanjo", "Xama", "Arcano",
                "Emissário dos Mortos", "Megatron", "Galvatron", "Ronin", "Oráculo"]
    rows[91] = ["Destruidor", "Cavaleiro Sagrado", "Predador", "Shinobi", "Santo", "Druida", "Bruxo", "Shinigami",
                "Ômega", "Titã Celeste", "Mestre Dimensional", "Cronos"]
    (tr / "T_Class.ini").write_bytes("".join(f"{r}|{'|'.join(v)}|\r\n" for r, v in rows.items()).encode("cp1252"))
    # Um ícone "DDS" (PNG com extensão .dds: o Pillow detecta pelo conteúdo)
    from PIL import Image

    Image.new("RGBA", (32, 32), (255, 0, 0, 255)).save(icons / "A10949.dds", "PNG")
    (tmp_path / "Launcher.ini").write_text("[Config]\nLanguage=pt\n", encoding="utf-8")
    return tmp_path


@pytest.fixture
def pack_dir(game_dir: Path, tmp_path_factory) -> Path:
    from gf_suite.datapack.exporter import export

    out = tmp_path_factory.mktemp("pack")
    export(game_dir, out, version="2026.11.28", source="teste")
    return out


@pytest.fixture(autouse=True)
def isolated_data(tmp_path_factory, monkeypatch):
    monkeypatch.setenv("GF_SUITE_DATA", str(tmp_path_factory.mktemp("data")))
    monkeypatch.setenv("GF_SUITE_CACHE", str(tmp_path_factory.mktemp("cache")))
