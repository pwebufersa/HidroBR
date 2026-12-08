# -*- coding: utf-8 -*-
"""Verificações de precisão do motor de cálculo.

A busca por bisseção é comparada com uma referência em Decimal de 50 dígitos,
os quatro métodos são confrontados entre si quando os coeficientes os tornam
equivalentes, e a consistência de área, perímetro, raio hidráulico, velocidade
e Froude é conferida em todas as seções. O código de saída é 1 quando alguma
verificação falha.
"""
import math
import os
import sys
from decimal import Decimal, getcontext

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from calculo.bazin import SolucionadorBazin
from calculo.chezy import SolucionadorChezy
from calculo.geometria import GeometriaCanal
from calculo.kazemipour import SolucionadorKazemipour
from calculo.manning import SolucionadorManning
from calculo.numerico import GRAVIDADE
from testes.conferencia import CASOS, METODOS

getcontext().prec = 50


class Conferencia:
    def __init__(self):
        self.contagem = 0
        self.falhas = []

    def perto(self, nome, obtido, esperado, tolerancia=1e-9):
        self.contagem += 1
        if esperado == 0:
            erro = abs(obtido)
        else:
            erro = abs(obtido - esperado) / abs(esperado)
        if not math.isfinite(erro) or erro > tolerancia:
            self.falhas.append(f"{nome}: erro {erro:.3e} (obtido {obtido!r}, esperado {esperado!r})")

    def verdadeiro(self, nome, condicao, detalhe=""):
        self.contagem += 1
        if not condicao:
            self.falhas.append(f"{nome}: {detalhe}")


def q_manning_decimal(forma, y, b, lamb, n, I):
    y = Decimal(str(y))
    b = Decimal(str(b))
    lamb = Decimal(str(lamb))
    if forma == "Retangular":
        area = b * y
        perimetro = b + 2 * y
    elif forma == "Trapezoidal":
        area = (b + lamb * y) * y
        perimetro = b + 2 * y * (1 + lamb * lamb).sqrt()
    else:
        area = lamb * y * y
        perimetro = 2 * y * (1 + lamb * lamb).sqrt()
    raio = area / perimetro
    return (Decimal(1) / n) * area * (raio ** (Decimal(2) / Decimal(3))) * I.sqrt()


def raiz_decimal(forma, b, lamb, n, I, Q):
    Q = Decimal(str(Q))
    minimo, maximo = Decimal("1e-9"), Decimal("10")

    def funcao(tirante):
        return q_manning_decimal(forma, tirante, b, lamb, n, I) - Q

    while funcao(maximo) < 0:
        maximo *= 2
    for _ in range(300):
        meio = (minimo + maximo) / 2
        if funcao(meio) > 0:
            maximo = meio
        else:
            minimo = meio
        if maximo - minimo < Decimal("1e-30") * max(Decimal(1), meio):
            break
    return (minimo + maximo) / 2


def conferir_geometria(conferencia):
    A, P, B = GeometriaCanal.calcular("Retangular", 1.0, 2.0, 0.0)
    conferencia.perto("área retangular", A, 2.0, 1e-15)
    conferencia.perto("perímetro retangular", P, 4.0, 1e-15)
    conferencia.perto("topo retangular", B, 2.0, 1e-15)

    A, P, B = GeometriaCanal.calcular("Trapezoidal", 1.0, 2.0, 1.5)
    raiz = math.sqrt(1 + 1.5 ** 2)
    conferencia.perto("área trapezoidal", A, 3.5, 1e-15)
    conferencia.perto("perímetro trapezoidal", P, 2 + 2 * raiz, 1e-15)
    conferencia.perto("topo trapezoidal", B, 5.0, 1e-15)

    A, P, B = GeometriaCanal.calcular("Triangular", 1.0, 0.0, 1.5)
    conferencia.perto("área triangular", A, 1.5, 1e-15)
    conferencia.perto("perímetro triangular", P, 2 * raiz, 1e-15)
    conferencia.perto("topo triangular", B, 3.0, 1e-15)

    A, P, B = GeometriaCanal.calcular("Sarjeta", 0.2, 0.0, 2.0)
    conferencia.perto("área sarjeta", A, 0.5 * 2.0 * 0.2 ** 2, 1e-15)
    conferencia.perto("perímetro sarjeta", P, 0.2 + 0.2 * math.sqrt(5), 1e-15)

    for tirante in (0.1, 0.25, 0.5, 0.75, 0.99):
        theta = 2 * math.acos(1 - 2 * tirante)
        A, P, B = GeometriaCanal.calcular("Circular", tirante, 0.0, 0.0, D=1.0)
        conferencia.perto(f"área circular y={tirante}", A, (theta - math.sin(theta)) / 8, 1e-14)
        conferencia.perto(f"perímetro circular y={tirante}", P, theta / 2, 1e-14)

    A, P, _ = GeometriaCanal.calcular("Circular", 1.0, 0.0, 0.0, D=2.0)
    conferencia.perto("meia seção circular", A, math.pi * 4 / 8, 1e-14)
    conferencia.perto("meio perímetro circular", P, math.pi, 1e-14)

    A, P, _ = GeometriaCanal.calcular("Ovoide", 1.5, 0.0, 0.0, D=1.0)
    conferencia.perto("área do ovoide cheio", A, 1.1485, 1e-6)
    conferencia.perto("perímetro do ovoide cheio", P, 3.9269, 1e-6)

    A, P, _ = GeometriaCanal.calcular("Ferradura", 1.0, 0.0, 0.0, D=1.0)
    conferencia.perto("área da ferradura cheia", A, math.pi / 4, 1e-6)

    largura, tirante, intervalos = 2.0, 1.0, 200000
    B = largura * math.sqrt(tirante)
    a = B / 2
    k = tirante / a ** 2
    passo = a / intervalos
    integral = 0.0
    for i in range(intervalos + 1):
        x = i * passo
        peso = 1 if i in (0, intervalos) else (4 if i % 2 else 2)
        integral += peso * math.sqrt(1 + (2 * k * x) ** 2)
    integral *= passo / 3
    _, P, _ = GeometriaCanal.calcular("Parabólica", tirante, largura, 0.0)
    conferencia.perto("perímetro parabólico por integração", P, 2 * integral, 2e-9)


