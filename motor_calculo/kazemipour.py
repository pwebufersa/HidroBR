# -*- coding: utf-8 -*-
import numpy as np
import sympy as sp
from decimal import Decimal, getcontext
from motor_calculo.geometrias import GeometriaCanal

# [ARQUITETURA DE ALTA PRECISÃO - FASE 1]
# Precisão matemática absoluta para evitar erros de ponto flutuante
getcontext().prec = 50

class SolucionadorKazemipour:
    GRAVIDADE = Decimal('9.81')  # m/s²
    MAX_ITER = 50 # Iteração reduzida graças à alta convergência do Newton-Raphson
    TOLERANCIA = Decimal('1e-8')

    @classmethod
    def resolver(cls, forma, calc_var, Q, y, b, n, I, lamb, B_str="", D=0.0):
        # ---------------------------------------------------------
        # 1. TRATAMENTO DE ENTRADAS (Convertendo para Decimal)
        # ---------------------------------------------------------
        Q = Decimal(str(Q)) if Q and float(Q) > 0 else Decimal('1e-6')
        y = Decimal(str(y)) if y and float(y) > 0 else Decimal('1e-6')
        b = Decimal(str(b)) if b and float(b) > 0 else Decimal('0')
        D = Decimal(str(D)) if D and float(D) > 0 else Decimal('0')
        n = Decimal(str(n)) if n and float(n) > 0 else Decimal('0.015')
        I = Decimal(str(I)) if I and float(I) > 0 else Decimal('0.001')
        lamb = Decimal(str(lamb)) if lamb else Decimal('0.0')

        # Define qual é a dimensão principal com base na forma
        is_circular = forma in ["Circular", "Ovoide", "Ferradura"]
        dim_base = D if is_circular else b
        dim_base = max(dim_base, Decimal('1e-6'))

        # Tratamento da cota B (Base Superior/Largura do Topo) para alinhamento de interface
        try:
            B_real = float(B_str) if B_str and str(B_str) != "." else None
        except ValueError:
            B_real = None

        if calc_var in ["Q", "v"]:
            A_f, P_f, B_f = GeometriaCanal.calcular(forma, float(y), float(dim_base), float(lamb))
            psi_f = GeometriaCanal.calcular_fator_forma_kazemipour(forma, float(y), float(dim_base), A_f, P_f, B_f)
            A, P, psi = Decimal(str(A_f)), Decimal(str(P_f)), Decimal(str(psi_f))
            
            Rh_eq = (A / P) / psi if P > 0 and psi > 0 else Decimal('0')
            velocidade = (Decimal('1.0') / n) * (Rh_eq**(Decimal('2')/Decimal('3'))) * I.sqrt()
            Q = velocidade * A

        elif calc_var == "I":
            A_f, P_f, B_f = GeometriaCanal.calcular(forma, float(y), float(dim_base), float(lamb))
            psi_f = GeometriaCanal.calcular_fator_forma_kazemipour(forma, float(y), float(dim_base), A_f, P_f, B_f)
            A, P, psi = Decimal(str(A_f)), Decimal(str(P_f)), Decimal(str(psi_f))
            
            Rh_eq = (A / P) / psi if P > 0 and psi > 0 else Decimal('0')
            I = ((Q * n) / (A * (Rh_eq**(Decimal('2')/Decimal('3')))))**2

        elif calc_var == "coef":
            A_f, P_f, B_f = GeometriaCanal.calcular(forma, float(y), float(dim_base), float(lamb))
            psi_f = GeometriaCanal.calcular_fator_forma_kazemipour(forma, float(y), float(dim_base), A_f, P_f, B_f)
            A, P, psi = Decimal(str(A_f)), Decimal(str(P_f)), Decimal(str(psi_f))
            
            Rh_eq = (A / P) / psi if P > 0 and psi > 0 else Decimal('0')
            velocidade = Q / A if A > 0 else Decimal('0')
            n = (Decimal('1.0') / velocidade) * (Rh_eq**(Decimal('2')/Decimal('3'))) * I.sqrt()

        elif calc_var == "y":
            # [MOTOR NUMÉRICO - NEWTON-RAPHSON]
            y_atual = Decimal('1.0')
            for _ in range(cls.MAX_ITER):
                A_f, P_f, B_f = GeometriaCanal.calcular(forma, float(y_atual), float(dim_base), float(lamb))
                psi_f = GeometriaCanal.calcular_fator_forma_kazemipour(forma, float(y_atual), float(dim_base), A_f, P_f, B_f)
                A, P, psi = Decimal(str(A_f)), Decimal(str(P_f)), Decimal(str(psi_f))
                
                if P == 0 or A == 0 or psi == 0:
                    y_atual += Decimal('0.1')
                    continue
                    
                Rh_eq = (A / P) / psi
                funcao_obj = ((Decimal('1.0') / n) * A * (Rh_eq**(Decimal('2')/Decimal('3'))) * I.sqrt()) - Q
                
                if abs(funcao_obj) < cls.TOLERANCIA: break
                
                # Derivada Numérica (AutoDiff adaptado)
                dy = Decimal('1e-5')
                A_dy, P_dy, B_dy = GeometriaCanal.calcular(forma, float(y_atual + dy), float(dim_base), float(lamb))
                psi_dy = GeometriaCanal.calcular_fator_forma_kazemipour(forma, float(y_atual + dy), float(dim_base), A_dy, P_dy, B_dy)
                A_dy, P_dy, psi_dy = Decimal(str(A_dy)), Decimal(str(P_dy)), Decimal(str(psi_dy))
                
                Rh_eq_dy = (A_dy / P_dy) / psi_dy if P_dy > 0 and psi_dy > 0 else Decimal('0')
                funcao_obj_dy = ((Decimal('1.0') / n) * A_dy * (Rh_eq_dy**(Decimal('2')/Decimal('3'))) * I.sqrt()) - Q
                
                derivada = (funcao_obj_dy - funcao_obj) / dy
                if derivada == 0: break
                
                y_atual = max(y_atual - (funcao_obj / derivada), Decimal('0.0001'))
            y = y_atual

        elif calc_var in ["b", "D"]:
            dim_atual = Decimal('1.0')
            for _ in range(cls.MAX_ITER):
                A_f, P_f, B_f = GeometriaCanal.calcular(forma, float(y), float(dim_atual), float(lamb))
                psi_f = GeometriaCanal.calcular_fator_forma_kazemipour(forma, float(y), float(dim_atual), A_f, P_f, B_f)
                A, P, psi = Decimal(str(A_f)), Decimal(str(P_f)), Decimal(str(psi_f))
                
                if P == 0 or A == 0 or psi == 0:
                    dim_atual += Decimal('0.1')
                    continue
                    
                Rh_eq = (A / P) / psi
                funcao_obj = ((Decimal('1.0') / n) * A * (Rh_eq**(Decimal('2')/Decimal('3'))) * I.sqrt()) - Q
                
                if abs(funcao_obj) < cls.TOLERANCIA: break
                
                ddim = Decimal('1e-5')
                A_ddim, P_ddim, B_ddim = GeometriaCanal.calcular(forma, float(y), float(dim_atual + ddim), float(lamb))
                psi_ddim = GeometriaCanal.calcular_fator_forma_kazemipour(forma, float(y), float(dim_atual + ddim), A_ddim, P_ddim, B_ddim)
                A_ddim, P_ddim, psi_ddim = Decimal(str(A_ddim)), Decimal(str(P_ddim)), Decimal(str(psi_ddim))
                
                Rh_eq_ddim = (A_ddim / P_ddim) / psi_ddim if P_ddim > 0 and psi_ddim > 0 else Decimal('0')
                funcao_obj_ddim = ((Decimal('1.0') / n) * A_ddim * (Rh_eq_ddim**(Decimal('2')/Decimal('3'))) * I.sqrt()) - Q
                
                derivada = (funcao_obj_ddim - funcao_obj) / ddim
                if derivada == 0: break
                
                dim_atual = max(dim_atual - (funcao_obj / derivada), Decimal('0.0001'))
            
            # Repassa o valor calculado para a variável correspondente
            if is_circular:
                D = dim_atual
            else:
                b = dim_atual
            dim_base = dim_atual

        # ---------------------------------------------------------
        # 3. CONSOLIDAÇÃO DOS PARÂMETROS FINAIS (Interface Intacta)
        # ---------------------------------------------------------
        A_f, P_f, B_topo_f = GeometriaCanal.calcular(forma, float(y), float(dim_base), float(lamb))
        
        # Consolidação segura da interface
        B_final = B_real if B_real is not None else B_topo_f
        
        psi_f = GeometriaCanal.calcular_fator_forma_kazemipour(forma, float(y), float(dim_base), A_f, P_f, B_topo_f)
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
            "Q": float(Q), "y": float(y), "b": float(b), "D": float(D), "n": float(n), "I": float(I), "A": A_f, "P": P_f, "B_topo": B_final,
            "Rh": Rh_f, "Psi": psi_f, "v": velocidade_f, "Fr": Fr, "regime": regime, "lambda_theta": lamb_str
        }