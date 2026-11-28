"""Contratos da calculadora com o front (pydantic). Entradas ruins viram padrão, não erro:
o estado vem do disco e do front, e um campo estranho não deve apagar o plano inteiro."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, field_validator

MAX_TARGETS = 200
MAX_QTY = 9999
MAX_OWNED = 10_000_000


def _ints(values: Any) -> list[int]:
    result = []
    for value in values if isinstance(values, list) else []:
        try:
            result.append(int(value))
        except (TypeError, ValueError):
            continue
    return result


def _int_map(raw: Any, minimum: int) -> dict[str, int]:
    result: dict[str, int] = {}
    for key, value in raw.items() if isinstance(raw, dict) else []:
        try:
            number = max(0, min(int(value), MAX_OWNED))
            if number >= minimum:
                result[str(int(key))] = number
        except (TypeError, ValueError):
            continue
    return result


class CraftState(BaseModel):
    targets: list[tuple[int, int]] = []
    owned: dict[str, int] = {}  # chave = id do item (JSON só tem chaves texto)
    choices: dict[str, int] = {}
    as_base: list[int] = []

    @field_validator("targets", mode="before")
    @classmethod
    def _targets(cls, raw: Any) -> list[tuple[int, int]]:
        result = []
        for entry in raw[:MAX_TARGETS] if isinstance(raw, list) else []:
            try:
                result.append((int(entry[0]), max(1, min(int(entry[1]), MAX_QTY))))
            except (TypeError, ValueError, IndexError, KeyError):
                continue
        return result

    @field_validator("owned", mode="before")
    @classmethod
    def _owned(cls, raw: Any) -> dict[str, int]:
        return _int_map(raw, 1)

    @field_validator("choices", mode="before")
    @classmethod
    def _choices(cls, raw: Any) -> dict[str, int]:
        return _int_map(raw, 0)

    @field_validator("as_base", mode="before")
    @classmethod
    def _as_base(cls, raw: Any) -> list[int]:
        return sorted(set(_ints(raw)))

    @classmethod
    def lenient(cls, raw: Any) -> CraftState:
        return cls.model_validate(raw if isinstance(raw, dict) else {})


class CatalogFilters(BaseModel):
    query: str = ""
    qualities: list[int] = []
    types: list[int] = []
    lineages: list[int] = []
    level_min: int = 0
    level_max: int = 999
    equipment_only: bool = True
    sort: Literal["level", "name", "quality"] = "level"

    @field_validator("qualities", "types", "lineages", mode="before")
    @classmethod
    def _lists(cls, raw: Any) -> list[int]:
        return _ints(raw)

    @field_validator("query", mode="before")
    @classmethod
    def _query(cls, raw: Any) -> str:
        return str(raw or "").strip().lower()[:80]

    @field_validator("level_min", "level_max", mode="before")
    @classmethod
    def _level(cls, raw: Any, info) -> int:
        try:
            return int(raw)
        except (TypeError, ValueError):
            return 0 if info.field_name == "level_min" else 999

    @field_validator("sort", mode="before")
    @classmethod
    def _sort(cls, raw: Any) -> str:
        return raw if raw in ("level", "name", "quality") else "level"
