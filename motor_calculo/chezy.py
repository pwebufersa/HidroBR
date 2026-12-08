# -*- coding: utf-8 -*-
import numpy as np
from decimal import Decimal, getcontext
from motor_calculo.geometrias import GeometriaCanal

# [ARQUITETURA DE ALTA PRECISÃO - FASE 1]
getcontext().prec = 50

class SolucionadorChezy:
    """
    Motor iterativo e algébrico para resolver a Equação de Chézy.
    Substitui o antigo módulo de Darcy-Weisbach para melhor aderência a condutos livres.
    """
    GRAVIDADE = Decimal('9.81')
    MAX_ITER = 50
    TOLERANCIA = Decimal('1e-8')

    @classmethod
    def resolver(cls, forma, calc_var, Q, y, b, coef_C, I, lamb, B_str="", D=0.0):
        # 1. TRATAMENTO DE ENTRADAS (Alta precisão)
        Q = Decimal(str(Q)) if Q and float(Q) > 0 else Decimal('1e-6')
        y = Decimal(str(y)) if y and float(y) > 0 else Decimal('1e-6')
        b = Decimal(str(b)) if b and float(b) > 0 else Decimal('0')
        D = Decimal(str(D)) if D and float(D) > 0 else Decimal('0')
        coef_C = Decimal(str(coef_C)) if coef_C and float(coef_C) > 0 else Decimal('50.0') # Chute inicial típico
        I = Decimal(str(I)) if I and float(I) > 0 else Decimal('0.001')
        lamb = Decimal(str(lamb)) if lamb else Decimal('0.0')

        # Define qual é a dimensão principal com base na forma
        is_circular = forma in ["Circular", "Ovoide", "Ferradura"]
        dim_base = D if is_circular else b
        dim_base = max(dim_base, Decimal('1e-6'))

        # Tratamento da cota B (Base Superior/Largura do Topo)
        try:
            B_real = float(B_str) if B_str and str(B_str) != "." else None
        except ValueError:
            B_real = None

        # 2. MOTOR ALGÉBRICO / NUMÉRICO
        if calc_var in ["Q", "v"]:
            A_f, P_f, _ = GeometriaCanal.calcular(forma, float(y), float(dim_base), float(lamb))
            A, P = Decimal(str(A_f)), Decimal(str(P_f))
            Rh = A / P if P > 0 else Decimal('0')
            velocidade = coef_C * (Rh * I).sqrt()
            Q = velocidade * A

        elif calc_var == "I":
            A_f, P_f, _ = GeometriaCanal.calcular(forma, float(y), float(dim_base), float(lamb))
            A, P = Decimal(str(A_f)), Decimal(str(P_f))
            Rh = A / P if P > 0 else Decimal('0')
            velocidade = Q / A if A > 0 else Decimal('0')
            I = (velocidade / (coef_C * Rh.sqrt()))**2 if coef_C > 0 and Rh > 0 else Decimal('0')

        elif calc_var == "coef":
            # Resolvendo algébricamente o coeficiente C de Chézy
            A_f, P_f, _ = GeometriaCanal.calcular(forma, float(y), float(dim_base), float(lamb))
            A, P = Decimal(str(A_f)), Decimal(str(P_f))
            Rh = A / P if P > 0 else Decimal('0')
            velocidade = Q / A if A > 0 else Decimal('0')
            coef_C = velocidade / (Rh * I).sqrt() if Rh > 0 and I > 0 else Decimal('50.0')

        elif calc_var == "y":
            y_atual = Decimal('1.0')
            for _ in range(cls.MAX_ITER):
                A_f, P_f, _ = GeometriaCanal.calcular(forma, float(y_atual), float(dim_base), float(lamb))
                A, P = Decimal(str(A_f)), Decimal(str(P_f))
                if P == 0 or A == 0:
                    y_atual += Decimal('0.1')
                    continue
                
                Rh = A / P
                funcao_obj = (A * coef_C * (Rh * I).sqrt()) - Q
                
                if abs(funcao_obj) < cls.TOLERANCIA: break
                
                dy = Decimal('1e-5')
                A_dy, P_dy, _ = GeometriaCanal.calcular(forma, float(y_atual + dy), float(dim_base), float(lamb))
                A_dy, P_dy = Decimal(str(A_dy)), Decimal(str(P_dy))
                Rh_dy = A_dy / P_dy
                funcao_obj_dy = (A_dy * coef_C * (Rh_dy * I).sqrt()) - Q
                
                derivada = (funcao_obj_dy - funcao_obj) / dy
                if derivada == 0: break
                y_atual = max(y_atual - (funcao_obj / derivada), Decimal('0.0001'))
            y = y_atual

        elif calc_var in ["b", "D"]:
            dim_atual = Decimal('1.0')
            for _ in range(cls.MAX_ITER):
                A_f, P_f, _ = GeometriaCanal.calcular(forma, float(y), float(dim_atual), float(lamb))
                A, P = Decimal(str(A_f)), Decimal(str(P_f))
                if P == 0 or A == 0:
                    dim_atual += Decimal('0.1')
                    continue
                    
                Rh = A / P
                funcao_obj = (A * coef_C * (Rh * I).sqrt()) - Q
                
                if abs(funcao_obj) < cls.TOLERANCIA: break
                
                ddim = Decimal('1e-5')
                A_ddim, P_ddim, _ = GeometriaCanal.calcular(forma, float(y), float(dim_atual + ddim), float(lamb))
                A_ddim, P_ddim = Decimal(str(A_ddim)), Decimal(str(P_ddim))
                Rh_ddim = A_ddim / P_ddim
                funcao_obj_ddim = (A_ddim * coef_C * (Rh_ddim * I).sqrt()) - Q
                
                derivada = (funcao_obj_ddim - funcao_obj) / ddim
                if derivada == 0: break
                dim_atual = max(dim_atual - (funcao_obj / derivada), Decimal('0.0001'))
            
            # Repassa o valor calculado para a variável correta
            if is_circular:
                D = dim_atual
            else:
                b = dim_atual
            dim_base = dim_atual
        
        # 3. CONSOLIDAÇÃO DOS PARÂMETROS
        A_f, P_f, B_topo_f = GeometriaCanal.calcular(forma, float(y), float(dim_base), float(lamb))
        
        # Consolida a largura do topo final
        B_final = B_real if B_real is not None else B_topo_f

        Rh_f = A_f / P_f if P_f > 0 else 0
        velocidade_f = float(Q) / A_f if A_f > 0 else 0
        y_h = A_f / B_final if B_final > 0 else 0
        Fr = velocidade_f / np.sqrt(float(cls.GRAVIDADE) * y_h) if y_h > 0 else 0

        if Fr < 0.95: regime = "Subcrítico (Fluvial)"
        elif Fr > 1.05: regime = "Supercrítico (Torrencial)"
        else: regime = "Crítico (Instável)"

        if forma in ["Trapezoidal", "Triangular", "Sarjeta"] and float(lamb) > 0:
            lamb_str = f"{float(lamb):.2f} / {np.degrees(np.arctan(1.0 / float(lamb))):.1f}°"
        else:
            lamb_str = "---"

        return {
            "Q": float(Q), "y": float(y), "b": float(b), "D": float(D), "C_chezy": float(coef_C), "I": float(I), 
            "A": A_f, "P": P_f, "B_topo": B_final, "Rh": Rh_f, "v": velocidade_f, 
            "Fr": Fr, "regime": regime, "lambda_theta": lamb_str
        }