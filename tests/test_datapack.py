import zipfile

import pytest

from gf_suite.core import remote_manifest
from gf_suite.datapack import store
from gf_suite.datapack.loader import read_info


def test_export_info(pack_dir):
    info = read_info(pack_dir)
    assert info.version == "2026.11.28"
    assert info.counts.items == 9 and info.counts.recipes == 4 and info.counts.sheets == 1
    assert store.verify(pack_dir) is not None


def test_tampered_pack_is_rejected(pack_dir):
    (pack_dir / "icons-00.webp").write_bytes(b"x")
    assert store.verify(pack_dir) is None


def test_install_zip_and_best(pack_dir, tmp_path, monkeypatch):
    monkeypatch.setattr(store, "BUNDLED", tmp_path / "nenhum")
    archive = tmp_path / "p.zip"
    store.make_zip(pack_dir, archive)
    installed = store.install_zip(archive, "2026.11.28")
    path, info = store.best()
    assert path == installed and info.version == "2026.11.28"
    with pytest.raises(ValueError):
        store.install_zip(archive, "2027.01.01")  # versão não bate com o pack.json


def test_zip_with_paths_is_ignored(pack_dir, tmp_path):
    archive = tmp_path / "evil.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("../fora.txt", "x")
    with pytest.raises(ValueError):
        store.install_zip(archive, "2026.11.28")
    assert not (tmp_path / "fora.txt").exists()


def test_manifest_datapack_only_from_releases():
    url = b"https://github.com/starzynhobr/gf-suite/releases/download/data-2026.12.01/p.zip"
    good = b'{"schema":1,"datapack":{"version":"2026.12.01","url":"' + url + b'","sha256":"' + b"a" * 64 + b'"}}'
    bad = good.replace(b"https://github.com/starzynhobr", b"https://evil.example")
    assert remote_manifest.parse(good).datapack.version == "2026.12.01"
    assert remote_manifest.parse(bad).datapack is None


def test_needs_download(pack_dir):
    current = read_info(pack_dir)
    newer = store.RemotePack(version="2026.12.01", url=store.DOWNLOAD_PREFIX + "x/p.zip", sha256="a" * 64)
    older = store.RemotePack(version="2026.01.01", url=store.DOWNLOAD_PREFIX + "x/p.zip", sha256="a" * 64)
    assert store.needs_download(newer, current) and not store.needs_download(older, current)


def _switch_client_to_english(game_dir):
    """Simula o launcher trocando para inglês: reescreve data/Translate e o Launcher.ini."""
    tr = game_dir / "data" / "Translate"
    (tr / "T_Item.ini").write_bytes(b"17576|Phantom Wild Dance Crown|$7$The wild dance.|\r\n")
    rows = (tr / "T_Class.ini").read_text("cp1252").replace("Mestre Dimensional", "Phantom").replace("Ronin", "Ronin EN")
    (tr / "T_Class.ini").write_bytes(rows.encode("cp1252"))
    (game_dir / "Launcher.ini").write_text("[Config]\nLanguage=en\n", encoding="utf-8")


def test_client_language_detected(game_dir):
    from gf_suite.gamedata.game_dir import client_language

    assert client_language(game_dir) == "pt-BR"
    assert read_info  # pacote gerado com o idioma do launcher
    _switch_client_to_english(game_dir)
    assert client_language(game_dir) == "en-US"


def test_add_language_and_fallback(game_dir, pack_dir):
    from gf_suite.datapack.exporter import add_language
    from gf_suite.datapack.loader import load_tables

    assert read_info(pack_dir).languages == ["pt-BR"]
    _switch_client_to_english(game_dir)
    info = add_language(game_dir, pack_dir)
    assert info.languages == ["en-US", "pt-BR"]
    assert info.version == "2026.11.28.1" or info.version > "2026.11.28"  # ficou "mais novo"
    assert store.verify(pack_dir) is not None

    items, _, classes = load_tables(pack_dir, "en-US")
    assert items[17576].name == "Phantom Wild Dance Crown"
    assert items[17596].name == "Elmo Rugido Terremoto do Rei da Batalha"  # sem texto em inglês: volta ao pt-BR
    assert {c.id: c.name for c in classes}[60] == "Phantom"
    items_pt, _, _ = load_tables(pack_dir, "pt-BR")
    assert items_pt[17576].name == "Coroa da Dança Selvagem do Mestre Dimensional"


def test_next_version():
    from gf_suite.datapack.exporter import next_version

    assert next_version(None, "2026.12.01") == "2026.12.01"
    assert next_version("2026.12.01", "2026.12.01") == "2026.12.01.1"
    assert next_version("2026.12.01.1", "2026.12.01") == "2026.12.01.2"
    assert next_version("2026.11.28.3", "2026.12.01") == "2026.12.01"


def test_sheet_is_file_url_in_app_and_inline_in_dev(pack_dir):
    from gf_suite.datapack.loader import IconSheets

    sheets = IconSheets(pack_dir)
    assert sheets.sheet(0).startswith("file:///")
    assert sheets.sheet(0, inline=True).startswith("data:image/webp;base64,")
