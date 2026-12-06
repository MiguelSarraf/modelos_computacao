import json
import csv
from collections import deque
import graphviz
from typing import Set, Dict, Union, List, Optional, Any

class automato_finito:
	"""
	Classe que representa e simula o comportamento de um Autômato Finito.
	Suporta tanto a execução determinística (AFD) quanto a não-determinística (AFND).
	"""
	def __init__(
		self,
		Q: Set[str],
		Sigma: Set[str],
		delta: Dict[str, Dict[str, Any]],
		S: str,
		F: Set[str],
		deterministico: bool = True,
		caracter_lambda: str = "_",
		profundidade_maxima: int = 10
	) -> None:
		"""
		Inicializa o autômato finito e valida seus parâmetros.
		"""
		self.Q = Q
		self.Sigma = Sigma
		self.delta = delta
		self.S = S
		self.F = F
		self.deterministico = deterministico
		self.caracter_lambda = caracter_lambda
		self.profundidade_maxima = profundidade_maxima

		self.valida_parametros()

	def valida_delta(self) -> None:
		"""
		Valida a estrutura de transições (delta) de acordo com o tipo de autômato (AFD ou AFND).
		"""
		assert isinstance(self.delta, dict), "delta deve ser um dicionário"

		for q, transicoes in self.delta.items():
			assert q in self.Q, f"A chave de estado '{q}' em delta não pertence a Q"
			assert isinstance(transicoes, dict), f"O valor para o estado '{q}' em delta deve ser um dicionário"
			for sigma, destino in transicoes.items():
				if self.deterministico:
					assert sigma in self.Sigma, f"O símbolo '{sigma}' em delta não pertence a Sigma"
					assert isinstance(destino, str) and destino in self.Q, f"No modo determinístico, o destino deve ser um único estado de Q, obtido: {destino}"
				else:
					assert (sigma in self.Sigma) or (sigma == self.caracter_lambda), f"O símbolo '{sigma}' em delta não pertence a Sigma nem é o caracter lambda"
					assert isinstance(destino, (set, list)), f"No modo não-deterministico, o destino deve ser um conjunto ou lista de estados, obtido: {type(destino)}"
					for dest in destino:
						assert dest in self.Q, f"O estado destino '{dest}' em delta não pertence a Q"

		if self.deterministico:
			for q in self.Q:
				assert q in self.delta, f"O estado '{q}' não possui transições definidas em delta"
				for sigma in self.Sigma:
					assert sigma in self.delta[q], f"Não há transição definida para o par ({q}, {sigma})"

	def valida_parametros(self) -> None:
		"""
		Valida os tipos e a coerência geral de todos os parâmetros do autômato.
		"""
		assert isinstance(self.Q, set) and all([isinstance(q, str) for q in self.Q])
		assert isinstance(self.Sigma, set) and all([isinstance(sigma, str) for sigma in self.Sigma])
		assert isinstance(self.S, str) and self.S in self.Q
		assert isinstance(self.F, set) and all([isinstance(q, str) for q in self.F])
		assert isinstance(self.profundidade_maxima, int) and self.profundidade_maxima > 0
		assert isinstance(self.caracter_lambda, str)

		self.valida_delta()

	def processa_deterministico(self, palavra: str, log: Optional[str] = None) -> bool:
		"""
		Processa uma palavra usando transições estritamente determinísticas (AFD).
		Se log for fornecido e a palavra for aceita, exporta o histórico de computação em CSV.
		"""
		q = self.S
		caminho = []

		for i, sigma in enumerate(palavra):
			prox = self.delta[q][sigma]
			caminho.append({
				"Estado atual": q,
				"Entrada": palavra[i:],
				"Transição": f"{q}, {sigma} -> {prox}"
			})
			q = prox

		if q in self.F:
			if log is not None:
				self._escreve_log(log, caminho)
			return True
		return False

	def processa_nao_deterministico(self, palavra: str, log: Optional[str] = None) -> bool:
		"""
		Processa uma palavra usando busca em largura para testar múltiplos caminhos possíveis (AFND).
		Se log for fornecido e a palavra for aceita, exporta o primeiro caminho de aceitação encontrado em CSV.
		"""
		limite_profundidade = self.profundidade_maxima * (len(palavra) + 1)
		# Cada elemento na fila guarda: (estado_atual, index_palavra, profundidade, caminho_percorrido)
		fila = deque([(self.S, 0, 0, [])])

		while fila:
			q, idx, prof, caminho_atual = fila.popleft()

			if idx == len(palavra) and q in self.F:
				if log is not None:
					self._escreve_log(log, caminho_atual)
				return True

			if prof > limite_profundidade:
				continue

			transicoes = self.delta.get(q, {})

			# 1. Transições vazias (lambda-transições) - não consomem símbolo
			destinos_lambda = transicoes.get(self.caracter_lambda, [])
			for dest in destinos_lambda:
				novo_passo = {
					"Estado atual": q,
					"Entrada": palavra[idx:],
					"Transição": f"{q}, {self.caracter_lambda} -> {dest}"
				}
				fila.append((dest, idx, prof + 1, caminho_atual + [novo_passo]))

			# 2. Transições consumindo o caractere atual
			if idx < len(palavra):
				sigma = palavra[idx]
				destinos_sigma = transicoes.get(sigma, [])
				for dest in destinos_sigma:
					novo_passo = {
						"Estado atual": q,
						"Entrada": palavra[idx:],
						"Transição": f"{q}, {sigma} -> {dest}"
					}
					fila.append((dest, idx + 1, prof + 1, caminho_atual + [novo_passo]))

		return False

	def processa(self, palavra: str, log: Optional[str] = None) -> bool:
		"""
		Determina a aceitabilidade da palavra de entrada executando a computação determinística ou não-determinística.
		"""
		if self.deterministico:
			return self.processa_deterministico(palavra, log)
		else:
			return self.processa_nao_deterministico(palavra, log)

	def _escreve_log(self, caminho_arquivo: str, registros: List[Dict[str, str]]) -> None:
		"""
		Exporta o histórico de passos da computação para um arquivo CSV estruturado.
		"""
		with open(caminho_arquivo, mode="w", encoding="utf-8", newline="") as f:
			escritor = csv.DictWriter(f, fieldnames=["Estado atual", "Entrada", "Transição"])
			escritor.writeheader()
			for r in registros:
				escritor.writerow(r)

	def desenha(self, nome_arquivo: str = "automato") -> str:
		"""
		Gera a representação visual do autômato usando graphviz e a exibe no notebook.
		Retorna o caminho do arquivo gerado.
		"""
		dot = graphviz.Digraph(format="png", graph_attr={"rankdir": "LR"})

		# Nó inicial "invisível" para apontar para o estado inicial
		dot.node("start", label="", shape="none", width="0", height="0")

		# Adicionar estados
		for q in self.Q:
			shape = "doublecircle" if q in self.F else "circle"
			dot.node(q, shape=shape)

		# Aresta inicial
		dot.edge("start", self.S)

		# Adicionar transições
		for origem, transicoes in self.delta.items():
			# Agrupar destinos para evitar múltiplas arestas entre mesmos nós
			arestas = {}
			for sigma, destino in transicoes.items():
				destinos = [destino] if self.deterministico else destino
				for dest in destinos:
					key = (origem, dest)
					if key not in arestas:
						arestas[key] = []
					arestas[key].append(sigma)

			for (origem, dest), simbolos in arestas.items():
				label = ", ".join(sorted(simbolos))
				dot.edge(origem, dest, label=label)

		return dot.render(nome_arquivo, cleanup=True)

	def num_estados(self):
		return len(self.Q)

	def fator_ramificacao(self):
		fator_max = 0
		for q, trans in self.delta.items():
			count = 0
			for simbolo, destinos in trans.items():
				if self.deterministico:
					count += 1
				else:
					count += len(destinos) if isinstance(destinos, (list, set)) else 1
			fator_max = max(fator_max, count)
		return fator_max

	def taxa_aceitacao(self):
		estados_finais = getattr(self, "F", set())
		nomes_finais = {f[0] if isinstance(f, tuple) else f for f in estados_finais}
		return (len(nomes_finais) / self.num_estados()) * 100

	@classmethod
	def carrega_json(cls, caminho_arquivo: str, deterministico: bool = True) -> "automato_finito":
		"""
		Instancia e retorna um novo autômato a partir de uma definição salva em formato JSON.
		"""
		with open(caminho_arquivo, 'r', encoding='utf-8') as f:
			dados = json.load(f)

		Q = set(dados["Q"])
		Sigma = set(dados["Sigma"])
		delta = dados["delta"]
		S = dados["S"]
		F = set(dados["F"])

		caracter_lambda = dados.get("lambda", "_")
		profundidade_maxima = dados.get("profundidade_maxima", 10)

		return cls(Q, Sigma, delta, S, F,
				   deterministico=deterministico,
				   caracter_lambda=caracter_lambda,
				   profundidade_maxima=profundidade_maxima)