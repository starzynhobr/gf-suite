"""Métodos da calculadora de craft chamados pelo front (``invoke("craft", …)``)."""

from __future__ import annotations

from typing import Any

from ...gamedata.classes import lineages_of
from ...gamedata.items import Item
from ..base import ToolContext
from . import planner
from .models import CatalogFilters, CraftState


class CraftTool:
    id = "craft"

    def __init__(self, context: ToolContext) -> None:
        self._ctx = context

    def methods(self) -> dict:
        return {
            "catalog": self.catalog,
            "plan": self.plan,
            "load_state": self.load_state,
            "save_state": self.save_state,
        }

    # ---- catálogo -------------------------------------------------------------------
    def catalog(self, filters: Any = None) -> dict:
        """Itens fabricáveis que passam nos filtros (leve: a interface virtualiza a grade)."""
        f = CatalogFilters.model_validate(filters if isinstance(filters, dict) else {})
        data = self._ctx.game.snapshot()
        qualities, types, lineages = set(f.qualities), set(f.types), set(f.lineages)
        rows: list[Item] = []
        for item_id in data.recipes:
            item = data.items.get(item_id)
            if item is None or not item.name:
                continue
            if f.equipment_only and not item.is_equipment:
                continue
            if (qualities and item.quality not in qualities) or (types and item.type not in types):
                continue
            if not f.level_min <= item.level <= f.level_max:
                continue
            if lineages and not (lineages_of(item.class_mask) & lineages):
                continue
            if f.query and f.query not in item.name.lower() and f.query != str(item.id):
                continue
            rows.append(item)
        if f.sort == "name":
            rows.sort(key=lambda i: i.name)
        elif f.sort == "quality":
            rows.sort(key=lambda i: (-i.quality, -i.level, i.name))
        else:
            rows.sort(key=lambda i: (-i.level, -i.quality, i.name))
        return {"total": len(rows), "items": [{"id": i.id, "q": i.quality, "lvl": i.level, "type": i.type} for i in rows]}

    # ---- plano ----------------------------------------------------------------------
    def plan(self, state: Any = None) -> dict:
        clean = CraftState.lenient(state)
        result = planner.build(
            planner.PlanInput(
                targets=tuple(clean.targets),
                owned={int(k): v for k, v in clean.owned.items()},
                choices={int(k): v for k, v in clean.choices.items()},
                as_base=frozenset(clean.as_base),
            ),
            self._ctx.game.snapshot().recipes,
        )
        return {
            "materials": result.materials,
            "intermediates": result.intermediates,
            "steps": result.steps,
            "trees": result.trees,
            "progress": result.progress,
            "craft_seconds": result.craft_seconds,
        }

    # ---- estado salvo ---------------------------------------------------------------
    def load_state(self) -> dict:
        return CraftState.lenient(self._ctx.store.get("state")).model_dump(mode="json")

    def save_state(self, state: Any = None) -> dict:
        clean = CraftState.lenient(state).model_dump(mode="json")
        self._ctx.store.set("state", clean)
        return clean
