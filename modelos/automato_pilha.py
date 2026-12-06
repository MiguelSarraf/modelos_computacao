import json
import csv
from collections import deque
import graphviz
from typing import Set, Dict, Union, List, Optional, Any

class automato_pilha:
	"""
	Classe que representa e simula o comportamento de um Autômato com Pilha Não-Determinístico (APND).
	"""
	def __init__(
		self,
		Q: Set[str],
		Sigma: Set[str],
		Gamma: Set[str],  # Alfabeto da pilha
		delta: Dict[str, Dict[str, Dict[str, Any]]],
		S: str,
		F: Set[str],
		caracter_lambda: str = "_",
		profundidade_maxima: int = 10
	) -> None:
		"""
		Inicializa o autômato com pilha e valida seus parâmetros.
		"""
		self.Q = Q
		self.Sigma = Sigma
		self.Gamma = Gamma
		self.delta = delta
		self.S = S
		self.F = F
		self.caracter_lambda = caracter_lambda
		self.profundidade_maxima = profundidade_maxima

		self.valida_parametros()

	def valida_delta(self) -> None:
		"""
		Valida a estrutura de transições (delta) do autômato de pilha.
		Formato: delta[estado_atual][simbolo_entrada][simbolo_desempilhado] = [(proximo_estado, simbolo_empilhado), ...]
		"""
		assert isinstance(self.delta, dict), "delta deve ser um dicionário"

		for q, transicoes_entrada in self.delta.items():
			assert q in self.Q, f"A chave de estado '{q}' em delta não pertence a Q"
			assert isinstance(transicoes_entrada, dict), f"As transições para o estado '{q}' devem ser um dicionário"

			for sigma, transicoes_pilha in transicoes_entrada.items():
				assert (sigma in self.Sigma) or (sigma == self.caracter_lambda), f"O símbolo '{sigma}' não pertence a Sigma nem é o caracter lambda"
				assert isinstance(transicoes_pilha, dict), f"O mapeamento da pilha para '{q}' -> '{sigma}' deve ser um dicionário"

				for topo, destinos in transicoes_pilha.items():
					assert (topo in self.Gamma) or (topo == self.caracter_lambda), f"O símbolo desempilhado '{topo}' não pertence ao alfabeto da pilha V nem é lambda"
					assert isinstance(destinos, (set, list)), f"Os destinos devem ser uma lista ou conjunto de tuplas, obtido: {type(destinos)}"

					for destino in destinos:
						assert isinstance(destino, (tuple, list)) and len(destino) == 2, "Cada destino deve ser um par (proximo_estado, simbolo_empilhado)"
						prox_estado, empilha = destino
						assert prox_estado in self.Q, f"O estado destino '{prox_estado}' não pertence a Q"
						assert (empilha in self.Gamma) or (empilha == self.caracter_lambda), f"O símbolo a ser empilhado '{empilha}' não pertence ao alfabeto da pilha V nem é lambda"

	def valida_parametros(self) -> None:
		"""
		Valida os tipos e a coerência geral de todos os parâmetros do autômato de pilha.
		"""
		assert isinstance(self.Q, set) and all([isinstance(q, str) for q in self.Q])
		assert isinstance(self.Sigma, set) and all([isinstance(sigma, str) for sigma in self.Sigma])
		assert isinstance(self.Gamma, set) and all([isinstance(sigma, str) for sigma in self.Gamma])
		assert isinstance(self.S, str) and self.S in self.Q
		assert isinstance(self.F, set) and all([isinstance(q, str) for q in self.F])
		assert isinstance(self.profundidade_maxima, int) and self.profundidade_maxima > 0
		assert isinstance(self.caracter_lambda, str)

		self.valida_delta()

	def processa(self, palavra: str, log: Optional[str] = None) -> bool:
		"""
		Processa uma palavra usando busca em largura para simular o não-determinismo com pilha.
		Se log for fornecido e a palavra for aceita, exporta o primeiro caminho de aceitação encontrado em CSV.
		"""
		limite_profundidade = self.profundidade_maxima * (len(palavra) + 1)
		# Fila guarda: (estado_atual, index_palavra, pilha_conteudo, profundidade, caminho_percorrido)
		# A pilha é representada como uma tupla para manter imutabilidade na fila (topo é o último elemento)
		fila = deque([(self.S, 0, (), 0, [])])

		while fila:
			q, idx, pilha, prof, caminho_atual = fila.popleft()
			string_pilha = "".join(pilha) if pilha else self.caracter_lambda

			if idx == len(palavra) and q in self.F:
				if log is not None:
					self._escreve_log(log, caminho_atual)
				return True

			if prof > limite_profundidade:
				continue

			transicoes = self.delta.get(q, {})

			# Possíveis leituras da entrada (Consome o caractere atual ou Lambda)
			leituras_entrada = [self.caracter_lambda]
			if idx < len(palavra):
				leituras_entrada.append(palavra[idx])

			for sigma in leituras_entrada:
				transicoes_pilha = transicoes.get(sigma, {})
				if not transicoes_pilha:
					continue

				# Possíveis desempilhamentos (Consome topo real ou Lambda)
				leituras_pilha = [self.caracter_lambda]
				if pilha:
					leituras_pilha.append(pilha[-1])

				for topo in leituras_pilha:
					destinos = transicoes_pilha.get(topo, [])
					for prox_estado, empilha in destinos:
						# Atualiza a pilha
						nova_pilha = list(pilha)
						if topo != self.caracter_lambda and nova_pilha:
							nova_pilha.pop()
						if empilha != self.caracter_lambda:
							nova_pilha.append(empilha)

						novo_registro = {
							"Estado atual": q,
							"Entrada": palavra[idx:] if palavra[idx:] != "" else self.caracter_lambda,
							"Pilha": string_pilha,
							"Transição": f"{q}, {sigma}, {topo} -> {prox_estado}, {empilha}"
						}

						proximo_idx = idx + 1 if sigma != self.caracter_lambda else idx
						fila.append((
							prox_estado,
							proximo_idx,
							tuple(nova_pilha),
							prof + 1,
							caminho_atual + [novo_registro]
						))

		return False

	def _escreve_log(self, caminho_arquivo: str, registros: List[Dict[str, str]]) -> None:
		"""
		Exporta o histórico de passos da computação para um arquivo CSV estruturado.
		"""
		with open(caminho_arquivo, mode="w", encoding="utf-8", newline="") as f:
			escritor = csv.DictWriter(f, fieldnames=["Estado atual", "Entrada", "Pilha", "Transição"])
			escritor.writeheader()
			for r in registros:
				escritor.writerow(r)

	def desenha(self, nome_arquivo: str = "automato") -> str:
		"""
		Gera a representação visual do autômato usando graphviz e a exibe no notebook.
		Retorna o caminho do arquivo gerado.
		"""
		dot = graphviz.Digraph(format="png", graph_attr={"rankdir": "LR"})

		# Nó inicial "invisível"
		dot.node("start", label="", shape="none", width="0", height="0")

		# Adicionar estados
		for q in self.Q:
			shape = "doublecircle" if q in self.F else "circle"
			dot.node(q, shape=shape)

		# Aresta inicial
		dot.edge("start", self.S)

		# Adicionar transições
		arestas = {}
		for origem, transicoes_entrada in self.delta.items():
			for sigma, transicoes_pilha in transicoes_entrada.items():
				for topo, destinos in transicoes_pilha.items():
					for prox_estado, empilha in destinos:
						key = (origem, prox_estado)
						if key not in arestas:
							arestas[key] = []
						label_transicao = f"{sigma}, {topo}->{empilha}"
						arestas[key].append(label_transicao)

		for (origem, dest), rotulos in arestas.items():
			label = "\n".join(sorted(rotulos))
			dot.edge(origem, dest, label=label)

		return dot.render(nome_arquivo, cleanup=True)

	def num_estados(self):
		return len(self.Q)

	def fator_ramificacao(self):
		fator_max = 0
		for q, trans_entrada in self.delta.items():
			count = 0
			for sigma, trans_pilha in trans_entrada.items():
				for topo, destinos in trans_pilha.items():
					count += len(destinos)
			fator_max = max(fator_max, count)
		return fator_max

	def taxa_aceitacao(self):
		estados_finais = getattr(self, "F", set())
		nomes_finais = {f[0] if isinstance(f, tuple) else f for f in estados_finais}
		return (len(nomes_finais) / self.num_estados()) * 100

	@classmethod
	def carrega_json(cls, caminho_arquivo: str) -> "automato_pilha":
		"""
		Instancia e retorna um novo autômato de pilha a partir de uma definição salva em formato JSON.
		"""
		with open(caminho_arquivo, 'r', encoding='utf-8') as f:
			dados = json.load(f)

		Q = set(dados["Q"])
		Sigma = set(dados["Sigma"])
		Gamma = set(dados["Gamma"])
		delta = dados["delta"]
		S = dados["S"]
		F = set(dados["F"])

		caracter_lambda = dados.get("lambda", "_")
		profundidade_maxima = dados.get("profundidade_maxima", 10)

		return cls(Q, Sigma, Gamma, delta, S, F,
				   caracter_lambda=caracter_lambda,
				   profundidade_maxima=profundidade_maxima)