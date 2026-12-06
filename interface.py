#!/usr/bin/env python3

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import os
import json
import csv

from modelos.automato_finito import automato_finito
from modelos.automato_pilha import automato_pilha
from modelos.maquina_mealy_moore import maquina_mealy, maquina_moore
from modelos.maquina_turing import maquina_turing

class AppModelosComputacao:
    def __init__(self, root):
        self.root = root
        self.root.title("Modelos de Computação")
        self.root.geometry("950x650")
        self.root.resizable(True, True)

        self.modelo_carregado = None
        self.tipo_modelo_selecionado = tk.StringVar(value="automato_finito")
        self.deterministico_var = tk.BooleanVar(value=True)
        self.caminho_arquivo_carregado = ""
        self.ultimo_log_caminho = "log_execucao_temp.csv"

        self.fonte_grande = ("Arial", 14, "bold")
        self.fonte_pequena = ("Arial", 12)
        self.fonte_entrada = ("Courier", 12)

        self._criar_layout()
        self._configurar_icone_janela()

    def _criar_layout(self):
        # Container principal com divisão esquerda/direita
        self.main_pane = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.main_pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # --- LADO ESQUERDO: CONFIGURAÇÃO E METADADOS ---
        self.frame_esquerdo = ttk.LabelFrame(self.main_pane, text="Configuração", padding=10)
        self.main_pane.add(self.frame_esquerdo, weight=1)

        ttk.Label(self.frame_esquerdo, text="Selecione o tipo de modelo:", font=self.fonte_grande).pack(anchor=tk.W, pady=(0, 5))

        modelos = [
            ("Autômato Finito (AFD/AFND)", "automato_finito"),
            ("Autômato com Pilha (APND)", "automato_pilha"),
            ("Máquina de Mealy", "maquina_mealy"),
            ("Máquina de Moore", "maquina_moore"),
            ("Máquina de Turing", "maquina_turing")
        ]

        for texto, valor in modelos:
            ttk.Radiobutton(
                self.frame_esquerdo,
                text=texto,
                value=valor,
                variable=self.tipo_modelo_selecionado,
                command=self._ao_alterar_tipo
            ).pack(anchor=tk.W, pady=2)

        self.chk_deterministico = ttk.Checkbutton(
            self.frame_esquerdo,
            text="Modo Estritamente Determinístico (Apenas Finito)",
            variable=self.deterministico_var
        )
        self.chk_deterministico.pack(anchor=tk.W, pady=(10, 10))

        self.btn_carregar = ttk.Button(
            self.frame_esquerdo,
            text="Carregar Arquivo JSON",
            command=self._carregar_arquivo_json
        )
        self.btn_carregar.pack(fill=tk.X, pady=(5, 10))

        # Área de Informações Detalhadas do Modelo
        self.frame_info = ttk.LabelFrame(self.frame_esquerdo, text="Informações do Modelo Carregado", padding=10)
        self.frame_info.pack(fill=tk.BOTH, expand=True, pady=(5, 0))

        self.lbl_info_arquivo = ttk.Label(self.frame_info, text="Arquivo: Nenhum", font=self.fonte_pequena)
        self.lbl_info_arquivo.pack(anchor=tk.W, pady=2)

        self.lbl_info_estados = ttk.Label(self.frame_info, text="Número de Estados: -", font=self.fonte_pequena)
        self.lbl_info_estados.pack(anchor=tk.W, pady=2)

        self.lbl_info_ramificacao = ttk.Label(self.frame_info, text="Fator de Ramificação: -", font=self.fonte_pequena)
        self.lbl_info_ramificacao.pack(anchor=tk.W, pady=2)

        self.lbl_info_aceitacao = ttk.Label(self.frame_info, text="Taxa de Aceitação: -", font=self.fonte_pequena)
        self.lbl_info_aceitacao.pack(anchor=tk.W, pady=2)

        # --- LADO DIREITO: APLICAÇÃO ---
        self.frame_direito = ttk.LabelFrame(self.main_pane, text="Execução", padding=10)
        self.main_pane.add(self.frame_direito, weight=1)

        ttk.Label(self.frame_direito, text="Entrada manual:", font=self.fonte_grande).pack(anchor=tk.W, pady=(0, 5))

        self.txt_entrada = ttk.Entry(self.frame_direito, font=self.fonte_entrada)
        self.txt_entrada.pack(fill=tk.X, pady=(0, 10))
        self.txt_entrada.insert(0, "")

        self.btn_processar = ttk.Button(
            self.frame_direito,
            text="Processar Entrada",
            command=self._processar_entrada,
            state=tk.DISABLED
        )
        self.btn_processar.pack(fill=tk.X, pady=5)

        self.btn_desenhar = ttk.Button(
            self.frame_direito,
            text="Visualizar / Desenhar Diagrama",
            command=self._desenhar_diagrama,
            state=tk.DISABLED
        )
        self.btn_desenhar.pack(fill=tk.X, pady=5)

        # Container inferior para botões de controle global como Fechar no canto inferior direito
        self.frame_botoes_inferior = ttk.Frame(self.frame_direito)
        self.frame_botoes_inferior.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))

        self.btn_fechar = ttk.Button(
            self.frame_botoes_inferior,
            text="Fechar",
            command=self.root.destroy
        )
        self.btn_fechar.pack(side=tk.RIGHT, padx=5, pady=5)

    def _obter_caminho_logo(self):
        caminho = os.path.join(os.environ.get("MODECOMP_PATH"), "logo.png")
        if os.path.exists(caminho):
            return caminho
        print(f"Não encontrei o logo em {caminho}")
        return None

    def _configurar_icone_janela(self):
        logo_encontrado = self._obter_caminho_logo()
        if logo_encontrado:
            try:
                img_icone = Image.open(logo_encontrado)
                # Redimensiona para um tamanho de ícone padrão (ex: 32x32) para evitar BadLength no X11
                img_icone = img_icone.resize((32, 32), Image.Resampling.LANCZOS)
                self.app_icon = ImageTk.PhotoImage(img_icone)
                self.root.iconphoto(True, self.app_icon)
            except Exception:
                pass

    def _ao_alterar_tipo(self):
        tipo = self.tipo_modelo_selecionado.get()
        if tipo == "automato_finito":
            self.chk_deterministico.configure(state=tk.NORMAL)
        else:
            self.chk_deterministico.configure(state=tk.DISABLED)

    def _calcular_metricas(self, tipo):
        modelo = self.modelo_carregado
        if not modelo:
            return

        # 1. Número de estados
        qtd_estados = len(modelo.Q)

        # 2. Fator de ramificação (máximo de transições saindo de um mesmo estado)
        fator_max = 0
        if tipo == "automato_finito":
            for q, trans in modelo.delta.items():
                count = 0
                for simbolo, destinos in trans.items():
                    if modelo.deterministico:
                        count += 1
                    else:
                        count += len(destinos) if isinstance(destinos, (list, set)) else 1
                fator_max = max(fator_max, count)
        elif tipo == "automato_pilha":
            for q, trans_entrada in modelo.delta.items():
                count = 0
                for sigma, trans_pilha in trans_entrada.items():
                    for topo, destinos in trans_pilha.items():
                        count += len(destinos)
                fator_max = max(fator_max, count)
        elif tipo in ["maquina_mealy", "maquina_moore"]:
            for q, trans in modelo.delta.items():
                fator_max = max(fator_max, len(trans))
        elif tipo == "maquina_turing":
            def conta_destinos(sub_dict, nivel):
                if nivel == modelo.num_fitas:
                    return len(sub_dict) if isinstance(sub_dict, (list, set)) else 1
                total = 0
                if isinstance(sub_dict, dict):
                    for k, v in sub_dict.items():
                        total += conta_destinos(v, nivel + 1)
                return total
            for q, trans in modelo.delta.items():
                fator_max = max(fator_max, conta_destinos(trans, 0))

        # 3. Taxa de aceitação
        taxa_aceitacao = 0.0
        if tipo in ["automato_finito", "automato_pilha", "maquina_mealy", "maquina_moore"]:
            estados_finais = getattr(modelo, "F", set())
            nomes_finais = {f[0] if isinstance(f, tuple) else f for f in estados_finais}
            taxa_aceitacao = (len(nomes_finais) / qtd_estados) * 100 if qtd_estados > 0 else 0.0
        elif tipo == "maquina_turing":
            # Número de estados que possuem transições direcionadas para 'q_aceita'
            estados_que_levam_ao_aceite = set()

            def busca_recursiva_aceite(sub_dict, nivel, estado_origem):
                if nivel == modelo.num_fitas:
                    destinos = sub_dict if isinstance(sub_dict, (list, set)) else [sub_dict]
                    for dest in destinos:
                        if isinstance(dest, (tuple, list)) and len(dest) > 0 and dest[0] == "q_aceita":
                            estados_que_levam_ao_aceite.add(estado_origem)
                else:
                    if isinstance(sub_dict, dict):
                        for k, v in sub_dict.items():
                            busca_recursiva_aceite(v, nivel + 1, estado_origem)

            for q, trans in modelo.delta.items():
                busca_recursiva_aceite(trans, 0, q)

            # Retiramos 2 de qtd_estados para desconsiderar q_aceita e q_rejeita da conta
            taxa_aceitacao = (len(estados_que_levam_ao_aceite) / (qtd_estados - 2)) * 100 if qtd_estados > 0 else 0.0

        nome_exibicao = os.path.basename(self.caminho_arquivo_carregado)
        self.lbl_info_arquivo.configure(text=f"Arquivo: {nome_exibicao}")
        self.lbl_info_estados.configure(text=f"Número de Estados: {qtd_estados}")
        self.lbl_info_ramificacao.configure(text=f"Fator de Ramificação: {fator_max}")
        self.lbl_info_aceitacao.configure(text=f"Taxa de Aceitação: {taxa_aceitacao:.1f}%")

    def _carregar_arquivo_json(self):
        tipo = self.tipo_modelo_selecionado.get()
        caminho = filedialog.askopenfilename(
            title="Selecione o arquivo JSON do modelo",
            filetypes=[("Arquivos JSON", "*.json"), ("Todos os arquivos", "*.*")]
        )

        if not caminho:
            return

        try:
            if tipo == "automato_finito":
                det = self.deterministico_var.get()
                self.modelo_carregado = automato_finito.carrega_json(caminho, deterministico=det)
            elif tipo == "automato_pilha":
                self.modelo_carregado = automato_pilha.carrega_json(caminho)
            elif tipo == "maquina_mealy":
                self.modelo_carregado = maquina_mealy.carrega_json(caminho)
            elif tipo == "maquina_moore":
                self.modelo_carregado = maquina_moore.carrega_json(caminho)
            elif tipo == "maquina_turing":
                self.modelo_carregado = maquina_turing.carrega_json(caminho)

            self.caminho_arquivo_carregado = caminho
            self._calcular_metricas(tipo)
            self.btn_processar.configure(state=tk.NORMAL)
            self.btn_desenhar.configure(state=tk.NORMAL)
            messagebox.showinfo("Sucesso", "Modelo carregado com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro ao Carregar", f"Não foi possível instanciar o modelo:\n{str(e)}")
            self.btn_processar.configure(state=tk.DISABLED)
            self.btn_desenhar.configure(state=tk.DISABLED)
            self.modelo_carregado = None

    def _mostrar_popup_aceitacao(self, mensagem_texto):
        popup_res = tk.Toplevel(self.root)
        popup_res.title("Status do Processamento")
        popup_res.geometry("400x180")
        popup_res.resizable(False, False)

        # Tenta aplicar também o ícone para o pop-up secundário
        logo_encontrado = self._obter_caminho_logo()
        if logo_encontrado and hasattr(self, "app_icon"):
            try:
                popup_res.iconphoto(False, self.app_icon)
            except Exception:
                pass

        lbl = ttk.Label(popup_res, text=mensagem_texto, font=("Arial", 10), wraplength=360, justify=tk.CENTER)
        lbl.pack(pady=20, padx=20)

        def baixar_log():
            destino_log = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("Arquivo CSV", "*.csv")],
                title="Salvar Log de Execução"
            )
            if destino_log:
                try:
                    if os.path.exists(self.ultimo_log_caminho):
                        os.replace(self.ultimo_log_caminho, destino_log)
                        messagebox.showinfo("Salvo", "Log exportado com sucesso!")
                    else:
                        messagebox.showwarning("Aviso", "Nenhum log disponível para exportar.")
                except Exception as ex:
                    messagebox.showerror("Erro", f"Erro ao salvar log: {str(ex)}")
                popup_res.destroy()

        btn_frame = ttk.Frame(popup_res)
        btn_frame.pack(fill=tk.X, pady=10)

        btn_log = ttk.Button(btn_frame, text="Baixar Log (.csv)", command=baixar_log)
        btn_log.pack(side=tk.LEFT, padx=(50, 10), expand=True, fill=tk.X)

        btn_fechar = ttk.Button(btn_frame, text="OK", command=popup_res.destroy)
        btn_fechar.pack(side=tk.RIGHT, padx=(10, 50), expand=True, fill=tk.X)

    def _processar_entrada(self):
        if not self.modelo_carregado:
            messagebox.showwarning("Aviso", "Nenhum modelo carregado.")
            return

        entrada = self.txt_entrada.get()
        tipo = self.tipo_modelo_selecionado.get()
        caminho_log = self.ultimo_log_caminho

        if os.path.exists(caminho_log):
            try:
                os.remove(caminho_log)
            except Exception:
                pass

        try:
            resultado = self.modelo_carregado.processa(entrada, log=caminho_log)

            if tipo in ["automato_finito", "automato_pilha"]:
                if resultado:
                    self._mostrar_popup_aceitacao(f"A entrada '{entrada}' foi ACEITA!")
                else:
                    messagebox.showwarning("Resultado", f"A entrada '{entrada}' foi REJEITADA!")

            elif tipo in ["maquina_mealy", "maquina_moore"]:
                if resultado is not False:
                    self._mostrar_popup_aceitacao(f"A entrada foi ACEITA!\n\nSaída gerada: {resultado}")
                else:
                    messagebox.showwarning("Resultado", f"A entrada '{entrada}' foi REJEITADA!")

            elif tipo == "maquina_turing":
                if resultado is not False:
                    fita_str = "\n".join([f"Fita {i+1}: {conteudo}" for i, conteudo in enumerate(resultado)])
                    self._mostrar_popup_aceitacao(f"A entrada foi ACEITA!\n\nConteúdo final das fitas:\n{fita_str}")
                else:
                    messagebox.showwarning("Resultado", f"A entrada '{entrada}' foi REJEITADA!")

        except Exception as e:
            messagebox.showerror("Erro no Processamento", f"Ocorreu um erro ao processar a palavra:\n{str(e)}")

    def _desenhar_diagrama(self):
        if not self.modelo_carregado:
            return

        try:
            nome_arquivo_temp = "diagrama_temp"
            caminho_gerado = self.modelo_carregado.desenha(nome_arquivo=nome_arquivo_temp)

            # Criar popup para visualização
            popup = tk.Toplevel(self.root)
            popup.title("Visualização do Diagrama")
            
            # Tenta aplicar também o ícone para o pop-up do diagrama
            if hasattr(self, "app_icon"):
                try:
                    popup.iconphoto(False, self.app_icon)
                except Exception:
                    pass

            img = Image.open(caminho_gerado)
            max_w, max_h = 700, 500
            img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)

            img_tk = ImageTk.PhotoImage(img)

            lbl_img = ttk.Label(popup, image=img_tk)
            lbl_img.image = img_tk
            lbl_img.pack(padx=10, pady=10)

            def salvar_como():
                destino = filedialog.asksaveasfilename(
                    defaultextension=".png",
                    filetypes=[("Imagem PNG", "*.png")],
                    title="Salvar Diagrama"
                )
                if destino:
                    os.replace(caminho_gerado, destino)
                    messagebox.showinfo("Salvo", "Diagrama salvo com sucesso!")
                    popup.destroy()

            btn_salvar = ttk.Button(popup, text="Salvar Imagem", command=salvar_como)
            btn_salvar.pack(pady=(0, 10))

        except Exception as e:
            messagebox.showerror("Erro ao Gerar Imagem", f"Não foi possível renderizar o diagrama:\n{str(e)}")

# Para executar localmente, remova os comentários abaixo:
if __name__ == "__main__":
    root = tk.Tk()
    app = AppModelosComputacao(root)
    root.mainloop()
