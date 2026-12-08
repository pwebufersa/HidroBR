# -*- coding: utf-8 -*-
"""
Rotinas comuns aos quatro solucionadores hidráulicos.

A busca de raiz usa bisseção sobre a vazão, que cresce com o tirante e com a
dimensão da seção. O intervalo é ampliado até conter a solução, o que dispensa
chute inicial e derivada numérica. Toda a matemática é feita em float, mais
rápido que o Decimal de precisão alta usado nas versões anteriores.
"""

import math

from calculo.geometria import GeometriaCanal

SECOES_FECHADAS = ("Circular", "Ovoide", "Ferradura")
GRAVIDADE = 9.81


def numero(valor, padrao=0.0):
    """Converte para float, devolvendo o padrão quando o texto é inválido."""
    try:
        return float(valor)
    except (TypeError, ValueError):
        return padrao


def positivo(valor, padrao):
    """Converte para float e só aceita valores maiores que zero."""
    convertido = numero(valor, None)
    if convertido is None or convertido <= 0:
        return padrao
    return convertido


def dimensao_principal(forma, b, D):
    """Escolhe o diâmetro nas seções fechadas e a base nas seções abertas."""
    dimensao = D if forma in SECOES_FECHADAS and D > 0 else b
    return max(dimensao, 1e-6)


def resolver_raiz(funcao, minimo=1e-6, maximo=1.0, tolerancia=1e-10, max_iter=200,
                  limite=None):
    """Encontra a raiz de uma função crescente, ampliando o intervalo até o sinal trocar.

    Em seção fechada, o tirante não passa do diâmetro, e a vazão máxima ocorre antes
    do topo. Quando o limite é informado, o pico da vazão é localizado por busca
    ternária, a raiz é procurada no trecho crescente, e a ausência de raiz vira erro
    em vez de um valor sem sentido.
    """
    f_minimo = funcao(minimo)
    if f_minimo == 0:
        return minimo
    if f_minimo > 0:
        for _ in range(40):
            minimo *= 0.1
            f_minimo = funcao(minimo)
            if f_minimo <= 0:
                break
        else:
            return minimo

    if limite is not None:
        # A vazão cresce até um pico e decresce perto do topo. O pico é localizado
        # por busca ternária, e a raiz é procurada no trecho crescente, que é único.
        esquerda, direita = minimo, limite
        for _ in range(60):
            terco = (direita - esquerda) / 3.0
            primeiro, segundo = esquerda + terco, direita - terco
            if funcao(primeiro) < funcao(segundo):
                esquerda = primeiro
            else:
                direita = segundo
        pico = 0.5 * (esquerda + direita)
        if funcao(pico) < 0:
            raise ValueError(
                "A vazão pedida excede a capacidade da seção. "
                "Aumente o diâmetro ou reduza a vazão.")
        maximo = pico
    else:
        maximo = max(maximo, minimo * 10)
        for _ in range(80):
            if funcao(maximo) >= 0:
                break
            maximo *= 2
        else:
            raise ValueError(
                "Não existe solução para os dados informados. "
                "Revise a vazão, a declividade e o coeficiente.")

    for _ in range(max_iter):
        meio = 0.5 * (minimo + maximo)
        f_meio = funcao(meio)
        if abs(f_meio) < tolerancia or (maximo - minimo) <= tolerancia * max(1.0, meio):
            return meio
        if f_meio > 0:
            maximo = meio
        else:
            minimo = meio
    return 0.5 * (minimo + maximo)


def consolidar(forma, y, dimensao, lamb, Q, B_real=None):
    """Fecha o cálculo com área, perímetro, velocidade, Froude e regime."""
    A, P, B_topo = GeometriaCanal.calcular(forma, y, dimensao, lamb)
    B_final = B_real if B_real is not None and B_real > 0 else B_topo
    Rh = A / P if P > 0 else 0.0
    v = Q / A if A > 0 else 0.0
    y_h = A / B_final if B_final > 0 else 0.0
    Fr = v / math.sqrt(GRAVIDADE * y_h) if y_h > 0 else 0.0

    if Fr < 0.95:
        regime = "Subcrítico (Fluvial)"
    elif Fr > 1.05:
        regime = "Supercrítico (Torrencial)"
    else:
        regime = "Crítico (Instável)"

    return A, P, B_final, Rh, v, Fr, regime


def descrever_talude(forma, lamb):
    """Devolve o talude em razão e em graus, ou um traço quando não se aplica."""
    if forma in ("Trapezoidal", "Triangular", "Sarjeta") and lamb > 0:
        angulo = math.degrees(math.atan(1.0 / lamb))
        return f"{lamb:.2f} / {angulo:.1f}°"
    return "---"
