from modelos.utils import executar_testes
from modelos.automato_finito import automato_finito
from modelos.maquina_turing import maquina_turing

A = automato_finito.carrega_json(r"testes/a*b.json")
B = maquina_turing.carrega_json(r"testes/soma_unaria.json")

print(f"Resultado do primeiro teste: {executar_testes(A, r'testes/a*b.test', r'testes/a*b.log'):.2f}%")
print(f"Resultado do primeiro teste: {executar_testes(B, r'testes/soma_unaria.test', r'testes/soma_unaria.log'):.2f}%")