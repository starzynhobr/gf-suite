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
