# -*- coding: utf-8 -*-
import math

class GeometriaCanal:
    """
    Motor matemático para cálculo das propriedades geométricas de 8 seções.
    A, P, B representam Área Molhada, Perímetro Molhado e Largura do Topo.
    Compatível com os solucionadores de Manning, Bazin, Chézy e Kazemipour.
    """

    EPS = 1e-9
    FORMAS_VALIDAS = {
        "Retangular", "Trapezoidal", "Triangular", "Circular",
        "Sarjeta", "Parabólica", "Ferradura", "Ovoide"
    }

    @classmethod
    def _epsilon_dimensional(cls, referencia):
        referencia = abs(float(referencia))
        if referencia <= 0: return cls.EPS
        return min(max(referencia * 1e-9, 1e-12), referencia * 0.5)

    @classmethod
    def _tirante_efetivo(cls, y, altura_maxima):
        """Evita divisões por zero ou indeterminações no topo de galerias fechadas."""
        if y >= altura_maxima:
            return altura_maxima - cls._epsilon_dimensional(altura_maxima)
        return y

    @classmethod
    def calcular(cls, forma, y, b, lamb, D=0.0):
        """
        b = Largura da base (m) para canais abertos.
        D = Diâmetro (m) para tubos fechados.
        lamb = Talude (m) para canais abertos. (Pode ser injetado dinamicamente via GUI para Trapezoidais)
        y = Tirante.
        """
        if forma not in cls.FORMAS_VALIDAS:
            raise ValueError(f"Geometria '{forma}' não identificada.")

        y = max(float(y), cls.EPS)
        b = float(b) if b is not None else 0.0
        D = float(D) if D is not None else 0.0
        lamb = float(lamb) if lamb is not None else 0.0

        # Define automaticamente qual variável usar baseada na geometria
        dim = D if forma in ["Circular", "Ovoide", "Ferradura"] and D > 0 else b

        if forma == "Retangular":
            A = dim * y
            P = dim + 2.0 * y
            B = dim
        elif forma == "Trapezoidal":
            A = (dim + lamb * y) * y
            P = dim + 2.0 * y * math.sqrt(1.0 + lamb**2)
            B = dim + 2.0 * lamb * y
        elif forma == "Triangular":
            A = lamb * (y**2)
            P = 2.0 * y * math.sqrt(1.0 + lamb**2)
            B = 2.0 * lamb * y
        elif forma == "Circular":
            y = cls._tirante_efetivo(y, dim)
            argumento = max(-1.0, min(1.0, 1.0 - (2.0 * y / dim)))
            theta = 2.0 * math.acos(argumento)
            A = (dim**2 / 8.0) * (theta - math.sin(theta))
            P = (dim / 2.0) * theta
            B = dim * math.sin(theta / 2.0)
        elif forma == "Sarjeta":
            A = 0.5 * lamb * (y**2)
            P = y + y * math.sqrt(1.0 + lamb**2)
            B = lamb * y
        elif forma == "Parabólica":
            B = dim * math.sqrt(y) 
            A = (2.0 / 3.0) * B * y
            x = 4.0 * y / B
            P = (B / 2.0) * (math.sqrt(1.0 + x**2) + (1.0 / x) * math.log(x + math.sqrt(1.0 + x**2)))
        elif forma == "Ferradura":
            y = cls._tirante_efetivo(y, dim)
            if y <= dim / 2.0:
                theta = 2.0 * math.acos(1.0 - (2.0 * y / dim))
                A = (dim**2 / 8.0) * (theta - math.sin(theta))
                P = (dim / 2.0) * theta
                B = dim * math.sin(theta / 2.0)
            else:
                A_metade = (math.pi * dim**2) / 8.0
                y_sup = y - (dim / 2.0)
                theta_sup = 2.0 * math.acos(1.0 - (2.0 * y_sup / dim))
                A_sup = (dim**2 / 8.0) * (theta_sup - math.sin(theta_sup))
                A = A_metade + A_sup
                P = (math.pi * dim / 2.0) + (dim / 2.0) * theta_sup
                B = dim * math.sin(theta_sup / 2.0)
        elif forma == "Ovoide":
            H = 1.5 * dim
            y = cls._tirante_efetivo(y, H)
            h_rel = y / H
            A_cheia = 1.1485 * (dim**2)
            P_cheio = 3.9269 * dim
            f_A = h_rel**1.6 
            f_P = h_rel**0.9 
            A = A_cheia * f_A
            P = P_cheio * f_P
            if h_rel < 0.33:
                B = 0.5 * dim * math.sin(math.pi * h_rel / 0.33)
            elif h_rel > 0.66:
                B = dim * math.sin(math.pi * (1 - h_rel) / 0.34)
            else:
                B = dim * 0.75 
            if B < cls.EPS: B = cls.EPS

        if A <= 0 or P <= 0 or B <= 0:
            raise ValueError("A geometria informada gera propriedades hidráulicas inválidas.")

        return A, P, B

    @classmethod
    def calcular_fator_forma_kazemipour(cls, forma, y, b, A, P, B, D=0.0):
        """
        Calcula o fator de forma (psi) para a equação de Kazemipour.
        Psi = 1 para seções retangulares e muito largas. 
        Para outras, correlaciona o perímetro real com o de uma seção retangular equivalente.
        """
        dim = D if forma in ["Circular", "Ferradura", "Ovoide"] and D > 0 else b
        
        if forma == "Retangular":
            return 1.0
        elif forma in ["Circular", "Ferradura", "Ovoide"]:
            # Relação típica para condutos fechados
            dim = dim if dim > 0 else 1.0
            y_rel = y / dim
            return 0.85 + 0.15 * math.sin(math.pi * y_rel)
        else:
            # Aproximação geral para canais abertos baseada em geometria equivalente
            P_retangular_equivalente = B + 2.0 * (A / B) if B > 0 else P
            psi = math.sqrt(P / P_retangular_equivalente) if P_retangular_equivalente > 0 else 1.0
            return max(0.5, min(psi, 1.5)) # Limites de segurança