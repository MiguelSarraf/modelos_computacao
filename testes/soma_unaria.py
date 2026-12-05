from modelos.maquina_turing import maquina_turing

A = maquina_turing.carrega_json(r"testes/soma_unaria.json")

testes = [
    "",
    "1",
    "+",
    "+1",
    "1+1",
    "111+11"
]

for teste in testes:
	print(f"Palavra {teste} resulta em: {A.processa(teste)}")