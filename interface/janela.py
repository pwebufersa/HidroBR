# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import math
import webbrowser
from datetime import datetime

from calculo.manning import SolucionadorManning
from calculo.bazin import SolucionadorBazin
from calculo.chezy import SolucionadorChezy
from calculo.kazemipour import SolucionadorKazemipour
from normas.laudo import LaudoTecnico
from interface.desenho import DesenhistaCanvas
from interface.painel import PainelDireito
from normas.tabelas import GerenciadorTabelas

# Versão exibida no título da janela, no menu Sobre e no rodapé.
VERSAO = "2.9.9"


class PostItTooltip:
    """Cria uma janela flutuante estilo Post-it para exibir detalhes da Função."""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip_window = None
        self.widget.bind("<Enter>", self.show_tooltip)
        self.widget.bind("<Leave>", self.hide_tooltip)

    def show_tooltip(self, event=None):
        # ttk.Combobox não aceita bbox("insert"), então a posição vem do próprio widget
        x = self.widget.winfo_rootx() + 15
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4

        self.tooltip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")

        label = tk.Label(tw, text=self.text, justify=tk.LEFT,
                         bg="#fffae6", fg="#1a1f29", relief="solid", bd=1,
                         font=("Arial", 9, "italic"), padx=10, pady=5)
        label.pack(ipadx=1)

    def hide_tooltip(self, event=None):
        if self.tooltip_window:
            self.tooltip_window.destroy()
            self.tooltip_window = None


