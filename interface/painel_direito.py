# -*- coding: utf-8 -*-
import tkinter as tk

class PainelDireito:
    """Classe responsável por renderizar o painel direito de Resultados e Sensibilidade."""
    
    def __init__(self, parent, command_toggle):
        self.painel_dir = tk.Frame(parent, bg="#1e242e", width=280)
        self.painel_dir.pack(side=tk.RIGHT, fill=tk.Y)
        self.painel_dir.pack_propagate(False) 

        tk.Label(self.painel_dir, text="RESULTADOS (SI)", bg="#1e242e", fg="#57cc99", font=("Arial", 12, "bold")).pack(pady=10)

        self.frame_resultados = tk.Frame(self.painel_dir, bg="#2d3440", width=280, height=280)
        self.frame_resultados.pack(fill=tk.X, padx=5)
        self.frame_resultados.grid_propagate(False) 
        
        self.btn_sensibility = tk.Button(self.painel_dir, text="🔍 Verificação de Sensibilidade", bg="#2a3240", fg="#e6af2e",
                                         activebackground="#3a4454", activeforeground="#f1c40f",
                                         font=("Arial", 10, "bold"), bd=1, relief="solid", pady=5,
                                         command=command_toggle)
        self.btn_sensibility.pack(fill=tk.X, pady=(15, 5), padx=5)

        self.frame_cross_check = tk.Frame(self.painel_dir, bg="#151921", bd=1, relief="solid")
        self.lbl_cross_check = tk.Label(self.frame_cross_check, text="Sugestões e verificação de precisão > 15% aparecerão aqui após o cálculo.",
                                        bg="#151921", fg="#a0aab5", font=("Arial", 9, "italic"), justify=tk.LEFT, wraplength=260)
        self.lbl_cross_check.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)