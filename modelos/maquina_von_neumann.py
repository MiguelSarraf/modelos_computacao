from typing import Dict, Optional, Union, List
import json
import csv
import sys
import time

from .utils import bip

class DispositivoEntrada:
    def __init__(self, tipo: str, caminho_arquivo: Optional[str] = None) -> None:
        # tipo: "teclado" ou "arquivo"
        assert tipo != "arquivo" or caminho_arquivo is not None, "Arquivos devem ter caminhos"
        self.tipo = tipo
        self.caminho_arquivo = caminho_arquivo
        self.buffer_teclado = ""
        self.ponteiro_arquivo = 0

    def ler_2bytes(self) -> int:
        caracteres = ""
        if self.tipo == "teclado":
            while len(self.buffer_teclado) < 2:
                nova_entrada = input("Entrada MVN (Teclado): ")
                self.buffer_teclado += nova_entrada + "\n"
            caracteres = self.buffer_teclado[:2]
            self.buffer_teclado = self.buffer_teclado[2:]
        elif self.tipo == "arquivo" and self.caminho_arquivo:
            try:
                with open(self.caminho_arquivo, "rb") as f:
                    conteudo = f.read()
                caracteres = conteudo[self.ponteiro_arquivo : self.ponteiro_arquivo + 2]
                self.ponteiro_arquivo += len(caracteres)
            except Exception as e:
                print(f"Erro ao ler arquivo de dispositivo: {e}")

        caracteres = caracteres.ljust(2, b"\x00")
        byte1 = caracteres[0] & 0xFF
        byte2 = caracteres[1] & 0xFF
        return (byte1 << 8) | byte2

    def reiniciar_buffer(self) -> None:
        self.buffer_teclado = ""
        self.ponteiro_arquivo = 0


class DispositivoSaida:
    def __init__(self, tipo: str, caminho_arquivo: Optional[str] = None, tempo_execucao: Optional[str] = None) -> None:
        # tipo: "tela", "arquivo" ou "som"
        assert tipo != "arquivo" or caminho_arquivo is not None, "Arquivos devem ter caminhos"
        assert tipo != "som" or tempo_execucao is not None, "Sons devem ter tempos de execução"
        self.tipo = tipo
        self.caminho_arquivo = caminho_arquivo
        self.tempo_execucao = float(tempo_execucao)

    def escrever(self, valor_ac: int) -> None:
        byte1 = (valor_ac >> 8) & 0xFF
        byte2 = valor_ac & 0xFF

        caracteres = ""
        if byte1 != 0:
            caracteres += chr(byte1)
        if byte2 != 0:
            caracteres += chr(byte2)

        if self.tipo == "tela":
            sys.stdout.write(caracteres)
            sys.stdout.flush()
        elif self.tipo == "arquivo" and self.caminho_arquivo:
            try:
                with open(self.caminho_arquivo, "a", encoding="utf-8") as f:
                    f.write(caracteres)
            except Exception as e:
                print(f"Erro ao gravar no dispositivo de arquivo: {e}")
        elif self.tipo == "som":
            try:
                bip(valor_ac, self.tempo_execucao)
                time.sleep(self.tempo_execucao)
            except Exception as e:
                print(f"Erro ao reproduzir áudio (bip): {e}")


