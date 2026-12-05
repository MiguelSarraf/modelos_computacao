from modelos.maquina_turing import maquina_turing

A = maquina_turing.carrega_json(r"testes/ww_2fita.json")

testes = [
    "",
    "0",
    "00",
    "01",
    "0101",
    "01100110"
]

for teste in testes:
	print(f"Palavra {teste} resulta em: {A.processa(teste)}")