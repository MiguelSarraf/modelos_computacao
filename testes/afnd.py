from modelos.automato_finito import automato_finito
from modelos.utils import executar_testes

A = automato_finito.carrega_json(r"testes/a*b_nd.json", deterministico=False)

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

resultado = executar_testes(A, r"testes/a*b.test")

print(f"Suite de testes a*b.test retornou {100*resultado:.2f}% de acerto")