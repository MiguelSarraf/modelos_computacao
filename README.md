# Modelos de Computação

Este projeto implementa simuladores para diversos modelos clássicos da Teoria da Computação, acompanhados de uma interface gráfica amigável em Tkinter para visualização e teste rápido dos modelos.

## 🚀 Configuração Rápida

Para facilitar a configuração do ambiente e das variáveis necessárias, utilize o script de automação:

```bash
chmod +x install.sh
./install.sh
```
*Nota: Este script foi testado e validado em uma máquina executando **Ubuntu 18.04**.*

---

## 📦 Descrição das Classes

### 1. `automato_finito`
Simula o comportamento de um **Autômato Finito**. Suporta:
- Execução Determinística (**AFD**).
- Execução Não-Determinística (**AFND**) usando busca em largura com limites de profundidade configuráveis.
- Leitura e gravação de logs de transição passo a passo em formato CSV.
- Renderização gráfica do diagrama de estados usando a biblioteca `graphviz`.

### 2. `automato_pilha`
Representa um **Autômato com Pilha Não-Determinístico (APND)**.
- Controla a pilha de maneira imutável a cada passo da simulação.
- Permite transições vazias (lambda-transições) e ramificações não-determinísticas de caminhos.
- Exporta o log de computação indicando o estado atual, a palavra restante e a configuração interna da pilha.

### 3. `maquina_mealy` & `maquina_moore`
Implementam as duas principais variantes de **Máquinas de Estado Finitas com Saída**:
- **Mealy**: A saída é associada diretamente a cada transição.
- **Moore**: A saída é associada unicamente aos estados internos do modelo.

### 4. `maquina_turing`
Simula uma **Máquina de Turing Não-Determinística Multifita**.
- Suporta cabeças estáticas (direção `0`), movimentos para a esquerda (`-1`) e direita (`1`).
- Controle rígido de estados finais de aceitação (`q_aceita`) e rejeição (`q_rejeita`).
- Exporta relatórios complexos contendo o histórico de conteúdo e posições de cabeça de todas as fitas.

---

## 📋 Como Criar os JSONs para Cada Modelo de Máquina

Para carregar qualquer modelo no sistema ou na interface gráfica, você deve formatar as definições em um arquivo `.json` estruturado. Abaixo estão os formatos exigidos para cada tipo:

### 1. Autômato Finito (AFD/AFND)
```json
{
  "Q": ["q0", "q1", "q2"],
  "Sigma": ["a", "b"],
  "delta": {
    "q0": { "a": "q1", "b": "q0" },
    "q1": { "a": "q2", "b": "q0" },
    "q2": { "a": "q2", "b": "q0" }
  },
  "S": "q0",
  "F": ["q2"]
}
```
*Para **AFND**, os valores de destino no dicionário `delta` devem ser listas de estados, por exemplo: `"q0": { "a": ["q0", "q1"], "_": ["q2"] }` (onde `_` representa a lambda-transição).*

### 2. Autômato com Pilha (APND)
O mapeamento do dicionário `delta` segue o formato: `delta[estado_atual][simbolo_entrada][simbolo_desempilhado] = [[proximo_estado, simbolo_empilhado], ...]`
```json
{
  "Q": ["q0", "q1"],
  "Sigma": ["0", "1"],
  "Gamma": ["X", "$"],
  "delta": {
    "q0": {
      "_": { "_": [["q1", "$"]] }
    },
    "q1": {
      "0": { "_": [["q1", "X"]] },
      "1": { "X": [["q1", "_"]] }
    }
  },
  "S": "q0",
  "F": ["q1"]
}
```

### 3. Máquina de Mealy
Associa a saída à transição de estado. O destino no `delta` é um par `[proximo_estado, simbolo_gerado]`:
```json
{
  "Q": ["q0", "q1"],
  "Sigma": ["0", "1"],
  "Gamma": ["0", "1"],
  "delta": {
    "q0": {
      "0": ["q0", "0"],
      "1": ["q1", "0"]
    },
    "q1": {
      "0": ["q1", "0"],
      "1": ["q0", "1"]
    }
  },
  "S": "q0",
  "F": ["q0", "q1"]
}
```

### 4. Máquina de Moore
Associa a saída diretamente ao estado. O conjunto `Q` deve conter listas de duas posições `[nome_do_estado, simbolo_gerado]`:
```json
{
  "Q": [["q0", "0"], ["q1", "1"]],
  "Sigma": ["a", "b"],
  "Gamma": ["0", "1"],
  "delta": {
    "q0": { "a": "q1", "b": "q0" },
    "q1": { "a": "q0", "b": "q1" }
  },
  "S": "q0",
  "F": ["q0"]
}
```

### 5. Máquina de Turing
O `delta` possui dicionários aninhados cuja profundidade equivale ao número de fitas (`num_fitas`). O destino final deve conter `[proximo_estado, [simbolos_escritos], [direcoes]]`:
```json
{
  "Q": ["q0", "q1", "q_aceita", "q_rejeita"],
  "Sigma": ["1"],
  "Gamma": ["1", "_"],
  "S": "q0",
  "num_fitas": 1,
  "caracter_lambda": "_",
  "delta": {
    "q0": {
      "1": [["q1", ["_"], [1]]]
    },
    "q1": {
      "_": [["q_aceita", ["_"], [0]]]
    }
  }
}
```

---

## 🧪 Como Executar os Testes

Todos os cenários de testes foram isolados em uma estrutura de módulos. Para rodar um arquivo de teste específico contido na pasta de testes do projeto, execute o comando a partir da raiz do repositório:

```bash
python3 -m testes.<nome_do_arquivo_de_teste>
```
*Exemplo de execução:*
```bash
python3 -m testes.soma_unaria
```

---

## 🖥️ Como Utilizar a Interface Gráfica

Para iniciar a aplicação visual do projeto, você pode executar o comando principal ou utilizar o alias configurado pelo instalador:

```bash
python3 interface.py
```
Ou simplesmente:
```bash
modecomp
```

### Passos Básicos na GUI:
1. **Seleção de Modelo**: No painel esquerdo, marque a opção desejada correspondente ao modelo que você pretende analisar (ex: *Máquina de Turing*).
2. **Importação**: Clique em **Carregar Arquivo JSON** para importar a configuração estruturada do seu autômato ou máquina.
3. **Métricas Rápidas**: Assim que o arquivo for validado, a interface exibirá estatísticas em tempo real, tais como: número de estados, fator de ramificação e a taxa de aceitação (completamente corrigida para o modelo de Turing).
4. **Processamento**: Insira uma cadeia de teste no campo "Entrada manual" do painel direito e clique em **Processar Entrada**.
5. **Visualização**: Use o botão **Visualizar / Desenhar Diagrama** para renderizar dinamicamente o fluxo de estados em uma nova janela pop-up.

---

## 🤖 Nota de Geração por IA

O código e a estrutura lógica deste repositório foram gerados assistidos por Inteligência Artificial (utilizando o modelo de linguagem **Gemini Pro (versão 1.5)** da Google), passando posteriormente por um processo rigoroso de **revisão e validação manual** para garantia de integridade, robustez matemática e consistência das regras de transição.

Se você encontrar algum problema com as implementações desse repositório, por favor abra uma issue e eu tentarei resolver o mais rápido possível.

## Implementação futura

Já está previsto, para o futuro desse repositório, a adição de um modelo de Máquina de Vonn Neuman simples com linguagens de máquina e montagem para abordagem de modelos mais modernos de computação.