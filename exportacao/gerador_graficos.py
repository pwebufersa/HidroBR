# -*- coding: utf-8 -*-
import numpy as np
import os
from motor_calculo.geometrias import GeometriaCanal

class GeradorGraficos:
    
    @staticmethod
    def curva_energia_especifica(forma, b, lamb, Q, y_atual, caminho_salvar, D=0.0):
        # Importação tardia: o matplotlib só entra em memória quando há gráfico a gerar
        import matplotlib.pyplot as plt
        ys = np.linspace(0.05, max(y_atual * 3, 2.0), 100)
        Es, ys_validos = [], []
        
        # Define se a dimensão principal para o cálculo será a Base (b) ou o Diâmetro (D)
        dimensao_base = D if forma in ["Circular", "Ovoide", "Ferradura"] and D > 0 else b
        
        for y_teste in ys:
            try:
                A, _, _ = GeometriaCanal.calcular(forma, y_teste, dimensao_base, lamb)
                if A > 0:
                    v = Q / A
                    E = y_teste + (v**2) / (2 * 9.81)
                    Es.append(E)
                    ys_validos.append(y_teste)
            except: continue

        plt.figure(figsize=(6, 4))
        plt.plot(Es, ys_validos, color="#1c75bc", linewidth=2)
        try:
            A_atual, _, _ = GeometriaCanal.calcular(forma, y_atual, dimensao_base, lamb)
            E_atual = y_atual + ((Q/A_atual)**2) / (2 * 9.81)
            plt.scatter([E_atual], [y_atual], color="#ff6b6b", s=60, zorder=5)
            plt.axhline(y=y_atual, color='grey', linestyle='--', alpha=0.5)
        except: pass

        plt.title("Energia Específica (E x y)", fontsize=10, fontweight='bold')
        plt.xlabel("Energia E (m)", fontsize=9)
        plt.ylabel("Tirante y (m)", fontsize=9)
        plt.grid(True, linestyle=":", alpha=0.7)
        plt.tight_layout()
        plt.savefig(caminho_salvar, dpi=200)
        plt.close()
        return caminho_salvar

    @staticmethod
    def curva_chave(forma, b, lamb, n, I, y_atual, Z, caminho_salvar, D=0.0):
        import matplotlib.pyplot as plt
        ys = np.linspace(0.05, max(Z, y_atual * 1.5), 100)
        Qs, ys_validos = [], []
        
        # Define se a dimensão principal para o cálculo será a Base (b) ou o Diâmetro (D)
        dimensao_base = D if forma in ["Circular", "Ovoide", "Ferradura"] and D > 0 else b
        
        for y_teste in ys:
            try:
                A, P, _ = GeometriaCanal.calcular(forma, y_teste, dimensao_base, lamb)
                if A > 0 and P > 0:
                    Rh = A / P
                    Q = (1.0 / n) * A * (Rh**(2/3)) * np.sqrt(I)
                    Qs.append(Q)
                    ys_validos.append(y_teste)
            except: continue

        plt.figure(figsize=(6, 4))
        plt.plot(Qs, ys_validos, color="#57cc99", linewidth=2)
        try:
            A_atual, P_atual, _ = GeometriaCanal.calcular(forma, y_atual, dimensao_base, lamb)
            Q_atual = (1.0 / n) * A_atual * ((A_atual/P_atual)**(2/3)) * np.sqrt(I)
            plt.scatter([Q_atual], [y_atual], color="#ff6b6b", s=60, zorder=5)
        except: pass

        plt.title("Curva Chave (Q x y)", fontsize=10, fontweight='bold')
        plt.xlabel("Vazão Q (m³/s)", fontsize=9)
        plt.ylabel("Tirante y (m)", fontsize=9)
        plt.grid(True, linestyle=":", alpha=0.7)
        plt.tight_layout()
        plt.savefig(caminho_salvar, dpi=200)
        plt.close()
        return caminho_salvar

    @staticmethod
    def perfil_remanso(distancias, tirantes, yn, yc, caminho_salvar):
        """
        Gera o gráfico do perfil longitudinal do fluxo d'água (Remanso).
        """
        import matplotlib.pyplot as plt
        plt.figure(figsize=(8, 4))
        
        # Superfície da água
        plt.plot(distancias, tirantes, color="#2980b9", linewidth=2.5, label="Perfil d'água")
        
        # Preenchimento visual da água
        plt.fill_between(distancias, 0, tirantes, color="#3498db", alpha=0.2)
        
        # Linha de Fundo do canal (Referencial zero)
        plt.plot(distancias, np.zeros_like(distancias), color="#2c3e50", linewidth=3, label="Fundo do Canal")
        
        # Linhas de referência (Normal e Crítica)
        if yn > 0:
            plt.axhline(y=yn, color="#27ae60", linestyle="--", linewidth=1.5, label=f"Normal (yn={yn:.2f}m)")
        if yc > 0:
            plt.axhline(y=yc, color="#e74c3c", linestyle=":", linewidth=1.5, label=f"Crítico (yc={yc:.2f}m)")

        plt.title("Perfil Longitudinal (Remanso)", fontsize=11, fontweight='bold')
        plt.xlabel("Distância Longitudinal (m)", fontsize=10)
        plt.ylabel("Tirante y (m)", fontsize=10)
        
        plt.legend(loc="best", fontsize=9)
        plt.grid(True, linestyle="--", alpha=0.6)
        
        plt.tight_layout()
        plt.savefig(caminho_salvar, dpi=200)
        plt.close()
        return caminho_salvar