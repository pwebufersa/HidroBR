# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import messagebox
import os

# Importa o motor matemático que criamos
from motor_calculo.remanso import SolucionadorRemanso

class JanelaRemanso:
    def __init__(self, master, parametros_secao):
        """
        master: A janela principal do HidrON (interface.py)
        parametros_secao: Dicionário contendo os dados já preenchidos na tela principal (Q, b, n, I, etc.)
        """
        self.master = master
        self.parametros = parametros_secao
        
        # Configuração da Janela Flutuante (TopLevel)
        self.janela = tk.Toplevel(master.root)
        self.janela.title("EGV - Traçar Perfil de Remanso")
        self.janela.geometry("400x350")
        self.janela.resizable(False, False)
        
        # Cores padrão (Ajuste para as cores exatas do HidrON se necessário)
        self.cor_fundo = "#2C3E50" # Azul escuro/Cinza
        self.cor_painel = "#34495E"
        self.cor_texto = "#ECF0F1"
        self.cor_botao = "#2980B9"
        
        self.janela.configure(bg=self.cor_fundo)
        
        # Centraliza a janela flutuante na tela
        self.janela.transient(master.root)
        self.janela.grab_set()
        
        self.construir_widgets()

    def construir_widgets(self):
        # Título
        lbl_titulo = tk.Label(self.janela, text="Condições de Contorno do Espaço", 
                              font=("Arial", 14, "bold"), bg=self.cor_fundo, fg=self.cor_texto)
        lbl_titulo.pack(pady=15)
        
        # Frame central para organizar os inputs
        frame_inputs = tk.Frame(self.janela, bg=self.cor_painel, padx=20, pady=20)
        frame_inputs.pack(fill="both", expand=True, padx=20, pady=10)

        # 1. Comprimento do Trecho
        tk.Label(frame_inputs, text="Comprimento do Canal (L) [metros]:", 
                 font=("Arial", 10), bg=self.cor_painel, fg=self.cor_texto).pack(anchor="w")
        self.entry_comprimento = tk.Entry(frame_inputs, font=("Arial", 12), justify="center")
        self.entry_comprimento.pack(fill="x", pady=(0, 15))
        
        # 2. Tirante a Jusante (Condição de Contorno)
        tk.Label(frame_inputs, text="Tirante a Jusante (y) [metros]:\n(Ex: Nível do Rio ou Tirante Crítico)", 
                 font=("Arial", 10), bg=self.cor_painel, fg=self.cor_texto, justify="left").pack(anchor="w")
        self.entry_tirante_jusante = tk.Entry(frame_inputs, font=("Arial", 12), justify="center")
        self.entry_tirante_jusante.pack(fill="x", pady=(0, 20))
        
        # Botão de Ação alterado para indicar o anexo
        btn_calcular = tk.Button(self.janela, text="🌊 GERAR GRÁFICO E ANEXAR", 
                                 font=("Arial", 11, "bold"), bg=self.cor_botao, fg="white", 
                                 activebackground="#3498DB", cursor="hand2", borderwidth=0,
                                 command=self.processar_remanso)
        btn_calcular.pack(fill="x", padx=20, pady=20, ipady=8)

    def processar_remanso(self):
        try:
            # Captura os dados digitados na janelinha
            L_total = float(self.entry_comprimento.get().replace(',', '.'))
            y_inicial = float(self.entry_tirante_jusante.get().replace(',', '.'))
            
            if L_total <= 0 or y_inicial <= 0:
                raise ValueError("Os valores devem ser maiores que zero.")
            
            # Chama o motor matemático usando os dados da interface principal + dados desta janelinha
            resultados = SolucionadorRemanso.tracar_perfil_remanso(
                forma=self.parametros['forma'],
                b=self.parametros['b'],
                D=self.parametros.get('D', 0.0), # <-- ADICIONADO AQUI
                lamb=self.parametros['lamb'],
                n=self.parametros['n'],
                I=self.parametros['I'],
                Q=self.parametros['Q'],
                y_inicial=y_inicial,
                L_total=L_total,
                num_passos=100,
                sentido_montante=True
            )
            
            # Gera o gráfico interativo e injeta os dados na master
            self.exibir_grafico(resultados, L_total, y_inicial)
            
        except ValueError:
            messagebox.showerror("Erro de Entrada", "Por favor, insira valores numéricos válidos e maiores que zero.", parent=self.janela)
        except Exception as e:
            messagebox.showerror("Erro de Cálculo", f"Houve um problema ao processar a curva:\n{str(e)}", parent=self.janela)

    def exibir_grafico(self, resultados, L_total, y_inicial):
        """Renderiza o gráfico do matplotlib, salva a imagem e repassa os dados para a interface principal."""
        import matplotlib.pyplot as plt
        x = resultados["distancia"]
        z_fundo = resultados["cota_fundo"]
        nivel_agua = z_fundo + resultados["tirante"]
        
        plt.figure(figsize=(10, 5))
        plt.fill_between(x, z_fundo - 1, z_fundo, color='#8B4513', alpha=0.5, label='Leito do Canal')
        plt.fill_between(x, z_fundo, nivel_agua, color='#1E90FF', alpha=0.6, label='Lâmina d\'Água')
        plt.plot(x, z_fundo, color='brown', linewidth=2)
        plt.plot(x, nivel_agua, color='blue', linewidth=2)
        
        plt.title("HidrON - Análise de Escoamento Gradualmente Variado", fontweight='bold')
        plt.xlabel("Distância Longitudinal (m)")
        plt.ylabel("Cota (m)")
        plt.legend()
        plt.grid(True, linestyle='--', alpha=0.7)
        
        # --- ATUALIZAÇÃO PRINCIPAL: Extração para a Interface e Relatório ---
        caminho_img = "temp_remanso.png"
        plt.savefig(caminho_img, bbox_inches='tight') # Salva a figura invisível primeiro
        
        # Repassa o dicionário montado e a imagem salva para a classe App na interface.py
        if hasattr(self.master, 'dados_remanso'):
            tirante_final = resultados['tirante'][-1] if len(resultados['tirante']) > 0 else 0
            
            self.master.dados_remanso = {
                "Comprimento Analisado (L)": f"{L_total:.2f} m",
                "Tirante a Jusante (Contorno)": f"{y_inicial:.3f} m",
                "Tirante a Montante (Calculado)": f"{tirante_final:.3f} m"
            }
            self.master.img_remanso = caminho_img
            
            messagebox.showinfo("Sucesso", "Gráfico gerado e anexado ao Laudo Pericial com sucesso!\n\nFeche a janela do gráfico para continuar.", parent=self.janela)

        # Exibe na tela (interativo)
        plt.show()