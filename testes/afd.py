from modelos.automato_finito import automato_finito

A = automato_finito.carrega_json(r"testes/a*b.json")

testes = [
	"aaaaaab",
	"b",
	"ab",
	"aaaaa",
	"aaaaaaba",
	"aabb",
	""
]

for teste in testes:
	print(f"Palavra {teste} resulta em: {A.processa(teste)}")