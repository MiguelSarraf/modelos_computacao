import json
import csv
from collections import deque
import graphviz
from typing import Set, Dict, Union, List, Optional, Any

class maquina_mealy:
	"""
	Classe que representa e simula o comportamento de uma Máquina de Mealy (Determinística).
	A saída é associada à transição.
	"""
	def __init__(
		self,
		Q: Set[str],
		Sigma: Set[str],
		Gamma: Set[str],
		delta: Dict[str, Dict[str, Any]],
		S: str,
		F: Set[str]
	) -> None:
		self.Q = Q
		self.Sigma = Sigma
		self.Gamma = Gamma
		self.delta = delta
		self.S = S
		self.F = F
		self.valida_parametros()

	def valida_delta(self) -> None:
		assert isinstance(self.delta, dict), "delta deve ser um dicionário"
		for q, transicoes in self.delta.items():
			assert q in self.Q, f"A chave de estado '{q}' em delta não pertence a Q"
			assert isinstance(transicoes, dict), f"O valor para o estado '{q}' deve ser um dicionário"
			for sigma, destino_saida in transicoes.items():
				assert sigma in self.Sigma, f"O símbolo '{sigma}' em delta não pertence a Sigma"
				assert isinstance(destino_saida, (list, tuple)) and len(destino_saida) == 2, "O destino de Mealy deve ser um par (estado, símbolo_gerado)"
				dest, saida = destino_saida
				assert dest in self.Q, f"O estado destino '{dest}' não pertence a Q"
				assert saida in self.Gamma, f"O símbolo gerado '{saida}' não pertence a Gamma"

		for q in self.Q:
			assert q in self.delta, f"O estado '{q}' não possui transições definidas em delta"
			for sigma in self.Sigma:
				assert sigma in self.delta[q], f"Não há transição definida para o par ({q}, {sigma})"

	def valida_parametros(self) -> None:
		assert isinstance(self.Q, set) and all([isinstance(q, str) for q in self.Q])
		assert isinstance(self.Sigma, set) and all([isinstance(sigma, str) for sigma in self.Sigma])
		assert isinstance(self.Gamma, set) and all([isinstance(g, str) for g in self.Gamma])
		assert isinstance(self.S, str) and self.S in self.Q
		assert isinstance(self.F, set) and all([isinstance(q, str) for q in self.F])
		self.valida_delta()

	def processa(self, palavra: str, log: Optional[str] = None) -> Union[bool, str]:
		q = self.S
		caminho = []
		saida_acumulada = []

		for i, sigma in enumerate(palavra):
			prox, saida_simbolo = self.delta[q][sigma]
			saida_acumulada.append(saida_simbolo)
			caminho.append({
				"Estado atual": q,
				"Entrada": palavra[i:],
				"Transição": f"{q}, {sigma} -> {prox}",
				"Símbolo Gerado": saida_simbolo
			})
			q = prox

		if q in self.F:
			cadeia_gerada = "".join(saida_acumulada)
			if log is not None:
				self._escreve_log(log, caminho)
			return cadeia_gerada
		return False

	def _escreve_log(self, caminho_arquivo: str, registros: List[Dict[str, str]]) -> None:
		with open(caminho_arquivo, mode="w", encoding="utf-8", newline="") as f:
			escritor = csv.DictWriter(f, fieldnames=["Estado atual", "Entrada", "Transição", "Símbolo Gerado"])
			escritor.writeheader()
			for r in registros:
				escritor.writerow(r)

	def desenha(self, nome_arquivo: str = "mealy") -> str:
		dot = graphviz.Digraph(format="png", graph_attr={"rankdir": "LR"})
		dot.node("start", label="", shape="none", width="0", height="0")
		for q in self.Q:
			shape = "doublecircle" if q in self.F else "circle"
			dot.node(q, shape=shape)
		dot.edge("start", self.S)

		arestas = {}
		for origem, transicoes in self.delta.items():
			for sigma, (dest, saida) in transicoes.items():
				key = (origem, dest)
				if key not in arestas:
					arestas[key] = []
				arestas[key].append(f"{sigma}: {saida}")

		for (origem, dest), simbolos in arestas.items():
			label = ", ".join(sorted(simbolos))
			dot.edge(origem, dest, label=label)

		return dot.render(nome_arquivo, cleanup=True)

	def num_estados(self):
		return len(self.Q)

	def fator_ramificacao(self):
		fator_max = 0
		for q, trans in self.delta.items():
			fator_max = max(fator_max, len(trans))
		return fator_max

	def taxa_aceitacao(self):
		estados_finais = getattr(self, "F", set())
		nomes_finais = {f[0] if isinstance(f, tuple) else f for f in estados_finais}
		return (len(nomes_finais) / self.num_estados()) * 100

	@classmethod
	def carrega_json(cls, caminho_arquivo: str) -> "maquina_mealy":
		with open(caminho_arquivo, 'r', encoding='utf-8') as f:
			dados = json.load(f)
		Q = set(dados["Q"])
		Sigma = set(dados["Sigma"])
		Gamma = set(dados["Gamma"])
		delta = dados["delta"]
		S = dados["S"]
		F = set(dados["F"])
		return cls(Q, Sigma, Gamma, delta, S, F)


