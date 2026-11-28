"""Leitura dos dados do cliente do jogo (data/db, data/Translate, UI/itemicon).

Somente leitura: a suíte nunca altera arquivos do jogo. Cada módulo cuida de um
arquivo/assunto; ``repository.GameData`` junta tudo, carrega sob demanda e recarrega
quando os arquivos mudam (o launcher do jogo os atualiza).
"""
