from modelos.maquina_turing import maquina_turing
from modelos.utils import executar_testes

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

resultado = executar_testes(A, r"testes/soma_unaria.test")

print(f"Suite de testes soma_unaria.test retornou {100*resultado:.2f}% de acerto")