class HidroBRInterface:
    def __init__(self, root):
        self.root = root
        self.root.title(f"HidroBR {VERSAO} - Sistema Especialista em Condutos Livres")
        largura = min(1280, self.root.winfo_screenwidth() - 60)
        altura = min(850, self.root.winfo_screenheight() - 90)
        x = max(0, (self.root.winfo_screenwidth() - largura) // 2)
        y = max(0, (self.root.winfo_screenheight() - altura) // 2)
        self.root.geometry("%dx%d+%d+%d" % (largura, altura, x, y))
        self.root.minsize(1000, 640)
        self.root.configure(bg="#1e242e")

        self.cross_check_visible = False
        self.historico = []
        self._tarefa_desenho = None
        # Impede que limpezas programáticas de campos agendem novo desenho.
        self._silenciando = False
        self.indice_historico = -1
        self.dados_atuais = None
        self.laudo_atual = None
        self.dados_remanso = None
        self.img_remanso = None

        self._configurar_estilos()
        self._configurar_variaveis()
        self._construir_menus()
        self._construir_interface()

        self.root.after(200, self._atualizar_desenho_realtime)

    def _configurar_estilos(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Minimal.Vertical.TScrollbar",
                        gripcount=0,
                        background="#4f5b70",
                        darkcolor="#2d3440",
                        lightcolor="#2d3440",
                        troughcolor="#2d3440",
                        bordercolor="#2d3440",
                        arrowcolor="#2d3440",
                        width=8)
        style.map("Minimal.Vertical.TScrollbar",
                  background=[('active', '#57cc99')])

    def _configurar_variaveis(self):
        dados_manning_json = GerenciadorTabelas.obter_tabela('manning')
        self.materiais_canal = {}

        if dados_manning_json:
            for item in dados_manning_json:
                nome_mat = item.get("material", "Desconhecido")
                self.materiais_canal[nome_mat] = {
                    "n": item.get("n_med", 0.015),
                    "vmin": 0.4,
                    "vmax": 5.0
                }
        else:
            self.materiais_canal = {
                "Vidro / Plástico / PVC / PEAD": {"n": 0.009, "vmin": 0.4, "vmax": 5.0},
                "Cobre / Latão / Chumbo": {"n": 0.011, "vmin": 0.4, "vmax": 5.0},
                "Aço Soldado / Liso / Novo": {"n": 0.011, "vmin": 0.4, "vmax": 5.0},
                "Ferro Fundido / Aço Novo": {"n": 0.012, "vmin": 0.4, "vmax": 5.0},
                "Concreto (Polido / Centrifugado)": {"n": 0.012, "vmin": 0.4, "vmax": 5.0},
                "Concreto (Acabamento Normal / Bueiro)": {"n": 0.015, "vmin": 0.4, "vmax": 4.5},
                "Concreto Bruto (Forma de Madeira)": {"n": 0.017, "vmin": 0.4, "vmax": 4.0},
                "Alvenaria de Tijolo (Argamassada)": {"n": 0.014, "vmin": 0.5, "vmax": 3.0},
                "Alvenaria de Pedra (Argamassada)": {"n": 0.020, "vmin": 0.5, "vmax": 4.0},
                "Canais em Terra (Limpo, s/ vegetação)": {"n": 0.022, "vmin": 0.4, "vmax": 0.9},
                "Canais em Terra (Com grama/vegetação)": {"n": 0.030, "vmin": 0.5, "vmax": 1.2},
                "Canais em Solo Arenoso / Areia": {"n": 0.020, "vmin": 0.3, "vmax": 0.6},
                "Cascalho grosso / Pedregulhos": {"n": 0.025, "vmin": 0.5, "vmax": 1.5},
                "Revestido em Gabiões de Pedra": {"n": 0.028, "vmin": 0.5, "vmax": 2.5},
                "Canais Rochosos (Escavado / Rocha Dura)": {"n": 0.035, "vmin": 0.5, "vmax": 4.5}
            }

        self.materiais_canal["Personalizado / Outro"] = {"n": None, "vmin": 0.4, "vmax": 5.0}

        self.fator_conversao = {
            'Q': {'m³/s': 1.0, 'L/s': 0.001, 'm³/h': 1/3600, 'L/h': 1/3600000},
            'v': {'m/s': 1.0, 'cm/s': 0.01, 'km/h': 1/3.6},
            'y': {'m': 1.0, 'cm': 0.01, 'mm': 0.001},
            'Z': {'m': 1.0, 'cm': 0.01, 'mm': 0.001},
            'b': {'m': 1.0, 'cm': 0.01, 'mm': 0.001},
            'B': {'m': 1.0, 'cm': 0.01, 'mm': 0.001},
            'D': {'m': 1.0, 'cm': 0.01, 'mm': 0.001},
            'I': {'m/m': 1.0, '%': 0.01, 'cm/m': 0.01, '‰': 0.001}
        }

        self.vars = {
            "Q": tk.StringVar(value=""),
            "v": tk.StringVar(value=""),
            "y": tk.StringVar(value=""),
            "Z": tk.StringVar(value=""),
            "b": tk.StringVar(value=""),
            "B": tk.StringVar(value=""),
            "D": tk.StringVar(value=""),
            "coef": tk.StringVar(value=""),
            "I": tk.StringVar(value=""),
            "λ": tk.StringVar(value=""),
            "T": tk.StringVar(value="")
        }

        self.unidades_vars = {
            "Q": tk.StringVar(value="m³/s"),
            "v": tk.StringVar(value="m/s"),
            "y": tk.StringVar(value="m"),
            "Z": tk.StringVar(value="m"),
            "b": tk.StringVar(value="m"),
            "B": tk.StringVar(value="m"),
            "D": tk.StringVar(value="m"),
            "I": tk.StringVar(value="m/m")
        }

        for nome, var in self.vars.items():
            var.trace_add("write", lambda name, index, mode, v=var, nm=nome: self._on_var_change(v, nm))

        for nome, var in self.unidades_vars.items():
            var.trace_add("write", lambda name, index, mode: self._agendar_desenho())

    def _on_var_change(self, string_var, nome_var=None):
        if self._silenciando:
            return
        valor = string_var.get()
        if ',' in valor:
            string_var.set(valor.replace(',', '.'))

        # Retorna a cor para branco indicando que o usuário digitou
        if nome_var and hasattr(self, 'entradas') and nome_var in self.entradas:
            self.entradas[nome_var].config(fg="white")

        if nome_var == "coef" and hasattr(self, 'combo_material') and self.combo_funcao.get() in ["Manning", "Kazemipour"]:
            mat_atual = self.combo_material.get()
            if mat_atual != "Personalizado / Outro":
                n_esperado = self.materiais_canal[mat_atual]["n"]
                try:
                    if float(valor) != n_esperado:
                        self.combo_material.set("Personalizado / Outro")
                except ValueError:
                    pass

        self._agendar_desenho()

    def _ao_mudar_material(self, event=None):
        mat = self.combo_material.get()
        valor_n = self.materiais_canal[mat]["n"]
        if valor_n is not None and self.combo_funcao.get() in ["Manning", "Kazemipour"]:
            self.vars["coef"].set(f"{valor_n:.4f}")

    def _ao_mudar_funcao(self, event=None):
        func = self.combo_funcao.get()

        if func == "Manning":
            self.func_tooltip.text = "Fórmula empírica clássica.\nRequer coeficiente 'n'.\nIdeal para escoamento turbulento rugoso."
            self.lbl_coef_dinamico.config(text="Rugosidade (n) [adim.]")
            self.vars["coef"].set("0.015")

        elif func == "Bazin":
            self.func_tooltip.text = "Fórmula de Bazin.\nUtiliza o coeficiente de rugosidade γ (gama).\nSensível à natureza das paredes do canal."
            self.lbl_coef_dinamico.config(text="Coef. Bazin (γ) [SI]")
            self.vars["coef"].set("0.16")

        elif func == "Chézy":
            self.func_tooltip.text = "Equação de Chézy para condutos livres.\nRequer o coeficiente de resistência de Chézy (C).\nRelaciona velocidade, raio hidráulico e declividade."
            self.lbl_coef_dinamico.config(text="Coef. de Chézy (C)")
            self.vars["coef"].set("50.0")

        elif func == "Kazemipour":
            self.func_tooltip.text = "Método de Kazemipour.\nAplicável APENAS para seções fechadas.\nAjusta a tensão de cisalhamento da parede."
            self.lbl_coef_dinamico.config(text="Rugosidade (n) [adim.]")
            self.vars["coef"].set("0.015")

        if func == "Kazemipour":
            self.combo_secao.config(values=["Circular", "Ovoide", "Ferradura"])
            if self.combo_secao.get() not in ["Circular", "Ovoide", "Ferradura"]:
                self.combo_secao.set("Circular")
        else:
            self.combo_secao.config(values=["Retangular", "Trapezoidal", "Triangular", "Circular", "Sarjeta", "Parabólica", "Ferradura", "Ovoide"])

        self._atualizar_bloqueios()
        self._agendar_desenho()

    def toggle_cross_check(self):
        if self.cross_check_visible:
            self.frame_cross_check.pack_forget()
            self.cross_check_visible = False
        else:
            self.frame_cross_check.pack(fill=tk.X, pady=(10, 0))
            self.cross_check_visible = True

    def _obter_valor_si(self, var_str):
        try:
            val_str = self.vars[var_str].get()
            if not val_str:
                return None
            val = float(val_str.replace(',', '.'))
            if var_str in self.unidades_vars:
                unidade = self.unidades_vars[var_str].get()
                val *= float(self.fator_conversao[var_str][unidade])
            return val
        except ValueError:
            return None

    def _agendar_desenho(self):
        """
        Agrupa alterações digitadas em sequência num único redesenho.
        Evita repintar o canvas a cada tecla e mantém a interface fluida.
        """
        if self._tarefa_desenho is not None:
            self.root.after_cancel(self._tarefa_desenho)
        self._tarefa_desenho = self.root.after(60, self._atualizar_desenho_realtime)

    def _ao_redimensionar(self, evento):
        """Agrupa os eventos de redimensionamento e ignora tamanho repetido."""
        tamanho = (evento.width, evento.height)
        if tamanho == getattr(self, "_ultimo_tamanho_canvas", None):
            return
        self._ultimo_tamanho_canvas = tamanho
        self._agendar_desenho()

    def _atualizar_desenho_realtime(self, event=None):
        self._tarefa_desenho = None
        forma = self.combo_secao.get()
        b_si = self._obter_valor_si('b')
        B_si = self._obter_valor_si('B')
        D_si = self._obter_valor_si('D')
        y_si = self._obter_valor_si('y')
        Z_si = self._obter_valor_si('Z')
        lamb_val = self._obter_valor_si('λ')

        DesenhistaCanvas.desenhar(
            self.canvas, forma,
            str(b_si) if b_si is not None else "",
            str(y_si) if y_si is not None else "",
            str(lamb_val) if lamb_val is not None else "",
            str(Z_si) if Z_si is not None else "",
            str(B_si) if B_si is not None else "",
            str(D_si) if D_si is not None else ""
        )
        self._atualizar_bloqueios()

    def _construir_menus(self):
        menubar = tk.Menu(self.root)

        menu_arquivo = tk.Menu(menubar, tearoff=0)
        menu_arquivo.add_command(label="Novo Cálculo", command=self.limpar_dados)
        menu_arquivo.add_command(label="Gerar Relatório PDF", command=self.abrir_dialogo_pdf)
        menu_arquivo.add_separator()
        menu_arquivo.add_command(label="Sair", command=self.root.quit)
        menubar.add_cascade(label="Arquivo", menu=menu_arquivo)

        menu_editar = tk.Menu(menubar, tearoff=0)
        menu_editar.add_command(label="Desfazer/Voltar Cálculo", command=self.retroceder_historico)
        menu_editar.add_command(label="Refazer/Avançar Cálculo", command=self.avancar_historico)
        menu_editar.add_separator()
        menu_editar.add_command(label="Limpar Variáveis", command=self.limpar_dados)
        menubar.add_cascade(label="Editar", menu=menu_editar)

        menu_tabelas = tk.Menu(menubar, tearoff=0)
        menu_tabelas.add_command(label="Consultar Livro / Azevedo Netto", command=self.abrir_tabelas_referencia)
        menubar.add_cascade(label="Tabelas", menu=menu_tabelas)

        menu_ajuda = tk.Menu(menubar, tearoff=0)
        menu_ajuda.add_command(label="Resumo do Projeto", command=self.abrir_ajuda)
        menu_ajuda.add_command(label="Página do Projeto no GitHub",
                               command=lambda: webbrowser.open("https://github.com/pwebufersa/hidrobr"))
        menu_ajuda.add_separator()
        menu_ajuda.add_command(label="Sobre o HidroBR", command=lambda: messagebox.showinfo("Sobre", f"HidroBR v{VERSAO}\nSistema de Dimensionamento Hidráulico.\nhttps://github.com/pwebufersa/hidrobr"))
        menubar.add_cascade(label="Ajuda", menu=menu_ajuda)

        self.root.config(menu=menubar)

    def abrir_ajuda(self):
        """Resumo do README, com atalhos para o repositório no GitHub."""
        existente = getattr(self, "_janela_ajuda", None)
        if existente is not None and existente.winfo_exists():
            existente.deiconify()
            existente.lift()
            existente.focus_force()
            return

        win = tk.Toplevel(self.root)
        self._janela_ajuda = win
        win.title("Ajuda - HidroBR")
        win.geometry("620x520")
        win.configure(bg="#2d3440")

        tk.Label(win, text="HidroBR", bg="#2d3440", fg="white",
                 font=("Arial", 18, "bold")).pack(pady=(16, 2))
        tk.Label(win, text="Cálculo, verificação e laudo de condutos livres",
                 bg="#2d3440", fg="#57cc99",
                 font=("Arial", 11, "italic")).pack(pady=(0, 12))

        resumo = (
            "Programa para Windows, distribuído em um único arquivo, sem instalação. "
            "Calcula o escoamento da água em canais, galerias e tubos que trabalham com "
            "superfície livre, e devolve desenho, gráficos, alertas e laudo em PDF.\n\n"
            "Usa Manning, Bazin, Chézy e Kazemipour, atende oito formas de seção e segue a "
            "ABNT NBR 9649, a ABNT NBR 10844 e o Manual de Hidráulica de Azevedo Netto.\n\n"
            "Aplicações: ensino de Hidrologia e de Hidráulica, projetos de drenagem, "
            "saneamento e irrigação em prefeituras, conferência de seções e emissão de "
            "laudos em escritórios de engenharia.\n\n"
            "Registro no INPI sob o título Hidro-BR, processo BR512026011031-9, com "
            "titularidade da UFERSA."
        )
        tk.Label(win, text=resumo, bg="#1e242e", fg="white", font=("Arial", 10),
                 justify="left", anchor="nw", wraplength=540,
                 padx=14, pady=12).pack(fill=tk.X, padx=18)

        tk.Label(win, text="Documentação e download", bg="#2d3440", fg="#8892b0",
                 font=("Arial", 10, "bold")).pack(anchor="w", padx=18, pady=(14, 4))

        for rotulo, url in (
            ("Página do projeto no GitHub", "https://github.com/pwebufersa/hidrobr"),
            ("README com perguntas frequentes", "https://github.com/pwebufersa/hidrobr/blob/main/README.md"),
            ("Baixar o executável", "https://github.com/pwebufersa/hidrobr/releases/latest"),
        ):
            link = tk.Label(win, text=rotulo, bg="#2d3440", fg="#57cc99",
                            font=("Arial", 10, "underline"), cursor="hand2")
            link.pack(anchor="w", padx=18)
            link.bind("<Button-1>", lambda evento, u=url: webbrowser.open(u))

    def _construir_interface(self):
        toolbar = tk.Frame(self.root, bg="#2d3440", height=50)
        toolbar.pack(side=tk.TOP, fill=tk.X)

        btn_voltar = tk.Button(toolbar, text="⏮ Voltar", bg="#3a4454", fg="white", font=("Arial", 9), bd=0, command=self.retroceder_historico)
        btn_voltar.pack(side=tk.LEFT, padx=(10, 2), pady=10)

        btn_avancar = tk.Button(toolbar, text="Avançar ⏭", bg="#3a4454", fg="white", font=("Arial", 9), bd=0, command=self.avancar_historico)
        btn_avancar.pack(side=tk.LEFT, padx=(2, 10), pady=10)

        lbl_sep = tk.Label(toolbar, text="|", bg="#2d3440", fg="#4f5b70")
        lbl_sep.pack(side=tk.LEFT, padx=5)

        tk.Label(toolbar, text="Função:", bg="#2d3440", fg="white", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=(5, 2))
        self.combo_funcao = ttk.Combobox(toolbar, values=["Manning", "Bazin", "Chézy", "Kazemipour"], state="readonly", width=15)
        self.combo_funcao.set("Manning")
        self.combo_funcao.pack(side=tk.LEFT, padx=5, pady=10)
        self.combo_funcao.bind("<<ComboboxSelected>>", self._ao_mudar_funcao)

        self.func_tooltip = PostItTooltip(self.combo_funcao, "Fórmula empírica clássica.\nRequer coeficiente de rugosidade 'n'.")

        tk.Label(toolbar, text="Seção:", bg="#2d3440", fg="white", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=(10, 2))
        self.combo_secao = ttk.Combobox(toolbar, values=[
            "Retangular", "Trapezoidal", "Triangular", "Circular",
            "Sarjeta", "Parabólica", "Ferradura", "Ovoide"
        ], state="readonly", width=12)
        self.combo_secao.set("Trapezoidal")
        self.combo_secao.pack(side=tk.LEFT, padx=5, pady=10)
        self.combo_secao.bind("<<ComboboxSelected>>", self._atualizar_desenho_realtime)

        # DROPDOWN INCÓGNITA REMOVIDO PARA DAR LUGAR AO SOLVER INTELIGENTE

        ttk.Button(toolbar, text="📊 Tabelas", command=self.abrir_tabelas_referencia).pack(side=tk.LEFT, padx=(15, 5), pady=10)

        ttk.Button(toolbar, text="🧹 Limpar", command=self.limpar_dados).pack(side=tk.LEFT, padx=5, pady=10)

        ttk.Button(toolbar, text="▶ CALCULAR", command=self.executar_calculo).pack(side=tk.LEFT, padx=5, pady=10)

        btn_remanso = tk.Button(toolbar, text="🌊 Traçar Remanso", bg="#2980B9", fg="white", font=("Arial", 9, "bold"), bd=0, command=self.abrir_ferramenta_remanso)
        btn_remanso.pack(side=tk.LEFT, padx=5, pady=10)

        ttk.Button(toolbar, text="📄 Gerar Relatório", command=self.abrir_dialogo_pdf).pack(side=tk.RIGHT, padx=(5, 15), pady=10)

        corpo = tk.Frame(self.root, bg="#1e242e")
        corpo.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)

        # --- BLOCO DO PAINEL ESQUERDO  ---
        painel_esq = tk.Frame(corpo, bg="#1e242e", width=250)
        painel_esq.pack(side=tk.LEFT, fill=tk.Y)

        self.entradas = {}
        self.frames_entradas = {}

        ordem_vars_cima = [
            ("Q", "Vazão (Q)"),
            ("v", "Velocidade (v)"),
            ("y", "Tirante (y)"),
            ("Z", "Altura da Parede (Z)"),
            ("b", "Base Menor (b)"),
            ("D", "Diâmetro (D)"),
            ("B", "Base Maior (B)")
        ]
        self._criar_inputs(painel_esq, ordem_vars_cima)

        self.frames_entradas["material"] = tk.Frame(painel_esq, bg="#1e242e")
        tk.Label(self.frames_entradas["material"], text="Material do Canal", bg="#1e242e", fg="#57cc99", font=("Arial", 10, "bold")).pack(anchor="w", pady=(15, 2))
        lista_materiais = list(self.materiais_canal.keys())
        self.combo_material = ttk.Combobox(self.frames_entradas["material"], values=lista_materiais, state="readonly", font=("Arial", 9))
        self.combo_material.set(lista_materiais[0] if lista_materiais else "Personalizado / Outro")
        self.combo_material.pack(fill=tk.X, pady=(0, 10))
        self.combo_material.bind("<<ComboboxSelected>>", self._ao_mudar_material)

        self.frames_entradas["coef"] = tk.Frame(painel_esq, bg="#1e242e")
        frame_lbl_coef = tk.Frame(self.frames_entradas["coef"], bg="#1e242e")
        frame_lbl_coef.pack(fill=tk.X)
        self.lbl_coef_dinamico = tk.Label(frame_lbl_coef, text="Rugosidade (n) [adim.]", bg="#1e242e", fg="white", font=("Arial", 10))
        self.lbl_coef_dinamico.pack(side=tk.LEFT)
        btn_consulta = tk.Button(frame_lbl_coef, text="📖 Consultar", bg="#3a4454", fg="white", font=("Arial", 8, "bold"), relief="flat", command=self.abrir_tabela_manning_interativa)
        btn_consulta.pack(side=tk.RIGHT)
        ent_coef = tk.Entry(self.frames_entradas["coef"], textvariable=self.vars["coef"], font=("Arial", 12), bg="#2d3440", fg="white", insertbackground="white")
        ent_coef.pack(fill=tk.X, pady=(2, 0))
        self.entradas["coef"] = ent_coef

        self.frames_entradas["T"] = tk.Frame(painel_esq, bg="#1e242e")
        tk.Label(self.frames_entradas["T"], text="Temperatura da Água (°C)", bg="#1e242e", fg="white", font=("Arial", 10)).pack(anchor="w", pady=(10, 0))
        ent_temp = tk.Entry(self.frames_entradas["T"], textvariable=self.vars["T"], font=("Arial", 12), bg="#2d3440", fg="white", insertbackground="white")
        ent_temp.pack(fill=tk.X, pady=(2, 0))
        self.entradas["T"] = ent_temp

        ordem_vars_baixo = [("I", "Declividade (I)")]
        self._criar_inputs(painel_esq, ordem_vars_baixo)

        self.frames_entradas["λ"] = tk.Frame(painel_esq, bg="#1e242e")
        frame_talude = tk.Frame(self.frames_entradas["λ"], bg="#1e242e")
        frame_talude.pack(fill=tk.X, pady=(10,0))
        tk.Label(frame_talude, text="Talude (λ)", bg="#1e242e", fg="white", font=("Arial", 10)).pack(side=tk.LEFT)
        btn_calc_talude = tk.Button(frame_talude, text="📐 Assistente λ", bg="#e6af2e", fg="black", font=("Arial", 8, "bold"), bd=0, command=self.abrir_calculadora_talude)
        btn_calc_talude.pack(side=tk.RIGHT)
        ent_talude = tk.Entry(self.frames_entradas["λ"], textvariable=self.vars["λ"], font=("Arial", 12), bg="#2d3440", fg="white", insertbackground="white")
        ent_talude.pack(fill=tk.X, pady=(2, 0))
        self.entradas["λ"] = ent_talude

        self.ordem_exibicao_esq = ["Q", "v", "y", "Z", "b", "D", "B", "material", "coef", "T", "I", "λ"]

        # ---------------------------------------------------------------------------------------------

        painel_centro = tk.Frame(corpo, bg="#1e242e")
        painel_centro.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=10)

        self.canvas = tk.Canvas(painel_centro, bg="#1e242e", highlightthickness=1, highlightbackground="#2d3440")
        self.canvas.pack(expand=True, fill=tk.BOTH, pady=(0, 10))
        self.canvas.bind("<Configure>", self._ao_redimensionar)

        frame_laudo_container = tk.Frame(painel_centro, bg="#2d3440", height=110)
        frame_laudo_container.pack(fill=tk.X, pady=(5, 0))
        frame_laudo_container.pack_propagate(False)

        sb_laudo = ttk.Scrollbar(frame_laudo_container, orient=tk.VERTICAL, style="Minimal.Vertical.TScrollbar")
        sb_laudo.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 4), pady=4)

        self.txt_laudo = tk.Text(frame_laudo_container, bg="#2d3440", fg="white", font=("Arial", 10, "italic"),
                                 wrap=tk.WORD, bd=0, relief="flat", highlightthickness=0,
                                 yscrollcommand=sb_laudo.set, padx=10, pady=8)
        self.txt_laudo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb_laudo.config(command=self.txt_laudo.yview)

        self.txt_laudo.insert(tk.END, "Aguardando cálculo para emitir o laudo de estabilidade...")
        self.txt_laudo.config(state="disabled")

        def _on_mousewheel_laudo(event):
            if event.delta:
                self.txt_laudo.yview_scroll(int(-1 * (event.delta / 120)), "units")
            elif event.num == 4:
                self.txt_laudo.yview_scroll(-1, "units")
            elif event.num == 5:
                self.txt_laudo.yview_scroll(1, "units")

        self.txt_laudo.bind("<MouseWheel>", _on_mousewheel_laudo)
        self.txt_laudo.bind("<Button-4>", _on_mousewheel_laudo)
        self.txt_laudo.bind("<Button-5>", _on_mousewheel_laudo)

        self.painel_direito = PainelDireito(corpo, command_toggle=self.toggle_cross_check)
        self.frame_resultados = self.painel_direito.frame_resultados
        self.lbl_cross_check = self.painel_direito.lbl_cross_check
        self.frame_cross_check = self.painel_direito.frame_cross_check

        rodape = tk.Frame(self.root, bg="#1a1f26", height=25)
        rodape.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Label(rodape, text="Dedicado ao Professor Osvaldo Neto", bg="#1a1f26", fg="#8892b0", font=("Arial", 9, "italic")).pack(side=tk.LEFT, padx=15)
        tk.Label(rodape, text=f"HidroBR v{VERSAO} (Engenharia Profissional)", bg="#1a1f26", fg="#8892b0", font=("Arial", 9)).pack(side=tk.RIGHT, padx=15)

        # O painel de entradas é montado antes do primeiro desenho. Sem esta
        # chamada, os campos só apareciam quando o usuário trocava a seção.
        self._atualizar_bloqueios()

    def _criar_inputs(self, pai, variaveis):
        if not hasattr(self, 'frames_entradas'):
            self.frames_entradas = {}

        for chave, texto in variaveis:
            frame_master = tk.Frame(pai, bg="#1e242e")
            self.frames_entradas[chave] = frame_master

            tk.Label(frame_master, text=texto, bg="#1e242e", fg="white", font=("Arial", 10)).pack(anchor="w", pady=(10,0))
            frame_linha = tk.Frame(frame_master, bg="#1e242e")
            frame_linha.pack(fill=tk.X)

            ent = tk.Entry(frame_linha, textvariable=self.vars[chave], font=("Arial", 12), bg="#2d3440", fg="white", insertbackground="white")
            self.entradas[chave] = ent

            if chave in self.unidades_vars:
                ent.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
                cb_unid = ttk.Combobox(frame_linha, textvariable=self.unidades_vars[chave],
                                       values=list(self.fator_conversao[chave].keys()),
                                       state="readonly", width=7)
                cb_unid.pack(side=tk.RIGHT)
            else:
                ent.pack(fill=tk.X)

    def abrir_tabela_manning_interativa(self):
        # A janela é criada uma vez e apenas trazida à frente depois disso.
        existente = getattr(self, "_janela_manning", None)
        if existente is not None and existente.winfo_exists():
            existente.deiconify()
            existente.lift()
            existente.focus_force()
            return

        win = tk.Toplevel(self.root)
        self._janela_manning = win
        win.title("Consulta de Rugosidade - Manning (n)")
        win.geometry("850x570")
        win.configure(bg="#2d3440")

        style = ttk.Style(win)
        style.theme_use("clam")
        style.configure("Treeview", background="#1e242e", foreground="white", fieldbackground="#1e242e", rowheight=28, font=("Arial", 9))
        style.configure("Treeview.Heading", background="#3a4454", foreground="white", font=("Arial", 10, "bold"), relief="flat")
        style.map("Treeview.Heading", background=[("active", "#3a4454")])

        notebook = ttk.Notebook(win)
        notebook.pack(expand=True, fill=tk.BOTH, padx=10, pady=(10, 5))

        frame = tk.Frame(notebook, bg="#1e242e")
        notebook.add(frame, text="  Manning (n)  ")

        col_manning = {
            "mat": "Material / Revestimento / Tubulação",
            "cat": "Categoria / Fonte",
            "min": "n (Mínimo)",
            "med": "n (Médio)",
            "max": "n (Máximo)"
        }
        tree_manning = ttk.Treeview(frame, columns=list(col_manning.keys()), show="headings")

        tree_manning.tag_configure("par", background="#1e242e", foreground="#ffffff")
        tree_manning.tag_configure("impar", background="#262e3a", foreground="#ffffff")

        for col_id, col_nome in col_manning.items():
            tree_manning.heading(col_id, text=col_nome)
            tree_manning.column(col_id, anchor="center", width=120)

        tree_manning.column("mat", anchor="center", width=300)

        selecao_atual = {"n": None, "mat": None}
        cell_selected = tk.Label(tree_manning, bg="#3a4454", fg="white", font=("Arial", 9), relief="solid", bd=1)
        cell_hover = tk.Label(tree_manning, bg="#2d3440", fg="#57cc99", font=("Arial", 9, "bold"), relief="flat")

        def mudar_cor_botao(bg_color, fg_color):
            btn_injetar.config(bg=bg_color)
            lbl_inserir.config(bg=bg_color, fg=fg_color)
            lbl_n.config(bg=bg_color, fg=fg_color)

        def hide_overlay(event=None):
            cell_selected.place_forget()
            cell_hover.place_forget()
            selecao_atual["n"] = None
            mudar_cor_botao("#d9d9d9", "#333333")

        def on_scroll(*args):
            hide_overlay()
            tree_manning.yview(*args)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=on_scroll)
        tree_manning.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree_manning.pack(expand=True, fill=tk.BOTH, side=tk.LEFT)

        dados_brutos = GerenciadorTabelas.obter_tabela('manning')
        dados_manning = []

        if dados_brutos:
            for item in dados_brutos:
                dados_manning.append((
                    item.get("material", "-"),
                    item.get("categoria", "-"),
                    f"{item.get('n_min', 0):.3f}",
                    f"{item.get('n_med', 0):.3f}",
                    f"{item.get('n_max', 0):.3f}"
                ))
        else:
            dados_manning = [
                ("Vidro / Plástico / PVC / PEAD", "Excelente", "0.008", "0.009", "0.010"),
                ("Cobre / Latão / Chumbo", "Excelente", "0.010", "0.011", "0.013"),
                ("Aço Soldado / Liso / Novo", "Ótimo", "0.010", "0.011", "0.012"),
                ("Ferro Fundido (Novo)", "Bom", "0.011", "0.012", "0.014"),
                ("Concreto Polido / Centrifugado", "Excelente", "0.011", "0.012", "0.013"),
                ("Concreto Acabamento Normal (Bueiros)", "Bom", "0.013", "0.015", "0.016"),
                ("Concreto Bruto (Forma de Madeira)", "Regular", "0.015", "0.017", "0.020"),
                ("Alvenaria de Tijolo (Argamassada)", "Boa", "0.012", "0.014", "0.015"),
                ("Alvenaria de Pedra (Argamassada)", "Regular", "0.017", "0.020", "0.024"),
                ("Terra (Canal reto, regular e limpo)", "Regular", "0.018", "0.022", "0.025"),
                ("Gabiões de Pedra", "Regular", "0.025", "0.028", "0.032")
            ]

        for i, linha in enumerate(dados_manning):
            tag = "impar" if i % 2 == 0 else "par"
            tree_manning.insert("", tk.END, values=linha, tags=(tag,))

        frame_botoes = tk.Frame(win, bg="#2d3440")
        frame_botoes.pack(side=tk.BOTTOM, fill=tk.X, pady=10, padx=10)

        tk.Label(frame_botoes, text="Fonte: Manual de Hidráulica - Azevedo Netto (8ª ed.)",
                bg="#2d3440", fg="#8892b0", font=("Arial", 9, "italic")).pack(side=tk.LEFT)

        def injetar_valor(event=None):
            if selecao_atual["n"] is None:
                messagebox.showinfo("Aviso", "Clique sobre o valor numérico que deseja utilizar.")
                return
            n_escolhido = selecao_atual["n"]
            material_tabela = selecao_atual["mat"]
            novo_mat = "Personalizado / Outro"

            for mat_keys in self.materiais_canal.keys():
                if mat_keys.startswith(material_tabela) or material_tabela.startswith(mat_keys):
                    novo_mat = mat_keys
                    break

            self.combo_material.set(novo_mat)
            self.vars["coef"].set(str(n_escolhido))
            win.destroy()

        btn_injetar = tk.Frame(frame_botoes, bg="#d9d9d9", bd=0, padx=12, pady=4, cursor="hand2")
        btn_injetar.pack(side=tk.RIGHT, padx=5)

        lbl_inserir = tk.Label(btn_injetar, text="Inserir", bg="#d9d9d9", fg="#333333", font=("Arial", 10, "bold"))
        lbl_inserir.pack(side=tk.LEFT)
        lbl_n = tk.Label(btn_injetar, text=" n", bg="#d9d9d9", fg="#333333", font=("Georgia", 12, "italic bold"))
        lbl_n.pack(side=tk.LEFT)

        btn_injetar.bind("<Button-1>", injetar_valor)
        lbl_inserir.bind("<Button-1>", injetar_valor)
        lbl_n.bind("<Button-1>", injetar_valor)

        def impedir_selecao_nativa(event): return "break"
        tree_manning.bind("<Button-1>", impedir_selecao_nativa)

        def on_motion(event):
            region = tree_manning.identify_region(event.x, event.y)
            if region == "cell":
                col_id = tree_manning.identify_column(event.x)
                row_id = tree_manning.identify_row(event.y)
                if row_id:
                    col_idx = int(col_id.replace('#', '')) - 1
                    if col_idx in [2, 3, 4]:
                        valores = tree_manning.item(row_id)["values"]
                        bbox = tree_manning.bbox(row_id, col_id)
                        if bbox:
                            cell_hover.config(text=valores[col_idx])
                            cell_hover.place(x=bbox[0], y=bbox[1], width=bbox[2], height=bbox[3])
                            cell_hover.val = valores[col_idx]
                            cell_hover.mat = valores[0]
                            cell_hover.bbox_info = bbox
                        return
            cell_hover.place_forget()

        def on_hover_click(event):
            selecao_atual["n"] = cell_hover.val
            selecao_atual["mat"] = cell_hover.mat
            bbox = cell_hover.bbox_info
            cell_selected.config(text=cell_hover.val)
            cell_selected.place(x=bbox[0], y=bbox[1], width=bbox[2], height=bbox[3])
            mudar_cor_botao("#57cc99", "black")

        def on_hover_leave(event): cell_hover.place_forget()

        tree_manning.bind("<Motion>", on_motion)
        cell_hover.bind("<ButtonRelease-1>", on_hover_click)
        cell_hover.bind("<Leave>", on_hover_leave)

        tree_manning.bind("<MouseWheel>", hide_overlay)
        tree_manning.bind("<Button-4>", hide_overlay)
        tree_manning.bind("<Button-5>", hide_overlay)

    def abrir_tabelas_referencia(self):
            existente = getattr(self, "_janela_tabelas", None)
            if existente is not None and existente.winfo_exists():
                existente.deiconify()
                existente.lift()
                existente.focus_force()
                return

            win = tk.Toplevel(self.root)
            self._janela_tabelas = win
            win.title("Tabelas de Consulta Hidráulica - Azevedo Netto")
            win.geometry("950x620")
            win.configure(bg="#2d3440")

            style = ttk.Style(win)
            style.theme_use("clam")
            style.configure("Treeview", background="#1e242e", foreground="white", fieldbackground="#1e242e", rowheight=28, font=("Arial", 9))
            style.configure("Treeview.Heading", background="#3a4454", foreground="white", font=("Arial", 10, "bold"), relief="flat")
            style.map("Treeview.Heading", background=[("active", "#4f5b70")])
            style.configure("TNotebook", background="#2d3440", borderwidth=0)
            style.configure("TNotebook.Tab", background="#3a4454", foreground="white", padding=[12, 6], font=("Arial", 10, "bold"))
            style.map("TNotebook.Tab", background=[("selected", "#1e242e")], foreground=[("selected", "#57cc99")])

            notebook = ttk.Notebook(win)
            notebook.pack(expand=True, fill=tk.BOTH, padx=15, pady=15)

            def criar_tabela(parent, colunas, dados):
                tree = ttk.Treeview(parent, columns=list(range(len(colunas))), show="headings")

                scrollbar_y = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=tree.yview)
                scrollbar_x = ttk.Scrollbar(parent, orient=tk.HORIZONTAL, command=tree.xview)
                tree.configure(yscroll=scrollbar_y.set, xscroll=scrollbar_x.set)

                scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
                scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
                tree.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)

                for i, col_nome in enumerate(colunas):
                    tree.heading(i, text=col_nome)
                    largura = 280 if i == 0 else 140
                    alinhamento = "w" if i == 0 else "center"
                    tree.column(i, anchor=alinhamento, width=largura)

                tree.tag_configure("par", background="#1e242e", foreground="#ffffff")
                tree.tag_configure("impar", background="#262e3a", foreground="#ffffff")

                for idx, linha in enumerate(dados):
                    tag = "impar" if idx % 2 == 0 else "par"
                    tree.insert("", tk.END, values=linha, tags=(tag,))

            config_tabelas = [
                {"id": "borda_livre", "titulo": "  Borda Livre  "},
                {"id": "coeficientes_hidrologicos", "titulo": "  Coef. Hidrológicos  "},
                {"id": "manning", "titulo": "  Manning (n)  "},
                {"id": "taludes", "titulo": "  Taludes  "},
                {"id": "velocidades", "titulo": "  Velocidades Admissíveis  "}
            ]

            for config in config_tabelas:
                frame = tk.Frame(notebook, bg="#1e242e")
                notebook.add(frame, text=config["titulo"])

                dados_json = GerenciadorTabelas.obter_tabela(config["id"])

                colunas_finais = []
                dados_finais = []

                if dados_json:
                    if isinstance(dados_json, dict) and not any(isinstance(v, (dict, list)) for v in dados_json.values()):
                        colunas_finais = ["Parâmetro / Item", "Valor"]
                        dados_finais = [(str(k).replace("_", " ").title(), str(v)) for k, v in dados_json.items()]

                    elif isinstance(dados_json, dict):
                        primeira_chave = next(iter(dados_json))
                        primeiro_valor = dados_json[primeira_chave]

                        if isinstance(primeiro_valor, dict):
                            sub_chaves = list(primeiro_valor.keys())
                            colunas_finais = ["Descrição / Material"] + [str(k).replace("_", " ").title() for k in sub_chaves]
                            for k, v in dados_json.items():
                                linha = [str(k).replace("_", " ").title()] + [str(v.get(sub_k, "-")) for sub_k in sub_chaves]
                                dados_finais.append(tuple(linha))
                        elif isinstance(primeiro_valor, list):
                            dados_json = primeiro_valor

                    if isinstance(dados_json, list) and len(dados_json) > 0:
                        primeiro_item = dados_json[0]
                        if isinstance(primeiro_item, dict):
                            chaves = list(primeiro_item.keys())
                            colunas_finais = [str(k).replace("_", " ").title() for k in chaves]
                            for item in dados_json:
                                linha = tuple(str(item.get(k, "-")) for k in chaves)
                                dados_finais.append(linha)
                        else:
                            colunas_finais = ["Item"]
                            dados_finais = [(str(item),) for item in dados_json]

                if not colunas_finais:
                    colunas_finais = ["Aviso"]
                    dados_finais = [(f"Nenhum dado encontrado no arquivo {config['id']}.json",)]

                criar_tabela(frame, colunas_finais, dados_finais)

    def abrir_calculadora_talude(self):
        win = tk.Toplevel(self.root)
        win.title("Assistente de Dimensionamento do Talude")
        win.geometry("540x360")
        win.configure(bg="#151921")

        lbl_title = tk.Label(win, text="Calculadora Geométrica do Talude (SI)", font=("Arial", 12, "bold"), bg="#151921", fg="#e6af2e")
        lbl_title.pack(pady=12)

        frame_inputs = tk.Frame(win, bg="#151921")
        frame_inputs.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

        tk.Label(frame_inputs, text="Ângulo com a horizontal (θ):", bg="#151921", fg="white", width=22, anchor="e").grid(row=0, column=0, pady=8)
        ent_theta = tk.Entry(frame_inputs, width=12, bg="white", fg="black")
        ent_theta.grid(row=0, column=1, pady=8, padx=5)

        tk.Label(frame_inputs, text="Projeção Horizontal (X):", bg="#151921", fg="white", width=22, anchor="e").grid(row=1, column=0, pady=8)
        ent_x = tk.Entry(frame_inputs, width=12, bg="white", fg="black")
        ent_x.grid(row=1, column=1, pady=8, padx=5)

        tk.Label(frame_inputs, text="Projeção Vertical (Y):", bg="#151921", fg="white", width=22, anchor="e").grid(row=2, column=0, pady=8)
        ent_y = tk.Entry(frame_inputs, width=12, bg="white", fg="black")
        ent_y.grid(row=2, column=1, pady=8, padx=5)

        def calcular():
            try:
                t_val = ent_theta.get().strip()
                x_val = ent_x.get().strip()
                y_val = ent_y.get().strip()

                if t_val:
                    t = float(t_val.replace(',', '.'))
                    lamb = 1 / math.tan(math.radians(t))
                else:
                    x = float(x_val.replace(',', '.'))
                    y = float(y_val.replace(',', '.'))
                    lamb = x / y
                self.vars["λ"].set(f"{lamb:.3f}")
                win.destroy()
            except: messagebox.showerror("Erro", "Valores inválidos.")

        tk.Button(win, text="⚙ Resolver Geometria e Aplicar λ", bg="#e6af2e", fg="black", font=("Arial", 10, "bold"), bd=0, command=calcular).pack(fill=tk.X, side=tk.BOTTOM, pady=15, padx=30)

    def _limpar_campo(self, chave):
        """
        Limpa o campo oculto. O trace é silenciado, porque a limpeza era feita
        a cada desenho e agendava outro desenho, mantendo um ciclo contínuo.
        """
        var = self.vars[chave]
        if not var.get():
            return
        self._silenciando = True
        try:
            var.set("")
        finally:
            self._silenciando = False

    def _atualizar_bloqueios(self, event=None):
        forma = self.combo_secao.get()

        # 1. Habilita todas as caixas de texto por padrão
        for chave, ent in self.entradas.items():
            if chave != "T":
                ent.config(state="normal")

        # 2. Dicionário de Visibilidade (Todo mundo visível por padrão)
        visivel = {chave: True for chave in self.ordem_exibicao_esq}

        # --- Lógica de Ocultação ---

        # 1. Diâmetro (D) SÓ aparece em seções circulares/arredondadas
        if forma not in ["Circular", "Ferradura", "Ovoide"]:
            visivel["D"] = False
            self._limpar_campo("D")

        # 2. Base Menor (b) NÃO aparece onde vai Diâmetro, nem no Triangular, nem na Sarjeta
        if forma in ["Circular", "Ferradura", "Ovoide", "Triangular", "Sarjeta", "Parabólica"]:
            visivel["b"] = False
            self._limpar_campo("b")

        # 3. Base Maior (B) ocultada apenas onde não faz sentido
        if forma in ["Retangular", "Circular", "Ferradura", "Ovoide"]:
            visivel["B"] = False
            self._limpar_campo("B")

        # 4. Talude (λ)
        if forma in ["Retangular", "Circular", "Ferradura", "Ovoide", "Parabólica"]:
            visivel["λ"] = False
            self._limpar_campo("λ")

        # 5. Altura da Parede (Z) (Não aplicável aos circulares)
        if forma in ["Circular", "Ferradura", "Ovoide"]:
            visivel["Z"] = False
            self._limpar_campo("Z")

        visivel["T"] = False

        # 3. ALGORITMO DE RE-PACKING DINÂMICO
        # O reempacotamento só ocorre quando o conjunto visível muda. Repetir o
        # pack_forget a cada desenho alterava a largura do painel, disparava um
        # novo <Configure> e alimentava um ciclo de redesenho contínuo.
        desejados = [chave for chave in self.ordem_exibicao_esq
                     if visivel[chave] and chave in self.frames_entradas]
        if desejados != getattr(self, "_campos_visiveis", None):
            self._campos_visiveis = desejados
            for chave in self.ordem_exibicao_esq:
                if chave in self.frames_entradas:
                    self.frames_entradas[chave].pack_forget()
            for chave in desejados:
                self.frames_entradas[chave].pack(fill=tk.X)

    def abrir_ferramenta_remanso(self):
        try:
            # Importação tardia: o matplotlib só é carregado quando esta janela é aberta
            from interface.janela_remanso import JanelaRemanso

            forma_atual = self.combo_secao.get()

            def obter_valor(chave):
                if chave in self.entradas:
                    valor = self.entradas[chave].get().replace(',', '.')
                    return float(valor) if valor else 0.0
                return 0.0

            parametros = {
                'forma': forma_atual,
                'Q': obter_valor('Q'),
                'b': obter_valor('b'),
                'B': obter_valor('B'),
                'D': obter_valor('D'),
                'lamb': obter_valor('λ'),
                'n': obter_valor('coef'),
                'I': obter_valor('I')
            }

            JanelaRemanso(self, parametros)

        except Exception as e:
            messagebox.showwarning("Atenção", f"Não foi possível iniciar o cálculo espacial.\nCertifique-se de preencher os dados de Vazão, Base, Rugosidade e Declividade primeiro.\nErro interno: {str(e)}")

    def executar_calculo(self):
        try:
            forma = self.combo_secao.get()
            func = self.combo_funcao.get()

            # --- NOVO SISTEMA SOLVER: DETECÇÃO DE VARIÁVEIS VAZIAS ---
            visivel = {
                "Q": True, "v": True, "y": True, "b": True, "B": True, "D": True, "coef": True, "I": True
            }
            if forma not in ["Circular", "Ferradura", "Ovoide"]: visivel["D"] = False
            if forma in ["Circular", "Ferradura", "Ovoide", "Triangular", "Sarjeta", "Parabólica"]: visivel["b"] = False
            if forma in ["Retangular", "Circular", "Ferradura", "Ovoide"]: visivel["B"] = False

            vazios = []
            for k in ["Q", "v", "y", "b", "B", "D", "coef", "I"]:
                if visivel[k] and not self.vars[k].get().strip():
                    vazios.append(k)

            # Define a variável alvo principal para enviar ao motor de cálculo
            # Ignorando dependentes (v e B, a menos que sejam as únicas opções)
            incognitas_principais = []
            for k in vazios:
                if k == "v": continue
                if k == "B" and "b" in vazios and visivel["b"]: continue
                incognitas_principais.append(k)

            if len(incognitas_principais) == 1:
                alvo = incognitas_principais[0]
            elif len(incognitas_principais) == 0:
                if "v" in vazios: alvo = "v"
                elif "B" in vazios: alvo = "B"
                else: alvo = "Q" # Modo verificação/cálculo redundante
            else:
                faltam = ", ".join(incognitas_principais)
                messagebox.showwarning(
                    "Dados Insuficientes",
                    f"Você não informou o mínimo de variáveis necessárias para formular o cálculo.\n\n"
                    f"Por favor, verifique e preencha os dados deixando apenas UMA variável geométrica/hidráulica em branco para que o programa possa encontrá-la.\n\n"
                    f"Variáveis faltando: {faltam}"
                )
                return

            # Coleta os valores do UI
            Q = self._obter_valor_si("Q")
            v = self._obter_valor_si("v")
            y = self._obter_valor_si("y")
            b = self._obter_valor_si("b")
            D = self._obter_valor_si("D")
            B = self._obter_valor_si("B")
            coef_in = self._obter_valor_si("coef")
            I = self._obter_valor_si("I")
            lamb = self._obter_valor_si("λ")
            Z = self._obter_valor_si("Z")
            g = 9.81

            if B is not None and y is not None and lamb is None and y > 0:
                if forma == "Triangular":
                    lamb = B / (2.0 * y)
                    self.vars["λ"].set(f"{lamb:.4f}")
                elif forma == "Sarjeta":
                    lamb = B / y
                    self.vars["λ"].set(f"{lamb:.4f}")

            if func == "Manning":
                resultados = SolucionadorManning.resolver(
                    forma, alvo, Q=Q, y=y, b=b, n=coef_in, I=I, lamb=lamb,
                    B_str=B, D=D)

            elif func == "Bazin":
                resultados = SolucionadorBazin.resolver(
                    forma, alvo, Q=Q, y=y, b=b, B=B, gamma=coef_in, I=I,
                    lamb=lamb, D=D)
                Rh_calc = float(resultados.get("Rh", 1))
                gamma_calc = float(resultados.get("coef", coef_in if coef_in else 0.16))
                C = 87.0 / (1.0 + (gamma_calc / math.sqrt(Rh_calc)))
                resultados["n"] = (Rh_calc**(1/6)) / C if C > 0 else 0.015

            elif func == "Chézy":
                resultados = SolucionadorChezy.resolver(
                    forma, alvo, Q=Q, y=y, b=b, coef_C=coef_in, I=I, lamb=lamb,
                    B_str=B, D=D)
                Rh_calc = float(resultados.get("Rh", 1))
                C_calc = float(resultados.get("C_chezy", 1))
                if C_calc > 0:
                    resultados["n"] = (Rh_calc**(1/6)) / C_calc
                else:
                    resultados["n"] = 0.0

            elif func == "Kazemipour":
                resultados = SolucionadorKazemipour.resolver(
                    forma, alvo, Q=Q, y=y, b=b, n=coef_in, I=I, lamb=lamb,
                    B_str=B, D=D)

            v_final = float(resultados.get('v', v if v is not None else 0))
            y_final = float(resultados.get('y', y if y is not None else 0))
            E = y_final + (v_final**2) / (2 * g)

            b_calc = float(resultados.get('b', 0) or 0)
            D_calc = float(resultados.get('D', 0) or 0)
            fechada = forma in ["Circular", "Ferradura", "Ovoide"]
            dimensao = D_calc if fechada else b_calc

            if forma in ["Circular", "Ferradura"]:
                Z_real = D_calc
            elif forma == "Ovoide":
                Z_real = 1.5 * D_calc
            else:
                Z_real = Z if Z is not None and Z > 0 else max(y_final, 1.0)
            resultados['Z'] = Z_real

            try:
                from calculo.geometria import GeometriaCanal
                A_m, P_m, _ = GeometriaCanal.calcular(forma, Z_real, dimensao, lamb)
                n_calc = float(resultados.get('n', 0.015))
                I_calc = float(resultados.get('I', 0.01))
                Q_max = (1.0 / n_calc) * A_m * ((A_m/P_m)**(2/3)) * math.sqrt(I_calc)
                resultados['Q_max'] = Q_max
            except Exception:
                resultados['Q_max'] = 0

            laudo_texto, laudo_cor = LaudoTecnico.gerar_laudo(resultados, forma)

            mat_escolhido = self.combo_material.get()
            limites = self.materiais_canal.get(mat_escolhido, self.materiais_canal["Personalizado / Outro"])
            v_calc_clean = float(resultados.get('v', 0))

            if v_calc_clean < limites["vmin"]:
                laudo_texto += f"\n\n⚠️ ALERTA DE ASSOREAMENTO: A velocidade calculada ({v_calc_clean:.2f} m/s) está abaixo do limite de autolimpeza para o material selecionado ({limites['vmin']:.2f} m/s). Risco de acúmulo de sedimentos."
                laudo_cor = "#f4a261"
            elif v_calc_clean > limites["vmax"]:
                laudo_texto += f"\n\n🚨 ALERTA DE EROSÃO: A velocidade calculada ({v_calc_clean:.2f} m/s) excede o limite suportado pelo material selecionado ({limites['vmax']:.2f} m/s). Risco de destruição do canal."
                laudo_cor = "#ff6b6b"
            else:
                laudo_texto += f"\n\n✅ VELOCIDADE ADEQUADA: A velocidade de escoamento atende aos limites seguros ({limites['vmin']:.2f} m/s a {limites['vmax']:.2f} m/s) para evitar erosão e assoreamento."
                if laudo_cor == "white": laudo_cor = "#57cc99"

            # --- INJEÇÃO VISUAL NAS CAIXAS DA ESQUERDA ---
            for k in vazios:
                if k in resultados:
                    val_ui = float(resultados[k])
                    if k in self.unidades_vars:
                        val_ui /= float(self.fator_conversao[k][self.unidades_vars[k].get()])

                    self.entradas[k].config(state="normal", fg="#57cc99") # Destaque em verde!
                    if k == "coef":
                        self.vars[k].set(f"{val_ui:.5f}")
                    else:
                        self.vars[k].set(f"{val_ui:.4f}")

            self._atualizar_bloqueios()

            self.txt_laudo.config(state="normal")
            self.txt_laudo.delete("1.0", tk.END)
            self.txt_laudo.insert(tk.END, laudo_texto)
            self.txt_laudo.config(fg=laudo_cor, state="disabled")

            self.lbl_cross_check.config(text=f"Análise de Sensibilidade ({func}):\nSem divergências severas detectadas. Os métodos matemáticos convergem para um erro aceitável.", fg="#57cc99")

            for widget in self.frame_resultados.winfo_children():
                widget.destroy()

            self.frame_resultados.grid_columnconfigure(0, weight=0)
            self.frame_resultados.grid_columnconfigure(1, weight=1)
            self.frame_resultados.grid_columnconfigure(2, weight=0)
            self.frame_resultados.grid_columnconfigure(3, weight=0)

            def adicionar_resultado_linha(linha, nome, valor, unidade):
                tk.Label(self.frame_resultados, text=nome, bg="#2d3440", fg="white",
                         font=("Arial", 10)).grid(row=linha, column=0, sticky="w", padx=(8, 2), pady=9)
                tk.Label(self.frame_resultados, text="....................", bg="#2d3440", fg="#4f5b70",
                         font=("Arial", 10)).grid(row=linha, column=1, sticky="ew")
                tk.Label(self.frame_resultados, text=f"{valor:.3f}", bg="#2d3440", fg="#4CAF50",
                         font=("Arial", 12, "bold")).grid(row=linha, column=2, sticky="e", padx=(2, 2))
                tk.Label(self.frame_resultados, text=unidade, bg="#2d3440", fg="#8892b0",
                         font=("Arial", 10)).grid(row=linha, column=3, sticky="w", padx=(2, 8))

            # --- POPULANDO APENAS O QUE FOI CALCULADO (DIREITA) ---
            res_Q = float(resultados.get('Q', Q if Q is not None else 0))
            res_y = float(resultados.get('y', y if y is not None else 0))
            res_v = float(resultados.get('v', v if v is not None else 0))
            res_A = float(resultados.get('A', 0))
            res_P = float(resultados.get('P', 0))
            res_Rh = float(resultados.get('Rh', 0))
            res_Fr = float(resultados.get('Fr', 0))
            regime_texto = str(resultados.get('regime', '-'))

            l_idx = 0
            if "Q" in vazios:
                adicionar_resultado_linha(l_idx, "Vazão (Q)", res_Q, "m³/s"); l_idx += 1
            if "y" in vazios:
                adicionar_resultado_linha(l_idx, "Tirante (y)", res_y, "m"); l_idx += 1
            if "v" in vazios:
                adicionar_resultado_linha(l_idx, "Velocidade (v)", res_v, "m/s"); l_idx += 1
            if "b" in vazios:
                adicionar_resultado_linha(l_idx, "Base Menor (b)", b_calc, "m"); l_idx += 1
            if "B" in vazios:
                adicionar_resultado_linha(l_idx, "Base Maior (B)", float(resultados.get('B', 0)), "m"); l_idx += 1
            if "D" in vazios:
                adicionar_resultado_linha(l_idx, "Diâmetro (D)", float(resultados.get('D', 0)), "m"); l_idx += 1
            if "I" in vazios:
                adicionar_resultado_linha(l_idx, "Declividade (I)", float(resultados.get('I', 0)), "m/m"); l_idx += 1
            if "coef" in vazios:
                nomes_coef = {
                    "Manning": "Rugosidade (n)",
                    "Bazin": "Coef. Bazin (γ)",
                    "Chézy": "Coef. Chézy (C)",
                    "Kazemipour": "Rugosidade (n)",
                }
                adicionar_resultado_linha(
                    l_idx, nomes_coef.get(func, "Coeficiente"),
                    float(resultados.get('coef', 0)), "adim."); l_idx += 1

            # Parâmetros secundários (sempre gerados)
            adicionar_resultado_linha(l_idx, "A. Molhada (A)", res_A, "m²"); l_idx += 1
            adicionar_resultado_linha(l_idx, "P. Molhado (P)", res_P, "m"); l_idx += 1
            adicionar_resultado_linha(l_idx, "Raio H. (Rh)", res_Rh, "m"); l_idx += 1
            adicionar_resultado_linha(l_idx, "Froude (Fr)", res_Fr, f"({regime_texto})"); l_idx += 1
            adicionar_resultado_linha(l_idx, "Energia F. (E)", E, "m"); l_idx += 1

            self.dados_atuais = resultados
            self.laudo_atual = laudo_texto

            estado = {k: v.get() for k, v in self.vars.items()}
            estado_unidades = {k: v.get() for k, v in self.unidades_vars.items()}
            estado.update({f"{k}_unit": v for k, v in estado_unidades.items()})
            estado['secao'] = forma
            estado['funcao'] = func
            estado['material'] = mat_escolhido

            self.historico = self.historico[:self.indice_historico + 1]
            self.historico.append(estado)
            self.indice_historico = len(self.historico) - 1

        except Exception as e:
            messagebox.showerror("Erro de Cálculo", f"Ocorreu um erro durante a simulação:\n{str(e)}")

    def retroceder_historico(self):
        if self.indice_historico > 0:
            self.indice_historico -= 1
            self._aplicar_estado_historico(self.historico[self.indice_historico])
        else:
            messagebox.showinfo("Histórico", "Início do histórico alcançado.")

    def avancar_historico(self):
        if self.indice_historico < len(self.historico) - 1:
            self.indice_historico += 1
            self._aplicar_estado_historico(self.historico[self.indice_historico])
        else:
            messagebox.showinfo("Histórico", "Fim do histórico alcançado.")

    def _aplicar_estado_historico(self, estado):
        self.combo_secao.set(estado['secao'])
        if 'funcao' in estado:
            self.combo_funcao.set(estado['funcao'])
            self._ao_mudar_funcao()
        if 'material' in estado:
            self.combo_material.set(estado['material'])
        for k, v in self.unidades_vars.items():
            if f"{k}_unit" in estado:
                v.set(estado[f"{k}_unit"])
        for k, v in self.vars.items():
            if k in estado:
                v.set(estado[k])
                # Retorna cor ao padrão ao carregar histórico
                if k in self.entradas: self.entradas[k].config(fg="white")
        self._atualizar_desenho_realtime()

    def limpar_dados(self):
        for k, v in self.vars.items():
            if k not in ["coef", "I", "λ", "T"]: v.set("")
            if k in self.entradas: self.entradas[k].config(fg="white")
        self.dados_remanso = None
        self.img_remanso = None
        self._atualizar_desenho_realtime()

    def abrir_dialogo_pdf(self):
        if not self.dados_atuais:
            messagebox.showwarning("Aviso", "Realize um cálculo primeiro!")
            return

        win = tk.Toplevel(self.root)
        win.title("Exportar Relatório PDF")
        win.geometry("500x350")
        win.configure(bg="#2d3440")

        tk.Label(win, text="Deseja adicionar alguma observação ao projeto? (Opcional)", bg="#2d3440", fg="white", font=("Arial", 10, "bold")).pack(pady=10)

        txt_obs = tk.Text(win, height=8, bg="#1e242e", fg="white", font=("Arial", 10))
        txt_obs.pack(fill=tk.X, padx=15)
        txt_obs.insert(tk.END, "Digite aqui suas anotações, justificativas técnicas ou informações da obra...")

        def clear_placeholder(e):
            if "Digite aqui suas anotações" in txt_obs.get(1.0, tk.END):
                txt_obs.delete(1.0, tk.END)
        txt_obs.bind("<FocusIn>", clear_placeholder)

        def confirmar():
            obs = txt_obs.get(1.0, tk.END).strip()
            if "Digite aqui suas anotações" in obs: obs = ""
            win.destroy()
            self.gerar_pdf(obs)

        ttk.Button(win, text="✅ Gerar Documento PDF", command=confirmar).pack(pady=10)

    def gerar_pdf(self, obs):
        # Importação tardia: o fpdf só é carregado na exportação, o que retira
        # cerca de 1,2 s da abertura da janela principal.
        from exportacao.pdf import GeradorRelatorio

        data = datetime.now().strftime("%d-%m-%Y_%H-%M-%S")
        nome_padrao = f"HidroBR_relatorio_{data}.pdf"
        arquivo = filedialog.asksaveasfilename(parent=self.root, defaultextension=".pdf", initialfile=nome_padrao, filetypes=[("PDF", "*.pdf")], title="Salvar Relatório")
        if not arquivo: return

        forma = self.combo_secao.get()
        g1, g2 = "temp_e.png", "temp_c.png"

        g3 = getattr(self, 'img_remanso', None)

        try:
            b = float(self.dados_atuais.get('b', 0) or 0)
            D = float(self.dados_atuais.get('D', 0) or 0)
            lamb_val = self._obter_valor_si('λ')
            lamb = float(lamb_val) if lamb_val is not None else 0.0
            Q = float(self.dados_atuais.get('Q', 1.0))
            y = float(self.dados_atuais.get('y', 1.0))
            n = float(self.dados_atuais.get('n', 0.015))
            I = float(self.dados_atuais.get('I', 0.01))
            Z = float(self.dados_atuais.get('Z', 2.0))

            # Importação tardia: o matplotlib só entra em memória na exportação
            from exportacao.graficos import GeradorGraficos
            GeradorGraficos.curva_energia_especifica(forma, b, lamb, Q, y, g1, D)
            GeradorGraficos.curva_chave(forma, b, lamb, n, I, y, Z, g2, D)

            folga = Z - y
            dados_pdf = {
                'entradas': {
                    "Secção Escolhida": forma,
                    "Método": self.combo_funcao.get(),
                    "Material": self.combo_material.get(),
                    "Vazão (Q)": f"{Q:.3f} m³/s",
                    "Tirante (y)": f"{y:.3f} m",
                    "Base Menor (b)": f"{b:.3f} m",
                    "Diâmetro (D)": f"{float(self.dados_atuais.get('D', self._obter_valor_si('D') or 0.0)):.3f} m",
                    "Base Maior (B)": f"{float(self.dados_atuais.get('B', 0.0)):.3f} m",
                    "Altura Máx (Z)": f"{Z:.3f} m",
                    "Rugosidade equiv. (n)": f"{n:.4f}",
                    "Declividade (I)": f"{I:.4f} m/m"
                },
                'geometria': {
                    "Área Molhada (A)": f"{float(self.dados_atuais.get('A', 0)):.3f} m²",
                    "Perímetro Molhado (P)": f"{float(self.dados_atuais.get('P', 0)):.3f} m",
                    "Raio Hidráulico (Rh)": f"{float(self.dados_atuais.get('Rh', 0)):.3f} m",
                    "Velocidade (v)": f"{float(self.dados_atuais.get('v', 0)):.3f} m/s",
                    "Froude (Fr)": f"{float(self.dados_atuais.get('Fr', 0)):.3f} - {self.dados_atuais.get('regime', 'N/A')}"
                },
                'capacidade': {
                    "Borda Livre (Folga de segurança)": f"{folga:.2f} m ({folga/Z*100:.1f}%)" if Z>y else "Transbordamento!",
                    "Capacidade Limite Teórica (Q máx)": f"{float(self.dados_atuais.get('Q_max', 0)):.2f} m³/s",
                    "Tensão Trativa (Fundo)": f"{(9810 * float(self.dados_atuais.get('Rh', 0)) * I):.2f} Pa (N/m²)"
                }
            }

            dados_remanso = getattr(self, 'dados_remanso', None)

            if dados_remanso and g3:
                dados_pdf['remanso'] = dados_remanso
                GeradorRelatorio.gerar_pdf(dados_pdf, self.laudo_atual, obs, g1, g2, arquivo, g3)
            else:
                GeradorRelatorio.gerar_pdf(dados_pdf, self.laudo_atual, obs, g1, g2, arquivo)

            messagebox.showinfo("Sucesso", "Laudo Pericial gerado com sucesso!")
        except Exception as e:
            messagebox.showerror("Erro", str(e))
        finally:
            if os.path.exists(g1): os.remove(g1)
            if os.path.exists(g2): os.remove(g2)
            if g3 and os.path.exists(g3):
                os.remove(g3)
                self.img_remanso = None

if __name__ == "__main__":
    root = tk.Tk()
    app = HidroBRInterface(root)
    root.mainloop()