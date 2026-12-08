# -*- coding: utf-8 -*-
import numpy as np
import sympy as sp
from decimal import Decimal, getcontext
from motor_calculo.geometrias import GeometriaCanal

# [ARQUITETURA DE ALTA PRECISÃO - FASE 1]
# Configuração da precisão absoluta do Python para evitar erros de ponto flutuante
getcontext().prec = 50

class SolucionadorBazin:
    GRAVIDADE = Decimal('9.81')  # m/s² em alta precisão
    MAX_ITER = 50  # Newton-Raphson converge rápido
    TOLERANCIA = Decimal('1e-8') # Precisão aumentada

    @classmethod
    def resolver(cls, forma, calc_var, Q, y, b, B, gamma, I, lamb, D=None, **kwargs):
        # ---------------------------------------------------------
        # 1. TRATAMENTO DE ENTRADAS (Convertendo para Decimal puro)
        # ---------------------------------------------------------
        Q_val = Decimal(str(Q)) if Q is not None and float(Q) > 0 else Decimal('1e-6')
        y_val = Decimal(str(y)) if y is not None and float(y) > 0 else Decimal('1e-6')
        b_val = Decimal(str(b)) if b is not None and float(b) > 0 else Decimal('1e-6')
        
        # O novo D suporta a injeção direta. Caso falhe ou a interface omita, herda de b_val por segurança
        D_val = Decimal(str(D)) if D is not None and float(D) > 0 else b_val
        
        gamma_val = Decimal(str(gamma)) if gamma is not None and float(gamma) > 0 else Decimal('0.16')
        I_val = Decimal(str(I)) if I is not None and float(I) > 0 else Decimal('1e-6')
        lamb_val = Decimal(str(lamb)) if lamb is not None else Decimal('0.0')

        # Define qual é a dimensão principal com base na forma
        is_circular = forma in ["Circular", "Ovoide", "Ferradura"]
        dim_base = D_val if is_circular else b_val
        dim_base = max(dim_base, Decimal('1e-6'))

        # Tratamento da cota B (Base Maior) que agora entra como parâmetro direto
        try:
            B_real = float(B) if B is not None else None
        except (ValueError, TypeError):
            B_real = None

        # ---------------------------------------------------------
        # 2. MOTOR DE RESOLUÇÃO (Identifica o ALVO)
        # ---------------------------------------------------------
        if calc_var in ["Q", "v"]:
            # Cálculo Direto Escalar (Alta Precisão)
            A_float, P_float, _ = GeometriaCanal.calcular(forma, float(y_val), float(dim_base), float(lamb_val))
            A, P = Decimal(str(A_float)), Decimal(str(P_float))
            Rh = A / P if P > 0 else Decimal('0')
            C = Decimal('87.0') / (Decimal('1.0') + (gamma_val / Rh.sqrt()))
            velocidade = C * (Rh * I_val).sqrt()
            Q_val = velocidade * A

        elif calc_var == "I":
            # Isolamento Algébrico da Declividade
            A_float, P_float, _ = GeometriaCanal.calcular(forma, float(y_val), float(dim_base), float(lamb_val))
            A, P = Decimal(str(A_float)), Decimal(str(P_float))
            Rh = A / P if P > 0 else Decimal('0')
            C = Decimal('87.0') / (Decimal('1.0') + (gamma_val / Rh.sqrt()))
            if A > 0 and C > 0 and Rh > 0:
                I_val = (Q_val / (A * C * Rh.sqrt()))**2
            else:
                I_val = Decimal('0')

        elif calc_var == "coef":
            # Isola o Coeficiente Gamma de Bazin
            A_float, P_float, _ = GeometriaCanal.calcular(forma, float(y_val), float(dim_base), float(lamb_val))
            A, P = Decimal(str(A_float)), Decimal(str(P_float))
            Rh = A / P if P > 0 else Decimal('0')
            velocidade = Q_val / A if A > 0 else Decimal('0')
            
            if velocidade > 0 and Rh > 0 and I_val > 0:
                C = velocidade / (Rh * I_val).sqrt()
                if C > 0:
                    gamma_val = Rh.sqrt() * ((Decimal('87.0') / C) - Decimal('1.0'))
                else:
                    gamma_val = Decimal('0.16')
            else:
                gamma_val = Decimal('0.16')

        elif calc_var == "y":
            # [O ARQUITETO - SYMPY + NEWTON-RAPHSON VETORIZÁVEL]
            y_atual = Decimal('1.0') # Chute inicial (Semente)
            
            for iteracao in range(cls.MAX_ITER):
                A_f, P_f, _ = GeometriaCanal.calcular(forma, float(y_atual), float(dim_base), float(lamb_val))
                A, P = Decimal(str(A_f)), Decimal(str(P_f))
                
                if P == 0 or A == 0:
                    y_atual += Decimal('0.1')
                    continue
                    
                Rh = A / P
                C = Decimal('87.0') / (Decimal('1.0') + (gamma_val / Rh.sqrt()))
                funcao_objetivo = (A * C * (Rh * I_val).sqrt()) - Q_val
                
                if abs(funcao_objetivo) < cls.TOLERANCIA:
                    break
                
                # Derivada Numérica Diferencial
                dy = Decimal('1e-5')
                A_dy, P_dy, _ = GeometriaCanal.calcular(forma, float(y_atual + dy), float(dim_base), float(lamb_val))
                A_dy, P_dy = Decimal(str(A_dy)), Decimal(str(P_dy))
                Rh_dy = A_dy / P_dy if P_dy > 0 else Decimal('0')
                C_dy = Decimal('87.0') / (Decimal('1.0') + (gamma_val / Rh_dy.sqrt()))
                funcao_objetivo_dy = (A_dy * C_dy * (Rh_dy * I_val).sqrt()) - Q_val
                
                derivada = (funcao_objetivo_dy - funcao_objetivo) / dy
                
                if derivada == 0: break # Evita divisão por zero
                
                y_proximo = y_atual - (funcao_objetivo / derivada)
                y_atual = max(y_proximo, Decimal('0.0001')) # Trava de segurança
                
            y_val = y_atual

        elif calc_var in ["b", "D"]:
            # Lógica iterativa para encontrar a Base (b) OU o Diâmetro (D)
            dim_atual = Decimal('1.0')
            
            for iteracao in range(cls.MAX_ITER):
                A_f, P_f, _ = GeometriaCanal.calcular(forma, float(y_val), float(dim_atual), float(lamb_val))
                A, P = Decimal(str(A_f)), Decimal(str(P_f))
                
                if P == 0 or A == 0:
                    dim_atual += Decimal('0.1')
                    continue
                    
                Rh = A / P
                C = Decimal('87.0') / (Decimal('1.0') + (gamma_val / Rh.sqrt()))
                funcao_objetivo = (A * C * (Rh * I_val).sqrt()) - Q_val
                
                if abs(funcao_objetivo) < cls.TOLERANCIA:
                    break
                
                ddim = Decimal('1e-5')
                A_ddim, P_ddim, _ = GeometriaCanal.calcular(forma, float(y_val), float(dim_atual + ddim), float(lamb_val))
                A_ddim, P_ddim = Decimal(str(A_ddim)), Decimal(str(P_ddim))
                Rh_ddim = A_ddim / P_ddim if P_ddim > 0 else Decimal('0')
                C_ddim = Decimal('87.0') / (Decimal('1.0') + (gamma_val / Rh_ddim.sqrt()))
                
                funcao_objetivo_ddim = (A_ddim * C_ddim * (Rh_ddim * I_val).sqrt()) - Q_val
                
                derivada = (funcao_objetivo_ddim - funcao_objetivo) / ddim
                if derivada == 0: break
                
                dim_proximo = dim_atual - (funcao_objetivo / derivada)
                dim_atual = max(dim_proximo, Decimal('0.0001'))
            
            # Repassa o valor calculado para a variável correta
            if is_circular:
                D_val = dim_atual
            else:
                b_val = dim_atual
            dim_base = dim_atual

        # Se calc_var == "B", não fazemos Newton-Raphson; a largura B é puramente geométrica e calculada abaixo.

        # ---------------------------------------------------------
        # 3. VERIFICAÇÃO DE REGIME E RETORNO SEGURO
        # ---------------------------------------------------------
        A_f, P_f, B_topo_f = GeometriaCanal.calcular(forma, float(y_val), float(dim_base), float(lamb_val))
        
        # Consolida a largura do topo final (se o alvo for B, ignora B_real e usa o puramente calculado)
        B_final = B_topo_f if calc_var == "B" else (B_real if B_real is not None else B_topo_f)
        
        Rh_f = A_f / P_f if P_f > 0 else 0
        velocidade_f = float(Q_val) / A_f if A_f > 0 else 0
        y_h = A_f / B_final if B_final > 0 else 0
        Fr = velocidade_f / np.sqrt(float(cls.GRAVIDADE) * y_h) if y_h > 0 else 0

        if Fr < 0.95: regime = "Subcrítico (Fluvial)"
        elif Fr > 1.05: regime = "Supercrítico (Torrencial)"
        else: regime = "Crítico (Instável)"

        if forma in ["Trapezoidal", "Triangular", "Sarjeta"] and float(lamb_val) > 0:
            ang = np.degrees(np.arctan(1.0 / float(lamb_val)))
            lamb_str = f"{float(lamb_val):.2f} / {ang:.1f}°"
        else:
            lamb_str = "---"

        # Retorna dicionário reforçado com chaves explícitas exigidas pela injeção visual da Interface
        return {
            "Q": float(Q_val), "y": float(y_val), "b": float(b_val), "D": float(D_val), "B": float(B_final),
            "gamma_bazin": float(gamma_val), "I": float(I_val), 
            "A": A_f, "P": P_f, "B_topo": B_final, "Rh": Rh_f, "v": velocidade_f, 
            "Fr": Fr, "regime": regime, "lambda_theta": lamb_str
        }