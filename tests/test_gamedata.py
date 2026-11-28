from conftest import BERSERKER, GEMA, RUGIDO, TITA
from gf_suite.gamedata import classes
from gf_suite.gamedata import game_dir as game_dir_mod
from gf_suite.gamedata.repository import GameData
from gf_suite.gamedata.tables import clean_text, read_texts


def test_multiline_text_records(game_dir):
    texts = read_texts(game_dir / "data" / "Translate" / "T_Item.ini")
    assert texts[RUGIDO][0] == "Elmo Rugido Terremoto do Rei da Batalha"
    assert "Segunda linha." in texts[RUGIDO][1]
    assert clean_text(texts[RUGIDO][1]).startswith("Descrição")


def test_items_and_stats(pack_dir):
    data = GameData(pack_dir).snapshot()
    coroa = data.items[17576]
    assert coroa.level == 90 and coroa.quality == 7 and coroa.type == 1
    assert coroa.stats == {"pdef": 700, "mdef": 701, "vit": 24, "int": 42, "wil": 30}
    assert coroa.is_equipment and not data.items[GEMA].is_equipment


def test_class_mask_matches_game_tooltip(pack_dir):
    data = GameData(pack_dir).snapshot()
    names = {c.id: c.name for c in data.classes}
    coroa = data.items[17576]
    assert [names[b] for b in classes.classes_in(coroa.class_mask)] == ["Ronin", "Mestre Dimensional"]
    rugido = data.items[RUGIDO]
    assert [names[b] for b in classes.classes_in(rugido.class_mask)] == ["Cavaleiro da Morte", "Destruidor"]
    assert classes.lineages_of(coroa.class_mask) == {10}


def test_base_class_counts_for_both_lineages():
    lutador = 1 << 1
    assert classes.lineages_of(lutador) == {0, 1}


def test_recipes_and_used_in(pack_dir):
    data = GameData(pack_dir).snapshot()
    recipe = data.recipes[RUGIDO][0]
    assert recipe.ingredients == ((TITA, 1), (BERSERKER, 1), (GEMA, 75))
    assert data.used_in[BERSERKER] == sorted([RUGIDO, TITA])


def test_game_dir_check(game_dir, tmp_path):
    assert game_dir_mod.is_game_dir(game_dir)
    assert not game_dir_mod.is_game_dir(tmp_path / "nada")