def conferir_bissecao(conferencia):
    coeficiente = Decimal("0.013")
    declividade = Decimal("0.001")
    for forma, b, lamb, Q in (
            ("Retangular", 2.0, 0.0, 3.0),
            ("Trapezoidal", 2.0, 1.5, 6.0),
            ("Triangular", 0.0, 1.5, 1.5)):
        esperado = raiz_decimal(forma, b, lamb, coeficiente, declividade, Q)
        resultado = SolucionadorManning.resolver(
            forma=forma, calc_var="y", Q=Q, y=None, b=b, n=float(coeficiente),
            I=float(declividade), lamb=lamb)
        conferencia.perto(f"tirante {forma} contra Decimal", resultado["y"], float(esperado), 1e-8)

        refeita = q_manning_decimal(
            forma, resultado["y"], b, lamb, coeficiente, declividade)
        conferencia.perto(f"vazão refeita {forma}", float(refeita), Q, 1e-9)


def conferir_coeficiente(conferencia):
    resultado = SolucionadorManning.resolver(
        forma="Trapezoidal", calc_var="Q", Q=None, y=1.0, b=2.0, n=0.013,
        I=0.001, lamb=1.5)
    Q, y, b, lamb = resultado["Q"], resultado["y"], resultado["b"], 1.5
    area = (b + lamb * y) * y
    perimetro = b + 2 * y * math.sqrt(1 + lamb ** 2)
    raio = area / perimetro
    v = Q / area
    esperado = raio ** (2 / 3) * math.sqrt(0.001) / v
    conferencia.perto("coeficiente de Manning", resultado["coef"], esperado, 1e-12)


def conferir_equivalencia(conferencia):
    base = dict(forma="Trapezoidal", Q=None, y=1.0, b=2.0, I=0.001, lamb=1.5)
    manning = SolucionadorManning.resolver(calc_var="Q", n=0.013,
                                           B_str=None, D=None, **base)
    area, perimetro = manning["A"], manning["P"]
    raio = area / perimetro
    velocidade = manning["v"]

    C = raio ** (1 / 6) / 0.013
    chezy = SolucionadorChezy.resolver(calc_var="Q", coef_C=C, B_str=None, D=None, **base)
    conferencia.perto("Chézy equivalente a Manning", chezy["Q"], manning["Q"], 1e-12)

    gamma = math.sqrt(raio) * (87.0 / C - 1.0)
    bazin = SolucionadorBazin.resolver(calc_var="Q", gamma=gamma, B=None, D=None, **base)
    conferencia.perto("Bazin equivalente a Manning", bazin["Q"], manning["Q"], 1e-12)

    circular = dict(forma="Circular", Q=None, y=0.6, b=0.0, I=0.001, lamb=0.0, D=1.0)
    kazemipour = SolucionadorKazemipour.resolver(calc_var="Q", n=0.013, B_str=None, **circular)
    raio_equivalente = (kazemipour["A"] / kazemipour["P"]) / kazemipour["Psi"]
    esperado = (1 / 0.013) * kazemipour["A"] * raio_equivalente ** (2 / 3) * math.sqrt(0.001)
    conferencia.perto("Kazemipour coerente com o fator de forma", kazemipour["Q"], esperado, 1e-12)

    conferencia.perto("Chézy devolve a declividade",
                      SolucionadorChezy.resolver(
                          forma="Trapezoidal", calc_var="I", Q=manning["Q"], y=1.0, b=2.0,
                          coef_C=C, I=None, lamb=1.5, B_str=None)["I"], 0.001, 1e-12)
    conferencia.verdadeiro("velocidade de Chézy igual à de Manning",
                           abs(chezy["v"] - velocidade) / velocidade < 1e-12)