class maquina_von_neumann:
    def __init__(
        self,
        memoria: Dict[int, int],
        profundidade_maxima: int = 1000,
        dispositivos: Optional[Dict[int, Union[DispositivoEntrada, DispositivoSaida]]] = None
    ) -> None:
        self.profundidade_maxima = profundidade_maxima
        # Inicializa a memória com 0x0 para posições não fornecidas (limite 0xFFF)
        self.memoria = {indice: 0x0 for indice in range(0xFFF + 1)}
        for endereco, valor in memoria.items():
            if 0 <= endereco <= 0xFFF:
                self.memoria[endereco] = valor

        self.dispositivos = dispositivos if dispositivos is not None else {}

        # Registradores inicializados com 0
        self.CI = 0  # Contador de Instruções
        self.EM = 0  # Endereço de Memória
        self.DM = 0  # Dado da Memória
        self.RI = 0  # Registrador de Instruções
        self.CO = 0  # Código da Operação
        self.OO = 0  # Operando da Operação
        self.AC = 0  # Acumulador

        self.valida_parametros()

    def valida_parametros(self) -> None:
        # Garante que todos os valores de entrada na memória cabem em 1 byte
        for endereco, valor in self.memoria.items():
            assert 0 <= valor <= 0xFF, f"Valor {valor} no endereço {endereco} excede 1 byte (0xFF)"
        assert self.profundidade_maxima > 0, "A profundidade máxima deve ser maior que zero."

    def ler_memoria_2bytes(self, endereco: int) -> int:
        # Lê dois bytes consecutivos e os combina em um valor de 16 bits (2 bytes)
        byte1 = self.memoria.get(endereco, 0x0)
        byte2 = self.memoria.get((endereco + 1) & 0xFFF, 0x0)
        return (byte1 << 8) | byte2

    def escrever_memoria_2bytes(self, endereco: int, valor: int) -> None:
        # Limita o valor a 2 bytes (16 bits)
        valor = valor & 0xFFFF
        byte1 = (valor >> 8) & 0xFF
        byte2 = valor & 0xFF
        self.memoria[endereco] = byte1
        self.memoria[(endereco + 1) & 0xFFF] = byte2

    def ula(self, operacao: str, operando1: int, operando2: int = 0) -> int:
        # Operacionaliza os cálculos da ULA e tratamento de sinal para inteiros de 16 bits
        def para_inteiro_com_sinal_16(valor_sem_sinal):
            valor_sem_sinal = valor_sem_sinal & 0xFFFF
            return valor_sem_sinal - 0x10000 if valor_sem_sinal >= 0x8000 else valor_sem_sinal

        valor1 = para_inteiro_com_sinal_16(operando1)
        valor2 = para_inteiro_com_sinal_16(operando2)

        if operacao == '+':
            resultado = valor1 + valor2
            return resultado & 0xFFFF
        elif operacao == '-':
            resultado = valor1 - valor2
            return resultado & 0xFFFF
        elif operacao == '*':
            resultado = valor1 * valor2
            return resultado & 0xFFFF
        elif operacao == '/':
            if valor2 == 0:
                raise ZeroDivisionError("Divisão por zero na ULA")
            resultado = int(valor1 / valor2)
            return resultado & 0xFFFF
        elif operacao == '==0':
            # Retorna 1 se for igual a zero, caso contrário retorna 0
            return 1 if valor1 == 0 else 0
        elif operacao == '<0':
            # Retorna 1 se for menor que zero, caso contrário retorna 0
            return 1 if valor1 < 0 else 0
        else:
            raise ValueError(f"Operação inválida na ULA: {operacao}")

    def aquisicao(self) -> None:
        self.EM = self.CI
        self.DM = self.ler_memoria_2bytes(self.EM)
        self.RI = self.DM

        # Separa RI: primeiro nibble para CO (4 bits) e restante para OO (12 bits)
        self.CO = (self.RI >> 12) & 0xF
        self.OO = self.RI & 0xFFF

        # Atualiza CI
        if self.CO in (0x0, 0xA):
            self.CI = self.OO
        elif self.CO == 0x1 and self.ula('==0', self.AC) == 1:
            self.CI = self.OO
        elif self.CO == 0x2 and self.ula('<0', self.AC) == 1:
            self.CI = self.OO
        elif self.CO == 0xB:
            self.EM = self.OO
            self.DM = self.ler_memoria_2bytes(self.EM)
            self.CI = self.DM & 0xFFF
        else:
            self.CI = (self.CI + 2) & 0xFFF

    def etapa_memoria(self) -> None:
        if self.CO in (0x4, 0x5, 0x6, 0x7, 0x8):
            self.EM = self.OO
            self.DM = self.ler_memoria_2bytes(self.EM)
        elif self.CO == 0x9:
            self.EM = self.OO
            self.DM = self.AC
            self.escrever_memoria_2bytes(self.EM, self.DM)
        elif self.CO == 0xA:
            self.EM = self.OO
            self.DM = (self.CI + 2) & 0xFFF
            self.escrever_memoria_2bytes(self.EM, self.DM)

    def operacao(self) -> bool:
        if self.CO == 0x3:
            self.AC = self.OO
        elif self.CO == 0x4:
            self.AC = self.ula('+', self.AC, self.DM)
        elif self.CO == 0x5:
            self.AC = self.ula('-', self.AC, self.DM)
        elif self.CO == 0x6:
            self.AC = self.ula('*', self.AC, self.DM)
        elif self.CO == 0x7:
            self.AC = self.ula('/', self.AC, self.DM)
        elif self.CO == 0x8:
            self.AC = self.DM
        elif self.CO == 0xC:
            return False
        elif self.CO == 0xD:
            dispositivo = self.dispositivos.get(self.OO)
            if isinstance(dispositivo, DispositivoEntrada):
                self.AC = dispositivo.ler_2bytes()
            else:
                raise ValueError(f"Dispositivo de entrada com ID {self.OO} não configurado.")
        elif self.CO == 0xE:
            dispositivo = self.dispositivos.get(self.OO)
            if isinstance(dispositivo, DispositivoSaida):
                dispositivo.escrever(self.AC)
            else:
                raise ValueError(f"Dispositivo de saída com ID {self.OO} não configurado.")
        elif self.CO == 0xF:
            if self.OO == 0x00E:
                erros = {
                    0x0: "DivisaoPorZero",
                    0x1: "ProcessoTravado",
                    0x2: "ParametroInvalido"
                }
                erro_msg = erros.get(self.AC, "ErroDesconhecido")
                print(f"[ERRO SO] Parada da máquina por erro detectado: {erro_msg}")
                raise RuntimeError(erro_msg)
            else:
                raise NotImplementedError(f"Função especial {hex(self.OO)} não implementada.")
        return True

    def processa(self, log: Optional[str] = None) -> None:
        instrucoes_executadas = 0
        executando = True
        historico_ciclos = []

        if log is not None:
            historico_ciclos.append({
                "Ciclo": instrucoes_executadas,
                "CI": f"{self.CI:04X}",
                "EM": f"{self.EM:04X}",
                "DM": f"{self.DM:04X}",
                "RI": f"{self.RI:04X}",
                "CO": f"{self.CO:04X}",
                "OO": f"{self.OO:04X}",
                "AC": f"{self.AC:04X}"
            })

        try:
            while executando and instrucoes_executadas < self.profundidade_maxima:
                # Captura o estado dos registradores antes do ciclo se iniciar
                self.aquisicao()
                self.etapa_memoria()
                executando = self.operacao()
                instrucoes_executadas += 1

                if log is not None:
                    historico_ciclos.append({
                        "Ciclo": instrucoes_executadas,
                        "CI": f"{self.CI:04X}",
                        "EM": f"{self.EM:04X}",
                        "DM": f"{self.DM:04X}",
                        "RI": f"{self.RI:04X}",
                        "CO": f"{self.CO:04X}",
                        "OO": f"{self.OO:04X}",
                        "AC": f"{self.AC:04X}"
                    })
        except Exception as erro_msg:
            # Garante a gravação do log mesmo em caso de erro fatal/chamada de sistema de erro
            if log is not None and historico_ciclos:
                with open(log, mode="w", encoding="utf-8", newline="") as f:
                    escritor = csv.DictWriter(f, fieldnames=["Ciclo", "CI", "EM", "DM", "RI", "CO", "OO", "AC"])
                    escritor.writeheader()
                    for r in historico_ciclos:
                        escritor.writerow(r)
                    f.write(f"[ERRO SO] Parada da máquina por erro detectado: {erro_msg}")
            raise erro_msg

        if log is not None and historico_ciclos:
            with open(log, mode="w", encoding="utf-8", newline="") as f:
                escritor = csv.DictWriter(f, fieldnames=["Ciclo", "CI", "EM", "DM", "RI", "CO", "OO", "AC"])
                escritor.writeheader()
                for r in historico_ciclos:
                    escritor.writerow(r)

    def exportar_memoria(self, caminho_arquivo: str, tipo: str = "csv", inicio: int = 0x000, fim: int = 0xFFF) -> None:
        # Garante que os limites estejam dentro da faixa da memória
        inicio = max(0, min(inicio, 0xFFF))
        fim = max(0, min(fim, 0xFFF))

        assert inicio <= fim, "O início deve ser menor ou igual ao fim."

        if tipo == "json":
            copia_memoria = {
                f"0x{end:3X}": f"0x{self.memoria[end]:02X}"
                for end in range(inicio, fim + 1)
            }
            with open(caminho_arquivo, mode="w", encoding="utf-8") as f:
                json.dump(copia_memoria, f, indent=4)
        else:
            # Formato CSV com representação matricial de 16 colunas
            cabecalho = ["Linha"] + [f"0x{col:X}" for col in range(16)]
            with open(caminho_arquivo, mode="w", encoding="utf-8", newline="") as f:
                escritor = csv.writer(f)
                escritor.writerow(cabecalho)

                primeira_linha = inicio >> 4
                ultima_linha = fim >> 4

                for linha in range(primeira_linha, ultima_linha + 1):
                    nome_linha = f"0x{linha:02X}"
                    linha_dados = [nome_linha]
                    for col in range(16):
                        endereco = (linha << 4) | col
                        if inicio <= endereco <= fim:
                            valor = self.memoria.get(endereco, 0x0)
                            linha_dados.append(f"0x{valor:02X}")
                        else:
                            linha_dados.append("")
                    escritor.writerow(linha_dados)

    def reiniciar_dispositivos(self) -> None:
        for dispositivo in self.dispositivos.values():
            if isinstance(dispositivo, DispositivoEntrada):
                dispositivo.reiniciar_buffer()

    def num_estados(self) -> None:
        return None

    def fator_ramificacao(self) -> None:
        return None

    def taxa_aceitacao(self) -> None:
        return None

    @classmethod
    def carrega_json(cls, caminho_arquivo: str) -> "maquina_von_neumann":
        with open(caminho_arquivo, 'r', encoding='utf-8') as arquivo:
            dados = json.load(arquivo)

        profundidade_maxima = dados.get("profundidade_maxima", 1000)
        dados_memoria = dados.get("memoria", {})

        memoria_convertida = {}
        for str_endereco, valor_cru in dados_memoria.items():
            # Converte chaves hexadecimais ou decimais sem usar strip("0x") que quebra zeros
            endereco = int(str_endereco, 16)

            # Converte também o valor se for uma string hexadecimal
            valor = int(valor_cru, 16)

            # Se for carregamento de 2 bytes por endereço, quebramos em dois endereços de 1 byte consecutivos
            byte1 = (valor >> 8) & 0xFF
            byte2 = valor & 0xFF
            memoria_convertida[endereco] = byte1
            memoria_convertida[(endereco + 1) & 0xFFF] = byte2

        # Carregamento dinâmico de dispositivos de E/S do JSON
        dados_dispositivos = dados.get("dispositivos", {})
        dispositivos_mapeados = {}

        for str_id, config in dados_dispositivos.items():
            id_dispositivo = int(str_id)
            funcao = config.get("funcao")
            tipo = config.get("tipo")
            caminho = config.get("caminho")
            tempo_execucao = config.get("tempo", 0.2)

            if funcao == "entrada":
                dispositivos_mapeados[id_dispositivo] = DispositivoEntrada(tipo=tipo, caminho_arquivo=caminho)
            elif funcao == "saida":
                dispositivos_mapeados[id_dispositivo] = DispositivoSaida(tipo=tipo, caminho_arquivo=caminho, tempo_execucao=tempo_execucao)

        return cls(
            memoria=memoria_convertida,
            profundidade_maxima=profundidade_maxima,
            dispositivos=dispositivos_mapeados
        )
