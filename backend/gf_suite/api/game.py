"""Dados do jogo compartilhados por todas as ferramentas: pacote, itens, ícones e filtros."""

from __future__ import annotations

from collections import Counter

from ..gamedata.classes import classes_in
from ..gamedata.items import Item
from ..services import Services

MAX_BATCH = 400


class GameApi:
    def __init__(self, services: Services) -> None:
        self._s = services

    def methods(self) -> dict:
        return {
            "status": self.status,
            "sheet": self.sheet,
            "meta": self.meta,
            "items": self.items,
            "icons": self.icons,
            "search": self.search,
        }

    # ---- pacote de dados ---------------------------------------------------------------
    def status(self) -> dict:
        return self._s.game.status()

    # ---- metadados para filtros ---------------------------------------------------------
    def meta(self) -> dict:
        data = self._s.game.snapshot()
        types: Counter[int] = Counter()
        qualities: Counter[int] = Counter()
        levels = []
        for item_id in data.recipes:
            item = data.items.get(item_id)
            if item is None or not item.is_equipment:
                continue
            types[item.type] += 1
            qualities[item.quality] += 1
            levels.append(item.level)
        return {
            "lineages": data.lineages,
            "types": [{"id": t, "count": n} for t, n in sorted(types.items())],
            "qualities": [{"id": q, "count": n} for q, n in sorted(qualities.items(), reverse=True)],
            "level_range": [min(levels, default=0), max(levels, default=0)],
        }

    # ---- itens ----------------------------------------------------------------------
    def _detail(self, item: Item, data) -> dict:
        class_names = {c.id: c.name for c in data.classes}
        return {
            "id": item.id,
            "name": item.name or f"#{item.id}",
            "desc": item.description,
            "q": item.quality,
            "lvl": item.level,
            "type": item.type,
            "classes": [class_names[c] for c in classes_in(item.class_mask) if c in class_names],
            "stats": item.stats,
            "dur": item.durability,
            "recipes": len(data.recipes.get(item.id, [])),
            "used_in": len(data.used_in.get(item.id, [])),
        }

    def items(self, ids: list) -> dict:
        data = self._s.game.snapshot()
        result = {}
        for raw in (ids or [])[:MAX_BATCH]:
            try:
                item = data.items.get(int(raw))
            except (TypeError, ValueError):
                continue
            if item is not None:
                result[str(item.id)] = self._detail(item, data)
        return result

    def icons(self, ids: list) -> dict:
        """ID do item → [folha, coluna, linha] do ícone nas folhas do pacote (ou None)."""
        data = self._s.game.snapshot()
        sheets = self._s.game.icons()
        result = {}
        for raw in (ids or [])[:MAX_BATCH]:
            try:
                item = data.items.get(int(raw))
            except (TypeError, ValueError):
                continue
            position = sheets.position(item.icon) if item else None
            result[str(raw)] = list(position) if position else None
        return result

    def sheet(self, index: int) -> str | None:
        """URL da folha de ícones (o front recorta com CSS). Na janela do app é o arquivo local
        (file://, sem passar pela ponte); em dev, página por http, vai como data URL."""
        return self._s.game.icons().sheet(int(index), inline=self._s.dev)

    def search(self, query: str, limit: int = 50) -> list:
        data = self._s.game.snapshot()
        needle = str(query or "").strip().lower()
        if not needle:
            return []
        found = [
            i.id for i in data.items.values()
            if i.name and (needle in i.name.lower() or needle == str(i.id))
        ]
        return found[: max(1, min(int(limit), 200))]