def conferir_consistencia(conferencia):
    for nome, (classe, chave, coeficiente) in METODOS.items():
        for forma, base, _ in CASOS:
            if nome == "Kazemipour" and forma not in ("Circular", "Ferradura", "Ovoide"):
                continue
            argumentos = dict(
                forma=forma, calc_var="Q", Q=None, y=base.get("y"), b=base.get("b"),
                I=0.001, lamb=base.get("lamb"), D=base.get("D"))
            if nome == "Bazin":
                argumentos.update(gamma=coeficiente, B=None)
            elif nome == "Chézy":
                argumentos.update(coef_C=coeficiente, B_str=None)
            else:
                argumentos[chave] = coeficiente
            r = classe.resolver(**argumentos)
            rotulo = f"{nome} {forma}"

            conferencia.verdadeiro(f"{rotulo} área positiva", r["A"] > 0, r["A"])
            conferencia.verdadeiro(f"{rotulo} perímetro positivo", r["P"] > 0, r["P"])
            conferencia.verdadeiro(f"{rotulo} topo positivo", r["B"] > 0, r["B"])
            conferencia.perto(f"{rotulo} velocidade", r["v"], r["Q"] / r["A"], 1e-12)
            conferencia.perto(f"{rotulo} raio hidráulico", r["Rh"], r["A"] / r["P"], 1e-12)
            conferencia.perto(f"{rotulo} Froude", r["Fr"],
                              r["v"] / math.sqrt(GRAVIDADE * r["A"] / r["B"]), 1e-12)
            conferencia.verdadeiro(f"{rotulo} regime", bool(r["regime"]), r["regime"])
            conferencia.verdadeiro(f"{rotulo} largura do topo coerente",
                                   r["B_topo"] == r["B"], r["B_topo"])


def conferir_limites(conferencia):
    for Q in (1e-3, 3.0, 100.0):
        r = SolucionadorManning.resolver(
            forma="Retangular", calc_var="y", Q=Q, y=None, b=2.0, n=0.013,
            I=0.001, lamb=0.0)
        conferencia.verdadeiro(f"tirante finito para Q={Q}", math.isfinite(r["y"]), r["y"])
        conferencia.verdadeiro(f"tirante positivo para Q={Q}", r["y"] > 0, r["y"])
        conferencia.perto(f"vazão refeita para Q={Q}", r["v"] * r["A"], Q, 1e-8)

    for Q in (1e-3, 0.3, 0.7):
        r = SolucionadorManning.resolver(
            forma="Circular", calc_var="y", Q=Q, y=None, b=0.0, n=0.013,
            I=0.001, lamb=0.0, D=1.0)
        conferencia.verdadeiro(f"tirante circular finito para Q={Q}",
                               math.isfinite(r["y"]), r["y"])
        conferencia.verdadeiro(f"tirante circular dentro do tubo para Q={Q}",
                               0 < r["y"] < 1.0, r["y"])
        conferencia.perto(f"vazão circular refeita para Q={Q}", r["v"] * r["A"], Q, 1e-8)


def conferir_monotonia(conferencia):
    """Nos canais abertos a vazão cresce com o tirante.

    Nas seções fechadas a curva tem máximo perto do topo, porque o perímetro
    molhado cresce mais que a área, então apenas a positividade é conferida.
    """
    for forma, base, _ in CASOS:
        if forma in ("Circular", "Ferradura", "Ovoide"):
            altura = 1.45 if forma == "Ovoide" else 0.99
            for passo in range(1, 31):
                tirante = altura * passo / 30
                A, P, _ = GeometriaCanal.calcular(
                    forma, tirante, base.get("b", 0.0), base.get("lamb", 0.0),
                    base.get("D", 0.0))
                vazao = (1 / 0.013) * A * (A / P) ** (2 / 3) * math.sqrt(0.001)
                conferencia.verdadeiro(
                    f"vazão positiva em {forma}, y={tirante:.3f}", vazao > 0, vazao)
            continue

        altura = 1.2
        anterior = -1.0
        for passo in range(1, 31):
            tirante = altura * passo / 30
            A, P, _ = GeometriaCanal.calcular(forma, tirante, base.get("b", 0.0),
                                              base.get("lamb", 0.0), base.get("D", 0.0))
            vazao = (1 / 0.013) * A * (A / P) ** (2 / 3) * math.sqrt(0.001)
            conferencia.verdadeiro(
                f"vazão cresce com o tirante em {forma}, y={tirante:.3f}",
                vazao > anterior, f"{vazao} depois de {anterior}")
            anterior = vazao


def main():
    conferencia = Conferencia()
    conferir_geometria(conferencia)
    conferir_bissecao(conferencia)
    conferir_coeficiente(conferencia)
    conferir_equivalencia(conferencia)
    conferir_consistencia(conferencia)
    conferir_limites(conferencia)
    conferir_monotonia(conferencia)

    print(f"verificações: {conferencia.contagem}")
    if conferencia.falhas:
        print("FALHAS:")
        for linha in conferencia.falhas:
            print(linha)
        return 1
    print("precisão e consistência confirmadas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
