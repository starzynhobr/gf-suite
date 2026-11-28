"""Pacote de dados: os dados do jogo que a suíte usa, sem depender do cliente instalado.

    gamedata.sqlite   itens, nomes, receitas, classes e a posição de cada ícone
    icons-00.webp …   folhas 32×32 ícones (1024 por folha), sem perda
    pack.json         versão, contagens e SHA-256 de cada arquivo

Gerado por ``python -m gf_suite.datapack export --game <pasta do jogo>`` (``exporter``),
lido por ``loader``. Vai embutido no instalador e é atualizado pelo manifesto remoto
(``datapack`` em app-manifest.json → zip anexado a uma release), sem lançar versão.
"""

PACK_SCHEMA = 2  # 2: textos por idioma (item_texts, class_texts)
DB_NAME = "gamedata.sqlite"
INFO_NAME = "pack.json"
ICON_SIZE = 32
SHEET_COLUMNS = 32  # 32×32 ícones por folha = 1024×1024 px
SHEET_CAPACITY = SHEET_COLUMNS * SHEET_COLUMNS
