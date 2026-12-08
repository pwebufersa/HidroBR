# -*- coding: utf-8 -*-
import math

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


class SolucionadorBazin:
    """Resolve a fórmula de Bazin por álgebra direta ou bisseção."""

    @classmethod
    def resolver(cls, forma, calc_var, Q=None, y=None, b=None, B=None, gamma=None,
                 I=None, lamb=None, D=None, **kwargs):
        Q = positivo(Q, 1e-6)
        y = positivo(y, 1e-6)
        b = numero(b)
        D = numero(D)
        gamma = positivo(gamma, 0.16)
        I = positivo(I, 0.001)
        lamb = numero(lamb)
        B_real = positivo(B, None)

        fechada = forma in SECOES_FECHADAS
        dimensao = dimensao_principal(forma, b, D)

        def vazao(tirante, dim):
            A, P, _ = GeometriaCanal.calcular(forma, tirante, dim, lamb)
            Rh = A / P if P > 0 else 0.0
            if Rh <= 0:
                return 0.0
            C = 87.0 / (1.0 + gamma / math.sqrt(Rh))
            return A * C * math.sqrt(Rh * I)

        if calc_var in ("Q", "v"):
            A, P, _ = GeometriaCanal.calcular(forma, y, dimensao, lamb)
            Rh = A / P if P > 0 else 0.0
            C = 87.0 / (1.0 + gamma / math.sqrt(Rh)) if Rh > 0 else 0.0
            Q = A * C * math.sqrt(Rh * I)

        elif calc_var == "I":
            A, P, _ = GeometriaCanal.calcular(forma, y, dimensao, lamb)
            Rh = A / P if P > 0 else 0.0
            C = 87.0 / (1.0 + gamma / math.sqrt(Rh)) if Rh > 0 else 0.0
            if A > 0 and C > 0 and Rh > 0:
                I = (Q / (A * C * math.sqrt(Rh))) ** 2
            else:
                I = 0.0

        elif calc_var == "coef":
            A, P, _ = GeometriaCanal.calcular(forma, y, dimensao, lamb)
            Rh = A / P if P > 0 else 0.0
            v = Q / A if A > 0 else 0.0
            if v > 0 and Rh > 0 and I > 0:
                C = v / math.sqrt(Rh * I)
                gamma = math.sqrt(Rh) * (87.0 / C - 1.0) if C > 0 else 0.16
            else:
                gamma = 0.16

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
            "Q": Q, "y": y, "b": b, "D": D, "B": B_final, "B_topo": B_final,
            "coef": gamma, "gamma_bazin": gamma, "I": I,
            "A": A, "P": P, "Rh": Rh, "v": v,
            "Fr": Fr, "regime": regime, "lambda_theta": descrever_talude(forma, lamb),
        }
