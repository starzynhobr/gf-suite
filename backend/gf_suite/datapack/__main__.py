"""Ferramenta de quem mantém a suíte.

    python -m gf_suite.datapack export --game "C:\\Violet Games\\Grand Fantasia Violet"
        → gera backend/gf_suite/assets/datapack (o pacote embutido)

    python -m gf_suite.datapack zip [--pack DIR] [--out dist\\datapack-<versão>.zip]
        → zip para anexar a uma release + o trecho ``datapack`` do app-manifest.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from ..meta import REPOSITORY
from . import exporter
from .store import BUNDLED, make_zip, verify


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="gf_suite.datapack")
    sub = parser.add_subparsers(dest="command", required=True)
    exp = sub.add_parser("export")
    exp.add_argument("--game", type=Path, required=True)
    exp.add_argument("--out", type=Path, default=BUNDLED)
    exp.add_argument("--version")
    exp.add_argument("--source", default="Grand Fantasia Violet")
    exp.add_argument("--lang", default="auto", help="pt-BR, en-US, es-ES, fr-FR ou auto (idioma do launcher)")
    lang = sub.add_parser("add-language")
    lang.add_argument("--game", type=Path, required=True)
    lang.add_argument("--pack", type=Path, default=BUNDLED)
    lang.add_argument("--lang", default="auto")
    zp = sub.add_parser("zip")
    zp.add_argument("--pack", type=Path, default=BUNDLED)
    zp.add_argument("--out", type=Path)
    args = parser.parse_args(argv)

    if args.command == "export":
        info = exporter.export(args.game, args.out, args.version, args.source, args.lang)
        print(f"Pacote {info.version} em {args.out}: {info.counts.model_dump()} · idiomas {info.languages}")
        return 0

    if args.command == "add-language":
        info = exporter.add_language(args.game, args.pack, args.lang)
        print(f"Pacote {info.version} em {args.pack} · idiomas {info.languages}")
        return 0

    info = verify(args.pack)
    if info is None:
        raise SystemExit(f"Pacote inválido em {args.pack}")
    out = args.out or Path("dist") / f"datapack-{info.version}.zip"
    digest = make_zip(args.pack, out)
    tag = f"data-{info.version}"
    print(f"Zip: {out}")
    print(f"Publique: gh release create {tag} {out} --repo {REPOSITORY} --title \"Dados {info.version}\" --notes \"Pacote de dados\"")
    print("E no app-manifest.json:")
    print(json.dumps({"datapack": {
        "version": info.version,
        "url": f"https://github.com/{REPOSITORY}/releases/download/{tag}/{out.name}",
        "sha256": digest,
        "size": out.stat().st_size,
    }}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