class maquina_moore:
	"""
	Classe que representa e simula o comportamento de uma Máquina de Moore (Determinística).
	A saída é associada ao estado. Q é um conjunto de tuplas (estado, símbolo_gerado).
	"""
	def __init__(
		self,
		Q: Set[tuple],
		Sigma: Set[str],
		Gamma: Set[str],
		delta: Dict[str, Dict[str, str]],
		S: str,
		F: Set[str]
	) -> None:
		self.Q = Q
		self.Sigma = Sigma
		self.Gamma = Gamma
		self.delta = delta
		self.S = S
		self.F = F
		self.valida_parametros()

	def valida_delta(self) -> None:
		assert isinstance(self.delta, dict), "delta deve ser um dicionário"
		estados_nomes = {q[0] for q in self.Q}
		for q, transicoes in self.delta.items():
			assert q in estados_nomes, f"A chave de estado '{q}' em delta não pertence aos estados de Q"
			assert isinstance(transicoes, dict), f"O valor para o estado '{q}' em delta deve ser um dicionário"
			for sigma, dest in transicoes.items():
				assert sigma in self.Sigma, f"O símbolo '{sigma}' em delta não pertence a Sigma"
				assert dest in estados_nomes, f"O estado destino '{dest}' não pertence aos estados de Q"

		for q in estados_nomes:
			assert q in self.delta, f"O estado '{q}' não possui transições definidas em delta"
			for sigma in self.Sigma:
				assert sigma in self.delta[q], f"Não há transição definida para o par ({q}, {sigma})"

	def valida_parametros(self) -> None:
		assert isinstance(self.Q, set) and all([isinstance(q, tuple) and len(q) == 2 for q in self.Q])
		assert isinstance(self.Sigma, set) and all([isinstance(sigma, str) for sigma in self.Sigma])
		assert isinstance(self.Gamma, set) and all([isinstance(g, str) for g in self.Gamma])
		estados_nomes = {q[0] for q in self.Q}
		assert isinstance(self.S, str) and self.S in estados_nomes
		assert isinstance(self.F, set) and all([isinstance(q, str) and q in estados_nomes for q in self.F])
		for _, saida in self.Q:
			assert saida in self.Gamma, f"O símbolo gerado '{saida}' não pertence a Gamma"
		self.valida_delta()

	def processa(self, palavra: str, log: Optional[str] = None) -> Union[bool, str]:
		q = self.S
		mapeamento_saida = dict(self.Q)
		caminho = []
		saida_acumulada = [mapeamento_saida[q]]

		for i, sigma in enumerate(palavra):
			prox = self.delta[q][sigma]
			saida_simbolo = mapeamento_saida[prox]
			saida_acumulada.append(saida_simbolo)
			caminho.append({
				"Estado atual": q,
				"Entrada": palavra[i:],
				"Transição": f"{q}, {sigma} -> {prox}",
				"Símbolo Gerado": saida_simbolo
			})
			q = prox

		if q in self.F:
			cadeia_gerada = "".join(saida_acumulada)
			if log is not None:
				self._escreve_log(log, caminho)
			return cadeia_gerada
		return False

	def _escreve_log(self, caminho_arquivo: str, registros: List[Dict[str, str]]) -> None:
		with open(caminho_arquivo, mode="w", encoding="utf-8", newline="") as f:
			escritor = csv.DictWriter(f, fieldnames=["Estado atual", "Entrada", "Transição", "Símbolo Gerado"])
			escritor.writeheader()
			for r in registros:
				escritor.writerow(r)

	def desenha(self, nome_arquivo: str = "moore") -> str:
		dot = graphviz.Digraph(format="png", graph_attr={"rankdir": "LR"})
		dot.node("start", label="", shape="none", width="0", height="0")
		
		mapeamento_saida = dict(self.Q)
		for q_nome, saida in self.Q:
			shape = "doublecircle" if q_nome in self.F else "circle"
			dot.node(q_nome, label=f"{q_nome}/{saida}", shape=shape)
		
		dot.edge("start", self.S)

		arestas = {}
		for origem, transicoes in self.delta.items():
			for sigma, dest in transicoes.items():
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
			fator_max = max(fator_max, len(trans))
		return fator_max

	def taxa_aceitacao(self):
		estados_finais = getattr(self, "F", set())
		nomes_finais = {f[0] if isinstance(f, tuple) else f for f in estados_finais}
		return (len(nomes_finais) / self.num_estados()) * 100

	@classmethod
	def carrega_json(cls, caminho_arquivo: str) -> "maquina_moore":
		with open(caminho_arquivo, 'r', encoding='utf-8') as f:
			dados = json.load(f)
		Q = set(tuple(q) for q in dados["Q"])
		Sigma = set(dados["Sigma"])
		Gamma = set(dados["Gamma"])
		delta = dados["delta"]
		S = dados["S"]
		F = set(dados["F"])
		return cls(Q, Sigma, Gamma, delta, S, F)