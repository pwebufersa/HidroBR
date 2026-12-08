# -*- coding: utf-8 -*-
# =====================================================================
# HidrON - Inicializador
# =====================================================================

import sys
import tkinter as tk
from tkinter import ttk, messagebox # Adicionado ttk e messagebox
from interface.interface import HidronInterface

def main():
    try:
        root = tk.Tk()
        
        # Define o tema do ttk para um visual mais limpo e moderno
        style = ttk.Style(root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
            
        app = HidronInterface(root)
        root.mainloop()
        
    except Exception as e:
        # Tratamento de erro básico caso a interface falhe ao carregar
        root = tk.Tk()
        root.withdraw() # Oculta a janela principal vazia
        messagebox.showerror("Erro Crítico", f"Falha ao iniciar o HidrON:\n{str(e)}")
        sys.exit(1)
 
if __name__ == "__main__":
    main()