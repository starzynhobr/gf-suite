"""Formato das tabelas do cliente.

- ``data/db/C_*.ini``: uma linha por registro, campos separados por ``|``, cabeçalho
  ``|V.<versão>|<colunas>|``. Texto em Big5 (cp950); os campos que usamos são números e
  códigos ASCII.
- ``data/Translate/T_*.ini``: ``ID|campo|campo|``; um campo pode quebrar linha (descrições),
  então o registro vai até a próxima linha que começa com ``número|``. Codificação do
  Windows ocidental (cp1252), a mesma que o cliente usa.

Cópias como ``T_Item.before-algo.ini`` (backups de mods) são ignoradas: só o nome exato vale.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path

DB_DIR = Path("data") / "db"
TRANSLATE_DIR = Path("data") / "Translate"
DB_ENCODING = "cp950"
TEXT_ENCODING = "cp1252"
_RECORD_START = re.compile(r"(?m)^(\d+)\|")
_COLOR_CODE = re.compile(r"\$\d+\$")


def read_db(path: Path) -> Iterator[list[str]]:
    """Linhas de uma tabela ``C_*.ini`` (sem o cabeçalho), já separadas em campos."""
    text = path.read_bytes().decode(DB_ENCODING, "replace")
    for line in text.splitlines():
        if not line or line.startswith("|"):
            continue
        fields = line.split("|")
        if fields[0].isdigit():
            yield fields


def read_texts(path: Path) -> dict[int, list[str]]:
    """Registros de um ``T_*.ini``: ID → campos (sem o vazio final)."""
    text = path.read_bytes().decode(TEXT_ENCODING, "replace")
    matches = list(_RECORD_START.finditer(text))
    records: dict[int, list[str]] = {}
    for number, match in enumerate(matches):
        end = matches[number + 1].start() if number + 1 < len(matches) else len(text)
        body = text[match.end():end].rstrip("\r\n")
        fields = body.split("|")
        if fields and fields[-1] == "":
            fields.pop()
        records.setdefault(int(match.group(1)), [f.replace("\r\n", "\n") for f in fields])
    return records


def clean_text(value: str) -> str:
    """Tira os códigos de cor do jogo (``$7$``) e espaços nas pontas."""
    return _COLOR_CODE.sub("", value).strip()


def field(fields: list[str], index: int) -> str:
    return fields[index] if index < len(fields) else ""


def int_field(fields: list[str], index: int, default: int = 0) -> int:
    value = field(fields, index).strip()
    try:
        return int(value)
    except ValueError:
        return default
