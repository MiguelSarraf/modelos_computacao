from modelos.maquina_mealy_moore import maquina_mealy

A = maquina_mealy.carrega_json(r"testes/carry_mealy.json")

testes = [
	"11011",
	"110110",
	"0000",
	"1111",
	""
]

for teste in testes:
	print(f"Palavra {teste} resulta em: {A.processa(teste)}")