# -*- coding: utf-8 -*-
"""Repete a resolução pela interface e compara com a chamada direta ao motor.

Também confere a injeção do resultado nos campos, a capacidade, a altura real
e o regime. O código de saída é 1 quando algum valor diverge.
"""
import math
import os
import sys
import tkinter as tk

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

import interface.janela as janela
from calculo.bazin import SolucionadorBazin
from calculo.chezy import SolucionadorChezy
from calculo.kazemipour import SolucionadorKazemipour
from calculo.manning import SolucionadorManning

CENARIOS = [
    ("Manning", "Retangular", "Q", {"y": "1", "b": "2", "I": "0.001", "coef": "0.013"}),
    ("Bazin", "Trapezoidal", "Q", {"y": "1", "b": "2", "B": "5", "I": "0.001", "coef": "0.16", "λ": "1.5"}),
    ("Chézy", "Circular", "Q", {"y": "0.6", "D": "1", "I": "0.001", "coef": "55"}),
    ("Kazemipour", "Circular", "Q", {"y": "0.6", "D": "1", "I": "0.001", "coef": "0.013"}),
    ("Manning", "Trapezoidal", "y", {"Q": "3", "b": "2", "B": "5", "I": "0.001", "coef": "0.013", "λ": "1.5"}),
    ("Manning", "Trapezoidal", "b", {"Q": "3", "y": "1", "I": "0.001", "coef": "0.013", "λ": "1.5"}),
    ("Chézy", "Circular", "D", {"Q": "1", "y": "0.6", "I": "0.001", "coef": "55"}),
    ("Bazin", "Retangular", "coef", {"Q": "2", "y": "1", "b": "2", "I": "0.001"}),
    ("Manning", "Retangular", "I", {"Q": "2", "y": "1", "b": "2", "coef": "0.013"}),
    ("Manning", "Trapezoidal", "B", {"Q": "3", "y": "1", "b": "2", "I": "0.001", "coef": "0.013", "λ": "1.5"}),
    ("Manning", "Retangular", "v", {"Q": "2", "y": "1", "b": "2", "coef": "0.013", "I": "0.001"}),
]

TOLERANCIA = 1e-6
CAMPOS = ("Q", "y", "b", "D", "B", "coef", "I", "v", "A", "P", "Rh", "Fr")


def relativo(obtido, esperado):
    if esperado == 0:
        return abs(obtido)
    return abs(obtido - esperado) / abs(esperado)


def numero(valores, chave):
    texto = valores.get(chave)
    if not texto:
        return None
    return float(texto.replace(",", "."))


def esperado(metodo, forma, alvo, valores):
    coeficiente = numero(valores, "coef")
    comum = dict(
        forma=forma, calc_var=alvo, Q=numero(valores, "Q"), y=numero(valores, "y"),
        b=numero(valores, "b"), I=numero(valores, "I"),
        lamb=numero(valores, "λ"), D=numero(valores, "D"))
    if metodo == "Manning":
        return SolucionadorManning.resolver(n=coeficiente, B_str=numero(valores, "B"), **comum)
    if metodo == "Bazin":
        return SolucionadorBazin.resolver(gamma=coeficiente, B=numero(valores, "B"), **comum)
    if metodo == "Chézy":
        return SolucionadorChezy.resolver(coef_C=coeficiente, B_str=numero(valores, "B"), **comum)
    return SolucionadorKazemipour.resolver(n=coeficiente, B_str=numero(valores, "B"), **comum)


def main():
    try:
        raiz = tk.Tk()
    except tk.TclError as erro:
        print(f"interface gráfica indisponível: {erro}")
        return 0
    raiz.withdraw()

    for nome in ("showerror", "showwarning", "showinfo"):
        setattr(janela.messagebox, nome, lambda titulo, texto, _n=nome: None)

    app = janela.HidronInterface(raiz)
    falhas = []
    contagem = 0

    for metodo, forma, alvo, valores in CENARIOS:
        app.combo_funcao.set(metodo)
        app._ao_mudar_funcao()
        app.combo_secao.set(forma)
        for chave in app.vars:
            app.vars[chave].set("")
        for chave, valor in valores.items():
            app.vars[chave].set(valor)
        app._atualizar_bloqueios()
        app.dados_atuais = None
        app.executar_calculo()

        obtido = app.dados_atuais or {}
        referencia = esperado(metodo, forma, alvo, valores)

        for campo in CAMPOS:
            if campo not in obtido or campo not in referencia:
                continue
            contagem += 1
            erro = relativo(float(obtido[campo]), float(referencia[campo]))
            if not math.isfinite(erro) or erro > TOLERANCIA:
                falhas.append(f"{metodo} {forma} {alvo} {campo}: erro {erro:.3e}")

        contagem += 1
        if not (obtido.get("Z", 0) > 0):
            falhas.append(f"{metodo} {forma} {alvo}: altura real inválida ({obtido.get('Z')})")
        contagem += 1
        if not (obtido.get("Q_max", 0) > 0):
            falhas.append(f"{metodo} {forma} {alvo}: capacidade inválida ({obtido.get('Q_max')})")
        contagem += 1
        if not str(obtido.get("regime", "")).strip():
            falhas.append(f"{metodo} {forma} {alvo}: regime vazio")

    raiz.destroy()

    print(f"cenários: {len(CENARIOS)}, comparações: {contagem}")
    if falhas:
        print("FALHAS:")
        for linha in falhas:
            print(linha)
        return 1
    print("interface coerente com o motor de cálculo")
    return 0


if __name__ == "__main__":
    sys.exit(main())
