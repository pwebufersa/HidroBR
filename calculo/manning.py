# -*- coding: utf-8 -*-
from calculo.geometria import GeometriaCanal
from calculo.numerico import (
    SECOES_FECHADAS,
    consolidar,
    descrever_talude,
    dimensao_principal,
    numero,
    positivo,
    resolver_raiz,
)


class SolucionadorManning:
    """Resolve a equação de Manning por álgebra direta ou bisseção."""

    @classmethod
    def resolver(cls, forma, calc_var, Q=None, y=None, b=None, n=None,
                 I=None, lamb=None, B_str=None, D=None):
        Q = positivo(Q, 1e-6)
        y = positivo(y, 1e-6)
        b = numero(b)
        D = numero(D)
        n = positivo(n, 0.015)
        I = positivo(I, 0.001)
        lamb = numero(lamb)
        B_real = positivo(B_str, None)

        fechada = forma in SECOES_FECHADAS
        dimensao = dimensao_principal(forma, b, D)

        def vazao(tirante, dim):
            A, P, _ = GeometriaCanal.calcular(forma, tirante, dim, lamb)
            Rh = A / P if P > 0 else 0.0
            return (1.0 / n) * A * (Rh ** (2.0 / 3.0)) * (I ** 0.5)

        if calc_var in ("Q", "v"):
            A, P, _ = GeometriaCanal.calcular(forma, y, dimensao, lamb)
            Rh = A / P if P > 0 else 0.0
            v = (1.0 / n) * (Rh ** (2.0 / 3.0)) * (I ** 0.5)
            Q = v * A

        elif calc_var == "I":
            A, P, _ = GeometriaCanal.calcular(forma, y, dimensao, lamb)
            Rh = A / P if P > 0 else 0.0
            if A > 0 and Rh > 0:
                I = ((Q * n) / (A * (Rh ** (2.0 / 3.0)))) ** 2
            else:
                I = 0.0

        elif calc_var == "coef":
            A, P, _ = GeometriaCanal.calcular(forma, y, dimensao, lamb)
            Rh = A / P if P > 0 else 0.0
            v = Q / A if A > 0 else 0.0
            n = (Rh ** (2.0 / 3.0)) * (I ** 0.5) / v if v > 0 else 0.015

        elif calc_var == "y":
            y = resolver_raiz(
            lambda tirante: vazao(tirante, dimensao) - Q,
            limite=dimensao if fechada else None)

        elif calc_var in ("b", "D"):
            dimensao = resolver_raiz(lambda dim: vazao(y, dim) - Q)
            if fechada:
                D = dimensao
            else:
                b = dimensao

        A, P, B_final, Rh, v, Fr, regime = consolidar(
            forma, y, dimensao, lamb, Q, B_real)

        return {
            "Q": Q, "y": y, "b": b, "D": D, "n": n, "coef": n, "I": I,
            "A": A, "P": P, "B": B_final, "B_topo": B_final, "Rh": Rh, "v": v,
            "Fr": Fr, "regime": regime, "lambda_theta": descrever_talude(forma, lamb),
        }
