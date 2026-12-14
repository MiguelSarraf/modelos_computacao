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
from modelos.maquina_von_neumann import maquina_von_neumann
from modelos.utils import executar_testes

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
        self.ultimo_log_testes_temp = "log_testes_temp.txt"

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
            ("Máquina de Turing", "maquina_turing"),
            ("Máquina de Von Neumann (MVN)", "maquina_von_neumann")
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

        self.lbl_entrada_titulo = ttk.Label(self.frame_direito, text="Entrada manual:", font=self.fonte_grande)
        self.lbl_entrada_titulo.pack(anchor=tk.W, pady=(0, 5))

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

        # Novo Botão de Execução de Testes em Lote
        self.btn_testar_lote = ttk.Button(
            self.frame_direito,
            text="Executar Testes em Lote",
            command=self._executar_testes_lote,
            state=tk.DISABLED
        )
        self.btn_testar_lote.pack(fill=tk.X, pady=5)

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
        caminho = os.path.join(os.environ.get("MODECOMP_PATH", "."), "logo.png")
        if os.path.exists(caminho):
            return caminho
        print(f"Não encontrei o logo em {caminho}")
        return None

    def _configurar_icone_janela(self):
        logo_encontrado = self._obter_caminho_logo()
        if logo_encontrado:
            try:
                img_icone = Image.open(logo_encontrado)
                img_icone = img_icone.resize((32, 32), Image.Resampling.LANCZOS)
                self.app_icon = ImageTk.PhotoImage(img_icone)
                self.root.iconphoto(True, self.app_icon)
            except Exception:
                pass

    def _ao_alterar_tipo(self):
        tipo = self.tipo_modelo_selecionado.get()
        if tipo == "automato_finito":
            self.chk_deterministico.configure(state=tk.NORMAL)
            self.txt_entrada.configure(state=tk.NORMAL)
            self.lbl_entrada_titulo.configure(text="Entrada manual:")
            self.btn_desenhar.configure(state=tk.NORMAL if self.modelo_carregado else tk.DISABLED)
            self.btn_testar_lote.configure(state=tk.NORMAL if self.modelo_carregado else tk.DISABLED)
        elif tipo == "maquina_von_neumann":
            self.chk_deterministico.configure(state=tk.DISABLED)
            self.txt_entrada.delete(0, tk.END)
            self.txt_entrada.configure(state=tk.DISABLED)
            self.lbl_entrada_titulo.configure(text="Entrada manual:")
            self.btn_desenhar.configure(state=tk.DISABLED)
            self.btn_testar_lote.configure(state=tk.DISABLED)
        else:
            self.chk_deterministico.configure(state=tk.DISABLED)
            self.txt_entrada.configure(state=tk.NORMAL)
            self.lbl_entrada_titulo.configure(text="Entrada manual:")
            self.btn_desenhar.configure(state=tk.NORMAL if self.modelo_carregado else tk.DISABLED)
            self.btn_testar_lote.configure(state=tk.NORMAL if self.modelo_carregado else tk.DISABLED)

    def _calcular_metricas(self, tipo):
        modelo = self.modelo_carregado
        if not modelo:
            return

        nome_exibicao = os.path.basename(self.caminho_arquivo_carregado)
        self.lbl_info_arquivo.configure(text=f"Arquivo: {nome_exibicao}")

        if tipo == "maquina_von_neumann":
            self.lbl_info_estados.configure(text="Número de Estados: -")
            self.lbl_info_ramificacao.configure(text="Fator de Ramificação: -")
            self.lbl_info_aceitacao.configure(text="Taxa de Aceitação: -")
        else:
            qtd_estados = modelo.num_estados()
            fator_max = modelo.fator_ramificacao()
            taxa_aceitacao = modelo.taxa_aceitacao()

            self.lbl_info_estados.configure(text=f"Número de Estados: {qtd_estados}")
            self.lbl_info_ramificacao.configure(text=f"Fator de Ramificação: {fator_max}")
            if taxa_aceitacao is not None:
                self.lbl_info_aceitacao.configure(text=f"Taxa de Aceitação: {taxa_aceitacao:.1f}%")
            else:
                self.lbl_info_aceitacao.configure(text="Taxa de Aceitação: -")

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
            elif tipo == "maquina_von_neumann":
                self.modelo_carregado = maquina_von_neumann.carrega_json(caminho)

            self.caminho_arquivo_carregado = caminho
            self._calcular_metricas(tipo)
            self.btn_processar.configure(state=tk.NORMAL)
            if tipo == "maquina_von_neumann":
                self.btn_desenhar.configure(state=tk.DISABLED)
                self.btn_testar_lote.configure(state=tk.DISABLED)
            else:
                self.btn_desenhar.configure(state=tk.NORMAL)
                self.btn_testar_lote.configure(state=tk.NORMAL)
            messagebox.showinfo("Sucesso", "Modelo carregado com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro ao Carregar", f"Não foi possível instanciar o modelo:\n{str(e)}")
            self.btn_processar.configure(state=tk.DISABLED)
            self.btn_desenhar.configure(state=tk.DISABLED)
            self.btn_testar_lote.configure(state=tk.DISABLED)
            self.modelo_carregado = None

    def _mostrar_popup_aceitacao(self, mensagem_texto):
        popup_res = tk.Toplevel(self.root)
        popup_res.title("Status do Processamento")
        popup_res.geometry("400x250")
        popup_res.resizable(False, False)

        logo_encontrado = self._obter_caminho_logo()
        if logo_encontrado and hasattr(self, "app_icon"):
            try:
                popup_res.iconphoto(False, self.app_icon)
            except Exception:
                pass

        lbl = ttk.Label(popup_res, text=mensagem_texto, font=self.fonte_pequena, wraplength=360, justify=tk.CENTER)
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

    def _executar_testes_lote(self):
        if not self.modelo_carregado:
            messagebox.showwarning("Aviso", "Carregue um modelo antes de testar.")
            return
        
        caminho_teste_json = filedialog.askopenfilename(
            title="Selecione o arquivo de testes JSON",
            filetypes=[("Arquivos de Teste", "*.test"),("Arquivos de Teste", "*.json"), ("Todos os arquivos", "*.*")]
        )
        if not caminho_teste_json:
            return
            
        try:
            taxa_acerto = executar_testes(self.modelo_carregado, caminho_teste_json, self.ultimo_log_testes_temp)
            self._mostrar_modal_resultados_testes(taxa_acerto)
        except Exception as e:
            messagebox.showerror("Erro nos Testes", f"Falha ao executar suíte de testes:\n{str(e)}")

    def _mostrar_modal_resultados_testes(self, taxa_acerto):
        modal = tk.Toplevel(self.root)
        modal.title("Resultado dos Testes em Lote")
        modal.geometry("380x200")
        modal.resizable(False, False)
        
        if hasattr(self, "app_icon"):
            try:
                modal.iconphoto(False, self.app_icon)
            except Exception:
                pass
                
        lbl_txt = f"Os testes foram finalizados!\n\nPontuação obtida: {taxa_acerto:.2f}% de acertos."
        lbl = ttk.Label(modal, text=lbl_txt, font=self.fonte_pequena, wraplength=340, justify=tk.CENTER)
        lbl.pack(pady=25, padx=20)
        
        def salvar_log_testes():
            destino = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Arquivo de Log", "*.txt")],
                title="Salvar Log Detalhado dos Testes"
            )
            if destino:
                try:
                    if os.path.exists(self.ultimo_log_testes_temp):
                        os.replace(self.ultimo_log_testes_temp, destino)
                        messagebox.showinfo("Sucesso", "Log de testes exportado com sucesso!")
                    else:
                        messagebox.showwarning("Aviso", "Arquivo de log temporário não encontrado.")
                except Exception as ex:
                    messagebox.showerror("Erro", f"Erro ao exportar log: {str(ex)}")
                modal.destroy()
                
        btn_frame = ttk.Frame(modal)
        btn_frame.pack(fill=tk.X, side=tk.BOTTOM, pady=15)
        
        btn_salvar = ttk.Button(btn_frame, text="Salvar Log", command=salvar_log_testes)
        btn_salvar.pack(side=tk.LEFT, padx=(30, 10), expand=True, fill=tk.X)
        
        btn_fechar = ttk.Button(btn_frame, text="Fechar", command=modal.destroy)
        btn_fechar.pack(side=tk.RIGHT, padx=(10, 30), expand=True, fill=tk.X)

    def _mostrar_popup_mvn(self):
        popup_mvn = tk.Toplevel(self.root)
        popup_mvn.title("Painel de Controle MVN")
        popup_mvn.geometry("540x500")
        popup_mvn.resizable(True, True)

        logo_encontrado = self._obter_caminho_logo()
        if logo_encontrado and hasattr(self, "app_icon"):
            try:
                popup_mvn.iconphoto(False, self.app_icon)
            except Exception:
                pass

        lbl_titulo = ttk.Label(popup_mvn, text="Máquina de Von Neumann Executada!", font=self.fonte_grande)
        lbl_titulo.pack(pady=10)

        # --- SEÇÃO EXPORTAÇÃO DE MEMÓRIA ---
        frame_mem = ttk.LabelFrame(popup_mvn, text="Exportação de Bloco de Memória", padding=10)
        frame_mem.pack(fill=tk.X, padx=15, pady=10)

        frame_limites = ttk.Frame(frame_mem)
        frame_limites.pack(fill=tk.X, pady=5)

        ttk.Label(frame_limites, text="Início (Decimal ou Hex): ").pack(side=tk.LEFT)
        ent_inicio = ttk.Entry(frame_limites, width=10)
        ent_inicio.pack(side=tk.LEFT, padx=5)
        ent_inicio.insert(0, "0x000")

        ttk.Label(frame_limites, text="Fim (Decimal ou Hex): ").pack(side=tk.LEFT, padx=(10, 0))
        ent_fim = ttk.Entry(frame_limites, width=10)
        ent_fim.pack(side=tk.LEFT, padx=5)
        ent_fim.insert(0, "0xFFF")

        def exportar_mem(tipo):
            try:
                str_ini = ent_inicio.get().strip()
                str_fim = ent_fim.get().strip()
                inicio = int(str_ini, 16) if str_ini.lower().startswith("0x") else int(str_ini)
                fim = int(str_fim, 16) if str_fim.lower().startswith("0x") else int(str_fim)
            except ValueError:
                messagebox.showerror("Erro", "Limites de memória inválidos. Use formato decimal ou hexadecimal (ex: 0xFFF)")
                return

            extensao = ".json" if tipo == "json" else ".csv"
            destino = filedialog.asksaveasfilename(
                defaultextension=extensao,
                filetypes=[(f"Arquivo {tipo.upper()}", f"*{extensao}")],
                title=f"Exportar Memória como {tipo.upper()}"
            )
            if destino:
                try:
                    self.modelo_carregado.exportar_memoria(destino, tipo=tipo, inicio=inicio, fim=fim)
                    messagebox.showinfo("Sucesso", f"Memória exportada para {os.path.basename(destino)} com sucesso!")
                except Exception as ex:
                    messagebox.showerror("Erro", f"Erro ao exportar memória: {str(ex)}")

        frame_botoes_mem = ttk.Frame(frame_mem)
        frame_botoes_mem.pack(fill=tk.X, pady=5)

        btn_mem_csv = ttk.Button(frame_botoes_mem, text="Exportar Bloco como CSV", command=lambda: exportar_mem("csv"))
        btn_mem_csv.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)

        btn_mem_json = ttk.Button(frame_botoes_mem, text="Exportar Bloco como JSON", command=lambda: exportar_mem("json"))
        btn_mem_json.pack(side=tk.RIGHT, padx=5, expand=True, fill=tk.X)

        # --- SEÇÃO DE ÚLTIMOS PASSOS (LOG) ---
        frame_log = ttk.LabelFrame(popup_mvn, text="Últimos Passos e Log de Execução", padding=10)
        frame_log.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        text_preview = tk.Text(frame_log, height=8, font=("Courier", 10))
        text_preview.pack(fill=tk.BOTH, expand=True, pady=5)

        if os.path.exists(self.ultimo_log_caminho):
            try:
                linhas_mostrar = []
                with open(self.ultimo_log_caminho, "r", encoding="utf-8") as f:
                    leitor = csv.reader(f)
                    cabecalho = next(leitor, None)
                    if cabecalho:
                        linhas_mostrar.append(" | ".join(cabecalho))
                        linhas_mostrar.append("-" * 50)
                    for r in list(leitor)[-8:]:
                        linhas_mostrar.append(" | ".join(r))
                text_preview.insert(tk.END, "\n".join(linhas_mostrar))
            except Exception as ex:
                text_preview.insert(tk.END, f"Não foi possível carregar pré-visualização: {ex}")
        else:
            text_preview.insert(tk.END, "Nenhum log gerado.")

        text_preview.configure(state=tk.DISABLED)

        def baixar_log_mvn():
            destino_log = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("Arquivo CSV", "*.csv")],
                title="Salvar Log de Execução da MVN"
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

        btn_salvar_log = ttk.Button(frame_log, text="Exportar Log de Ciclos Completo (.csv)", command=baixar_log_mvn)
        btn_salvar_log.pack(fill=tk.X, pady=5)

        btn_fechar = ttk.Button(popup_mvn, text="Fechar Painel", command=popup_mvn.destroy)
        btn_fechar.pack(pady=10)

    def _processar_entrada(self):
        if not self.modelo_carregado:
            messagebox.showwarning("Aviso", "Nenhum modelo carregado.")
            return

        tipo = self.tipo_modelo_selecionado.get()
        caminho_log = self.ultimo_log_caminho

        if os.path.exists(caminho_log):
            try:
                os.remove(caminho_log)
            except Exception:
                pass

        try:
            if tipo == "maquina_von_neumann":
                self.modelo_carregado.processa(log=caminho_log)
                self._mostrar_popup_mvn()
                return

            entrada = self.txt_entrada.get()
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
                if len(resultado) == 2:
                    resultado, fitas = resultado
                    fita_str = "\n".join([f"Fita {i+1}: {conteudo}" for i, conteudo in enumerate(fitas)])
                    if resultado:
                        self._mostrar_popup_aceitacao(f"A entrada foi ACEITA!\n\nConteúdo final das fitas:\n{fita_str}")
                    else:
                        self._mostrar_popup_aceitacao(f"A entrada foi REJEITADA!\n\nConteúdo final das fitas:\n{fita_str}")
                else:
                    messagebox.showwarning("Resultado", f"A entrada '{entrada}' não parou para {self.modelo_carregado.profundidade_maxima} passos!")

        except Exception as e:
            messagebox.showerror("Erro no Processamento", f"Ocorreu um erro ao processar:\n{str(e)}")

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

if __name__ == "__main__":
    root = tk.Tk()
    app = AppModelosComputacao(root)
    root.mainloop()
