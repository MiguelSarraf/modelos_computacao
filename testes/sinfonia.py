from modelos.maquina_von_neumann import maquina_von_neumann

A = maquina_von_neumann.carrega_json(r"testes/entrada-saida.json")

A.processa()