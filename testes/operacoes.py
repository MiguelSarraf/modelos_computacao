from modelos.maquina_von_neumann import maquina_von_neumann

A = maquina_von_neumann.carrega_json(r"testes/operacoes.json")

A.processa("testes/operacoes.log")
A.exportar_memoria("testes/operacoes_dump.csv", inicio=0x0, fim=0x13)
A.exportar_memoria("testes/operacoes_dump.json", tipo="json", inicio=0x0, fim=0x13)