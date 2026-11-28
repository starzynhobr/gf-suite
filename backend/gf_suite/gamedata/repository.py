"""``GameData``: fachada única dos dados do jogo, compartilhada por todas as ferramentas.

Lê do pacote de dados (``datapack``), não do cliente instalado: a suíte funciona sem o
jogo. Carrega sob demanda e troca de pacote sem reiniciar quando chega um mais novo.
Ferramentas nunca abrem o SQLite diretamente: pedem aqui.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass
from pathlib import Path

from ..datapack.loader import IconSheets, load_tables, read_info
from ..datapack.models import PackInfo
from . import classes as classes_mod
from . import items as items_mod
from . import recipes as recipes_mod


class GameDataError(Exception):
    pass


@dataclass(frozen=True)
class Snapshot:
    items: dict[int, items_mod.Item]
    recipes: dict[int, list[recipes_mod.Recipe]]
    used_in: dict[int, list[int]]
    classes: list[classes_mod.GameClass]
    lineages: list[dict]


class GameData:
    def __init__(self, pack_dir: Path | None, language: str = "pt-BR") -> None:
        self._lock = threading.Lock()
        self._pack_dir = pack_dir
        self._language = language
        self._snapshot: Snapshot | None = None
        self._icons: IconSheets | None = None
        self._info: PackInfo | None = None

    @property
    def pack_dir(self) -> Path | None:
        return self._pack_dir

    def set_pack(self, pack_dir: Path | None) -> None:
        with self._lock:
            self._pack_dir = pack_dir
            self._snapshot = None
            self._icons = None
            self._info = None

    def set_language(self, language: str) -> None:
        """Nomes, descrições e classes no idioma da interface (com volta para pt-BR)."""
        with self._lock:
            if language != self._language:
                self._language = language
                self._snapshot = None

    def info(self) -> PackInfo | None:
        with self._lock:
            if self._info is None and self._pack_dir is not None:
                self._info = read_info(self._pack_dir)
            return self._info

    def snapshot(self) -> Snapshot:
        with self._lock:
            if self._pack_dir is None:
                raise GameDataError("datapack_missing")
            if self._snapshot is None:
                items, recipes, classes = load_tables(self._pack_dir, self._language)
                self._snapshot = Snapshot(
                    items=items,
                    recipes=recipes,
                    used_in=recipes_mod.used_in(recipes),
                    classes=classes,
                    lineages=classes_mod.lineage_names(classes),
                )
            return self._snapshot

    def icons(self) -> IconSheets:
        with self._lock:
            if self._pack_dir is None:
                raise GameDataError("datapack_missing")
            if self._icons is None:
                self._icons = IconSheets(self._pack_dir)
            return self._icons

    def status(self) -> dict:
        info = self.info() if self._pack_dir is not None else None
        if info is None:
            return {"ready": False, "version": None}
        return {"ready": True, "version": info.version, "source": info.source, "languages": info.languages, **info.counts.model_dump()}
