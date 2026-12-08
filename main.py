# -*- coding: utf-8 -*-
# =====================================================================
# HidroBR - Inicializador
# =====================================================================

import sys
import tkinter as tk
from tkinter import ttk, messagebox
from interface.janela import HidroBRInterface

def main():
    try:
        root = tk.Tk()

        # Define o tema do ttk para um visual mais limpo e moderno
        style = ttk.Style(root)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        root.app = HidroBRInterface(root)
        root.mainloop()

    except Exception as e:
        # Aviso ao usuário quando a interface não chega a carregar
        root = tk.Tk()
        root.withdraw() # Oculta a janela principal vazia
        messagebox.showerror("Erro Crítico", f"Falha ao iniciar o HidroBR:\n{str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()