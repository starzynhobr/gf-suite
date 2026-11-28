"""``pack.json``: identidade e integridade de um pacote de dados."""

from __future__ import annotations

import re

from pydantic import BaseModel, Field, field_validator

from . import PACK_SCHEMA

_FILE = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class PackCounts(BaseModel):
    items: int = 0
    recipes: int = 0
    craftable: int = 0
    icons: int = 0
    sheets: int = 0


class PackInfo(BaseModel):
    pack_schema: int = Field(alias="schema")
    version: str  # data do export, ex. "2026.11.28" (ordena como versão)
    created: str
    source: str = ""  # de onde veio (ex. "Grand Fantasia Violet — cliente local")
    languages: list[str] = []  # idiomas dos textos (nomes, descrições, classes)
    counts: PackCounts = PackCounts()
    files: dict[str, str]  # nome → sha256

    model_config = {"populate_by_name": True}

    @field_validator("pack_schema")
    @classmethod
    def _schema(cls, value: int) -> int:
        if value != PACK_SCHEMA:
            raise ValueError(f"schema {value} não suportado")
        return value

    @field_validator("version")
    @classmethod
    def _version(cls, value: str) -> str:
        if not re.fullmatch(r"\d{4}\.\d{1,2}\.\d{1,2}(\.\d+)?", value):
            raise ValueError("versão do pacote deve ser AAAA.MM.DD[.n]")
        return value

    @field_validator("files")
    @classmethod
    def _files(cls, value: dict[str, str]) -> dict[str, str]:
        for name, digest in value.items():
            if not _FILE.match(name) or not _HEX64.match(digest):
                raise ValueError(f"arquivo inválido no pacote: {name}")
        return value
