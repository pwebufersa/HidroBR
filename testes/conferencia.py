# -*- coding: utf-8 -*-
"""Confere os quatro solucionadores nas oito seções e em cada incógnita.

Cada solução é comparada com a mesma grandeza obtida por uma chamada direta,
e o erro relativo precisa ficar abaixo de 1e-6. O código de saída é 1 quando
alguma solução diverge.
"""
import math
import os
import sys
import time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from calculo.bazin import SolucionadorBazin
from calculo.chezy import SolucionadorChezy
from calculo.kazemipour import SolucionadorKazemipour
from calculo.manning import SolucionadorManning
from normas.laudo import LaudoTecnico

METODOS = {
    "Manning": (SolucionadorManning, "n", 0.013),
    "Bazin": (SolucionadorBazin, "gamma", 0.16),
    "Chézy": (SolucionadorChezy, "coef_C", 55.0),
    "Kazemipour": (SolucionadorKazemipour, "n", 0.013),
}

CASOS = [
    ("Retangular", dict(b=2.0, y=1.0, lamb=0.0), ["Q", "y", "b", "B", "coef", "I", "v"]),
    ("Trapezoidal", dict(b=2.0, y=1.0, lamb=1.5), ["Q", "y", "b", "B", "coef", "I", "v"]),
    ("Triangular", dict(b=0.0, y=1.0, lamb=1.5), ["Q", "y", "B", "coef", "I", "v"]),
    ("Circular", dict(b=0.0, D=1.0, y=0.6, lamb=0.0), ["Q", "y", "D", "coef", "I", "v"]),
    ("Sarjeta", dict(b=0.0, y=0.1, lamb=2.0), ["Q", "y", "B", "coef", "I", "v"]),
    ("Parabólica", dict(b=2.0, y=1.0, lamb=0.0), ["Q", "y", "b", "B", "coef", "I", "v"]),
    ("Ferradura", dict(b=0.0, D=1.0, y=0.7, lamb=0.0), ["Q", "y", "D", "coef", "I", "v"]),
    ("Ovoide", dict(b=0.0, D=1.0, y=0.9, lamb=0.0), ["Q", "y", "D", "coef", "I", "v"]),
    ("Retangular", dict(b=5.0, y=0.5, lamb=0.0), ["Q", "y", "b", "B", "coef", "I", "v"]),
    ("Trapezoidal", dict(b=3.0, y=1.2, lamb=2.0), ["Q", "y", "b", "B", "coef", "I", "v"]),
    ("Parabólica", dict(b=4.0, y=1.5, lamb=0.0), ["Q", "y", "b", "B", "coef", "I", "v"]),
    ("Circular", dict(b=0.0, D=1.5, y=0.9, lamb=0.0), ["Q", "y", "D", "coef", "I", "v"]),
    ("Ferradura", dict(b=0.0, D=1.2, y=0.8, lamb=0.0), ["Q", "y", "D", "coef", "I", "v"]),
]

TOLERANCIA = 1e-6


def relativo(obtido, esperado):
    if esperado == 0:
        return abs(obtido)
    return abs(obtido - esperado) / abs(esperado)


def chamar(classe, nome, forma, base, alvo=None, Q=None):
    chave, coeficiente = METODOS[nome][1], METODOS[nome][2]
    argumentos = dict(
        forma=forma, Q=Q, y=base.get("y"), b=base.get("b"), I=0.001,
        lamb=base.get("lamb"), D=base.get("D"))
    if nome == "Bazin":
        argumentos.update(gamma=None if alvo == "coef" else coeficiente, B=None)
    elif nome == "Chézy":
        argumentos.update(coef_C=None if alvo == "coef" else coeficiente, B_str=None)
    else:
        argumentos[chave] = None if alvo == "coef" else coeficiente

    if alvo is None:
        argumentos["calc_var"] = "Q"
    else:
        argumentos["calc_var"] = alvo
        if alvo == "y":
            argumentos["y"] = None
        elif alvo in ("b", "D"):
            argumentos[alvo] = None
    return classe.resolver(**argumentos)


def executar():
    falhas = []
    contagem = 0
    inicio = time.perf_counter()

    for nome, (classe, chave, coeficiente) in METODOS.items():
        for forma, base, incognitas in CASOS:
            if nome == "Kazemipour" and forma not in ("Circular", "Ferradura", "Ovoide"):
                continue
            referencia = chamar(classe, nome, forma, base)
            Q = float(referencia["Q"])
            if not math.isfinite(Q) or Q <= 0:
                falhas.append(f"{nome} {forma} Q: referência inválida ({Q})")
                continue

            for alvo in incognitas:
                try:
                    resultado = chamar(classe, nome, forma, base, alvo=alvo, Q=Q)
                except Exception as erro:
                    falhas.append(f"{nome} {forma} {alvo}: exceção {erro!r}")
                    continue

                contagem += 1
                if alvo == "B":
                    obtido, esperado = resultado["B"], referencia["B"]
                elif alvo == "coef":
                    obtido, esperado = resultado["coef"], coeficiente
                elif alvo == "v":
                    obtido, esperado = resultado["v"], referencia["v"]
                elif alvo == "I":
                    obtido, esperado = resultado["I"], 0.001
                else:
                    obtido, esperado = resultado[alvo], referencia[alvo]

                erro = relativo(float(obtido), float(esperado))
                if not math.isfinite(erro) or erro > TOLERANCIA:
                    falhas.append(
                        f"{nome} {forma} {alvo}: erro {erro:.3e} "
                        f"(obtido {obtido!r}, esperado {esperado!r})")

    duracao = time.perf_counter() - inicio
    return contagem, falhas, duracao


def conferir_alertas():
    """Confere a ordem das comparações de velocidade no laudo de canal aberto.

    O aviso torrencial precisa vir antes do aviso de velocidade alta, porque toda
    velocidade acima de 5 m/s também é maior que 3 m/s.
    """
    falhas = []
    comum = dict(Fr=0.4, y=1.0, b=2.0, D=0.0, n=0.013,
                 regime="Subcrítico (Fluvial)")
    esperados = [
        (1.0, LaudoTecnico.COR_VERDE, False),
        (4.0, LaudoTecnico.COR_LARANJA, False),
        (6.0, LaudoTecnico.COR_VERMELHA, True),
    ]
    for velocidade, cor, torrencial in esperados:
        texto, obtida = LaudoTecnico.gerar_laudo(
            dict(comum, v=velocidade), "Retangular")
        if obtida != cor:
            falhas.append(f"alerta v={velocidade}: cor {obtida}, esperada {cor}")
        if ("torrencial" in texto.lower()) != torrencial:
            falhas.append(f"alerta v={velocidade}: aviso torrencial incorreto")
    return falhas


def main():
    contagem, falhas, duracao = executar()
    falhas.extend(conferir_alertas())
    print(f"casos avaliados: {contagem}")
    print(f"tempo total: {duracao:.3f} s")
    print(f"média por solução: {duracao / max(contagem, 1) * 1000:.2f} ms")
    print("alertas de velocidade conferidos: 3")
    if falhas:
        print("FALHAS:")
        for linha in falhas:
            print(linha)
        return 1
    print("todas as soluções convergiram dentro da tolerância")
    return 0


if __name__ == "__main__":
    sys.exit(main())
