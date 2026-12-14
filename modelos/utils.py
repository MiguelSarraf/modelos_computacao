import numpy as np
import sounddevice as sd
import json
from typing import Any, Union

# Função descaradamente copiada de https://stackoverflow.com/a/76541869
def bip(freq, dur, a=0, d=0, s=1, r=0):
    t=np.arange(0,dur,1/44100)
    env=np.interp(t, [0, a, (a+d), dur-r, dur], [0, 1, s, s, 0])
    sound=np.sin(2*np.pi*freq*t)*env
    sd.play(sound, samplerate=44100)

def executar_testes(modelo: Any, caminho_testes_json: str, caminho_log_resultado: str = "log_testes.txt") -> float:
    """
    Executa uma suíte de testes descrita em um arquivo JSON sobre um modelo de computação fornecido.
    
    Parâmetros:
    - modelo: Instância de um dos modelos de computação (automato_finito, automato_pilha, maquina_mealy, maquina_moore, maquina_turing).
    - caminho_testes_json: Caminho para o JSON com a lista de testes. Cada teste deve ter:
        - "entrada": string de entrada para o modelo.
        - "resultado": booleano indicando se a cadeia deve ser aceita.
        - "saida" (opcional): string com a saída esperada para máquinas que geram saída.
    - caminho_log_resultado: Caminho do arquivo de texto onde o log detalhado será gravado.
    
    Retorna:
    - float: Porcentagem de acerto (0.0 a 100.0).
    """
    with open(caminho_testes_json, "r", encoding="utf-8") as f:
        testes = json.load(f)
    
    total_testes = len(testes)
    if total_testes == 0:
        return 0.0
    
    acertos = 0
    linhas_log = []
    
    # Identificação do tipo de modelo
    nome_modelo = modelo.__class__.__name__
    linhas_log.append(f"=== Relatório de Testes para o Modelo: {nome_modelo} ===\n")
    
    for i, teste in enumerate(testes, start=1):
        entrada = teste["entrada"]
        resultado_esperado = teste["resultado"]
        saida_esperada = teste.get("saida", None)
        
        # Processa a palavra no modelo
        resultado_obtido = modelo.processa(entrada)
        
        aceito_obtido = False
        saida_obtida = None
        
        # Tratamento do retorno de acordo com o tipo de modelo
        if nome_modelo in ["automato_finito", "automato_pilha"]:
            aceito_obtido = bool(resultado_obtido)
            
        elif nome_modelo in ["maquina_mealy", "maquina_moore"]:
            # Retornam a string de saída caso aceito, ou False caso rejeitado
            if resultado_obtido is not False:
                aceito_obtido = True
                saida_obtida = resultado_obtido
            else:
                aceito_obtido = False
                saida_obtida = None
                
        elif nome_modelo == "maquina_turing":
            # Retorna um par (aceito: bool, conteudo_fitas: List[str]) ou False
            if isinstance(resultado_obtido, (list, tuple)) and len(resultado_obtido) == 2:
                aceito_obtido = bool(resultado_obtido[0])
                # Pega apenas o conteúdo da primeira fita
                saida_obtida = resultado_obtido[1][0] if resultado_obtido[1] else ""
            else:
                aceito_obtido = False
                saida_obtida = None
        
        # Verificação do status do teste
        erro_detetado = False
        motivo_erro = []
        
        if aceito_obtido != resultado_esperado:
            erro_detetado = True
            motivo_erro.append(f"Aceitação incorreta (esperava {resultado_esperado}, obteve {aceito_obtido})")
            
        if saida_esperada is not None:
            # Se a cadeia era para ser rejeitada e não gera saída, o comportamento depende do esperado
            if saida_obtida != saida_esperada:
                erro_detetado = True
                motivo_erro.append(f"Saída incorreta (esperava '{saida_esperada}', obteve '{saida_obtida}')")
                
        if not erro_detetado:
            acertos += 1
            linhas_log.append(f"[OK] Teste {i}: Entrada '{entrada}' processada com sucesso.")
        else:
            linhas_log.append(f"[FALHA] Teste {i}: Entrada '{entrada}' falhou. Motivos: {'; '.join(motivo_erro)}")
            
    porcentagem_acerto = (acertos / total_testes) * 100
    
    linhas_log.append(f"\nResultado Final: {acertos}/{total_testes} acertos ({porcentagem_acerto:.2f}%)\n")
    
    # Gravação do Log
    with open(caminho_log_resultado, "w", encoding="utf-8") as f_log:
        f_log.write("\n".join(linhas_log))

    return porcentagem_acerto