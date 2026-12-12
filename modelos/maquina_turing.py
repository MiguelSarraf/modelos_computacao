import json
import csv
from collections import deque
import graphviz
from typing import Set, Dict, Union, List, Optional, Any

class maquina_turing:
	"""
	Classe que representa e simula o comportamento de uma Máquina de Turing Não-Determinística Multifita.
	Suporta cabeças estáticas (direção 0), movimento para esquerda (-1) e para direita (1).
	"""
	def __init__(
		self,
		Q: Set[str],
		Sigma: Set[str],
		Gamma: Set[str],
		delta: Dict[str, Any],
		S: str,
		num_fitas: int = 1,
		caracter_lambda: str = "_",
		profundidade_maxima: int = 10
	) -> None:
		self.Q = Q
		self.Sigma = Sigma
		self.Gamma = Gamma
		self.delta = delta
		self.S = S
		self.num_fitas = num_fitas
		self.caracter_lambda = caracter_lambda
		self.profundidade_maxima = profundidade_maxima
		self.valida_parametros()

	def _valida_delta_recursivo(self, sub_dict: Any, nivel: int) -> None:
		if nivel == self.num_fitas:
			assert isinstance(sub_dict, (list, set)), "O nível final de destinos do delta deve ser uma lista ou conjunto."
			for destino in sub_dict:
				assert isinstance(destino, (tuple, list)) and len(destino) == 3, "Cada destino deve ser (prox_estado, escrita, direcoes)"
				prox_estado, escrita, direcoes = destino
				assert prox_estado in self.Q, f"O estado destino '{prox_estado}' não pertence a Q"
				assert isinstance(escrita, (list, tuple)) and len(escrita) == self.num_fitas, f"A escrita deve ter tamanho {self.num_fitas}"
				for s in escrita:
					assert s in self.Gamma or s == self.caracter_lambda, f"Símbolo de escrita '{s}' inválido."
				assert isinstance(direcoes, (list, tuple)) and len(direcoes) == self.num_fitas, f"Direções devem ter tamanho {self.num_fitas}"
				for d in direcoes:
					assert d in (-1, 0, 1), f"Direção inválida '{d}'"
		else:
			assert isinstance(sub_dict, dict), f"O delta deve ter dicionários aninhados de profundidade {self.num_fitas}"
			for sim_lido, prox_nivel in sub_dict.items():
				assert sim_lido in self.Gamma or sim_lido == self.caracter_lambda, f"Símbolo lido '{sim_lido}' inválido."
				self._valida_delta_recursivo(prox_nivel, nivel + 1)

	def valida_delta(self) -> None:
		assert isinstance(self.delta, dict), "delta deve ser um dicionário"
		for q, transicoes in self.delta.items():
			assert q in self.Q, f"O estado '{q}' em delta não pertence a Q"
			self._valida_delta_recursivo(transicoes, 0)

	def valida_parametros(self) -> None:
		assert isinstance(self.Q, set) and all([isinstance(q, str) for q in self.Q])
		assert isinstance(self.Sigma, set) and all([isinstance(sigma, str) for sigma in self.Sigma])
		assert isinstance(self.Gamma, set) and all([isinstance(sigma, str) for sigma in self.Gamma])
		assert "q_aceita" in self.Q, "O estado 'q_aceita' deve obrigatoriamente pertencer ao conjunto Q."
		assert "q_rejeita" in self.Q, "O estado 'q_rejeita' deve obrigatoriamente pertencer ao conjunto Q."
		assert isinstance(self.S, str) and self.S in self.Q
		assert isinstance(self.num_fitas, int) and self.num_fitas > 0
		assert isinstance(self.profundidade_maxima, int) and self.profundidade_maxima > 0
		self.valida_delta()

	def _obtem_destinos(self, q: str, simbolos_lidos: tuple) -> list:
		curr = self.delta.get(q)
		if curr is None:
			return [("q_rejeita", [self.caracter_lambda] * self.num_fitas, [0] * self.num_fitas)]
		for s in simbolos_lidos:
			if isinstance(curr, dict) and s in curr:
				curr = curr[s]
			else:
				return [("q_rejeita", [self.caracter_lambda] * self.num_fitas, [0] * self.num_fitas)]
		return curr

	def processa(self, palavra: str, log: Optional[str] = None) -> Union[bool, List[str]]:
		limite_profundidade = self.profundidade_maxima * (len(palavra) + 1)

		fitas_iniciais = []
		fita1 = {i: c for i, c in enumerate(palavra)}
		fitas_iniciais.append(fita1)
		for _ in range(self.num_fitas - 1):
			fitas_iniciais.append({})

		cabecas_iniciais = tuple([0] * self.num_fitas)
		fila = deque([(self.S, fitas_iniciais, cabecas_iniciais, 0, [])])

		while fila:
			q, fitas, cabecas, prof, caminho_atual = fila.popleft()

			if q in ["q_aceita", "q_rejeita"]:
				conteudo_fitas = []
				for fita in fitas:
					if not fita:
						conteudo_fitas.append(self.caracter_lambda)
					else:
						min_idx = min(fita.keys())
						max_idx = max(fita.keys())
						conteudo = []
						for i in range(min_idx, max_idx + 1):
							conteudo.append(fita.get(i, self.caracter_lambda))
						conteudo_fitas.append("".join(conteudo).replace(self.caracter_lambda, ""))
				if log is not None:
					self._escreve_log(log, caminho_atual)
				return q=="q_aceita", conteudo_fitas

			if prof > limite_profundidade:
				continue

			simbolos_lidos = []
			for idx_fita in range(self.num_fitas):
				pos = cabecas[idx_fita]
				simbolos_lidos.append(fitas[idx_fita].get(pos, self.caracter_lambda))
			simbolos_lidos = tuple(simbolos_lidos)

			destinos = self._obtem_destinos(q, simbolos_lidos)

			for prox_estado, escrita, direcoes in destinos:
				novas_fitas = [dict(fita) for fita in fitas]
				novas_cabecas = list(cabecas)

				for idx_fita in range(self.num_fitas):
					pos = cabecas[idx_fita]
					novas_fitas[idx_fita][pos] = escrita[idx_fita]
					novas_cabecas[idx_fita] = pos + direcoes[idx_fita]

				passo_log = {
					"Estado atual": q,
					"Transição": f"{simbolos_lidos} -> {escrita}, {direcoes}"
				}
				for idx_fita in range(self.num_fitas):
					fita_atual = novas_fitas[idx_fita]
					min_idx = min(fita_atual.keys()) if fita_atual else 0
					max_idx = max(fita_atual.keys()) if fita_atual else 0
					conteudo_fita = [fita_atual.get(i, self.caracter_lambda) for i in range(min_idx, max_idx + 1)]
					passo_log[f"Fita {idx_fita + 1}"] = "".join(conteudo_fita)
					passo_log[f"Cabeça {idx_fita + 1}"] = str(novas_cabecas[idx_fita])

				fila.append((
					prox_estado,
					novas_fitas,
					tuple(novas_cabecas),
					prof + 1,
					caminho_atual + [passo_log]
				))

		return False

	def _escreve_log(self, caminho_arquivo: str, registros: List[Dict[str, str]]) -> None:
		with open(caminho_arquivo, mode="w", encoding="utf-8", newline="") as f:
			colunas = ["Estado atual", "Transição"]
			for idx_fita in range(self.num_fitas):
				colunas.append(f"Fita {idx_fita + 1}")
				colunas.append(f"Cabeça {idx_fita + 1}")
			escritor = csv.DictWriter(f, fieldnames=colunas)
			escritor.writeheader()
			for r in registros:
				escritor.writerow(r)

	def _desenha_arestas(self, sub_dict: Any, nivel: int, origem: str, caminho_leitura: List[str], arestas: dict) -> None:
		if nivel == self.num_fitas:
			for prox_estado, escrita, direcoes in sub_dict:
				key = (origem, prox_estado)
				if key not in arestas:
					arestas[key] = []
				label_transicao = f"({', '.join(caminho_leitura)}) -> ({', '.join(escrita)}), ({', '.join(map(str, direcoes))})"
				arestas[key].append(label_transicao)
		else:
			for sim_lido, prox_nivel in sub_dict.items():
				self._desenha_arestas(prox_nivel, nivel + 1, origem, caminho_leitura + [sim_lido], arestas)

	def desenha(self, nome_arquivo: str = "turing") -> str:
		dot = graphviz.Digraph(format="png", graph_attr={"rankdir": "LR"})
		dot.node("start", label="", shape="none", width="0", height="0")
		for q in self.Q:
			shape = "doublecircle" if q == "q_aceita" else "circle"
			dot.node(q, shape=shape)
		dot.edge("start", self.S)

		arestas = {}
		for origem, transicoes in self.delta.items():
			self._desenha_arestas(transicoes, 0, origem, [], arestas)

		for (origem, dest), rotulos in arestas.items():
			label = "\n".join(sorted(rotulos))
			dot.edge(origem, dest, label=label)

		return dot.render(nome_arquivo, cleanup=True)

	def num_estados(self):
		return len(self.Q)

	def fator_ramificacao(self):
		fator_max = 0
		def conta_destinos(sub_dict, nivel):
			if nivel == self.num_fitas:
				return len(sub_dict) if isinstance(sub_dict, (list, set)) else 1
			total = 0
			if isinstance(sub_dict, dict):
				for k, v in sub_dict.items():
					total += conta_destinos(v, nivel + 1)
			return total
		for q, trans in self.delta.items():
			fator_max = max(fator_max, conta_destinos(trans, 0))
		return fator_max

	def taxa_aceitacao(self):
		# Número de estados que possuem transições direcionadas para 'q_aceita'
		estados_que_levam_ao_aceite = set()

		def busca_recursiva_aceite(sub_dict, nivel, estado_origem):
			if nivel == self.num_fitas:
				destinos = sub_dict if isinstance(sub_dict, (list, set)) else [sub_dict]
				for dest in destinos:
					if isinstance(dest, (tuple, list)) and len(dest) > 0 and dest[0] == "q_aceita":
						estados_que_levam_ao_aceite.add(estado_origem)
			else:
				if isinstance(sub_dict, dict):
					for k, v in sub_dict.items():
						busca_recursiva_aceite(v, nivel + 1, estado_origem)

		for q, trans in self.delta.items():
			busca_recursiva_aceite(trans, 0, q)

		# Retiramos 2 de qtd_estados para desconsiderar q_aceita e q_rejeita da conta
		return (len(estados_que_levam_ao_aceite) / (self.num_estados() - 2)) * 100

	@classmethod
	def carrega_json(cls, caminho_arquivo: str) -> "maquina_turing":
		with open(caminho_arquivo, 'r', encoding='utf-8') as f:
			dados = json.load(f)
		Q = set(dados["Q"])
		Sigma = set(dados["Sigma"])
		Gamma = set(dados["Gamma"])
		S = dados["S"]
		num_fitas = dados.get("num_fitas", 1)
		caracter_lambda = dados.get("caracter_lambda", "_")
		profundidade_maxima = dados.get("profundidade_maxima", 50)

		assert "q_aceita" in Q, "O arquivo JSON deve conter o estado 'q_aceita'."
		assert "q_rejeita" in Q, "O arquivo JSON deve conter o estado 'q_rejeita'."

		raw_delta = dados["delta"]

		def normaliza_destinos(sub_dict, nivel):
			if nivel == num_fitas:
				# Normaliza destinos folha do delta aninhado
				novos = []
				for d in sub_dict:
					prox, escrita, direcoes = d
					novos.append((prox, tuple(escrita), tuple(direcoes)))
				return novos
			else:
				return {k: normaliza_destinos(v, nivel + 1) for k, v in sub_dict.items()}

		delta = {}
		for q, transicoes in raw_delta.items():
			delta[q] = normaliza_destinos(transicoes, 0)

		return cls(Q, Sigma, Gamma, delta, S,
				 num_fitas=num_fitas,
				 caracter_lambda=caracter_lambda,
				 profundidade_maxima=profundidade_maxima)