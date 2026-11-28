from modelos.automato_pilha import automato_pilha

A = automato_pilha.carrega_json(r"testes/wwr.json")

testes = [
	"aa",
	"abba",
	"ababbaba",
	"aba",
	"aaa",
	""
]

for teste in testes:
	print(f"Palavra {teste} resulta em: {A.processa(teste)}")