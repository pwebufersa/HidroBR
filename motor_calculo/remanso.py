# -*- coding: utf-8 -*-
import numpy as np
from motor_calculo.geometrias import GeometriaCanal

class SolucionadorRemanso:
    """
    Motor matemático avançado para cálculo do Escoamento Gradualmente Variado (EGV).
    Arquitetura baseada no Método do Passo Padrão com convergência iterativa.
    """
    GRAVIDADE = 9.81
    TOLERANCIA = 1e-6
    MAX_ITERACOES = 100

    @classmethod
    def calcular_energia_especifica(cls, y, Q, A):
        """Calcula a energia específica pura da seção transversal."""
        if A <= 0: return float('inf')
        v = Q / A
        return y + (v**2) / (2.0 * cls.GRAVIDADE)

    @classmethod
    def calcular_perda_carga_atrito(cls, n, Q, A1, Rh1, A2, Rh2):
        """Calcula a declividade média da linha de energia (Sf) entre duas seções adjacentes."""
        if A1 <= 0 or Rh1 <= 0 or A2 <= 0 or Rh2 <= 0:
            return float('inf')

        # Inversão matricial da equação de Manning para isolar Sf
        sf1 = (n * Q / (A1 * (Rh1**(2.0/3.0))))**2
        sf2 = (n * Q / (A2 * (Rh2**(2.0/3.0))))**2

        return (sf1 + sf2) / 2.0

    @classmethod
    def tracar_perfil_remanso(cls, forma, b, lamb, n, I, Q, y_inicial, L_total, num_passos=100, sentido_montante=True, D=0.0):
        """
        Gera as matrizes espaciais (x, y, z, H) traçando o perfil longitudinal da lâmina d'água.
        """
        dx = float(L_total) / num_passos
        if sentido_montante:
            dx = -dx # Modelagem a partir de uma condição de jusante (ex: barragem) para montante

        # Pré-alocação vetorial para máxima velocidade de processamento
        perfil_x = np.zeros(num_passos + 1)
        perfil_y = np.zeros(num_passos + 1)
        perfil_z = np.zeros(num_passos + 1)
        perfil_E = np.zeros(num_passos + 1)

        # Estabelecimento das Condições de Contorno Iniciais
        perfil_x[0] = 0.0 if not sentido_montante else L_total
        perfil_y[0] = y_inicial
        perfil_z[0] = I * perfil_x[0]

        # Atualizado para receber e despachar D
        A1, P1, _ = GeometriaCanal.calcular(forma, y_inicial, b, lamb, D)
        Rh1 = A1 / P1 if P1 > 0 else 0

        E1 = cls.calcular_energia_especifica(y_inicial, Q, A1)
        H1 = perfil_z[0] + E1
        perfil_E[0] = H1

        # Iteração Espacial (Marching Method)
        for i in range(1, num_passos + 1):
            x2 = perfil_x[i-1] + dx
            z2 = I * x2
            y2_estimado = perfil_y[i-1] # Seed inicial baseado no passo anterior

            # Motor Iterativo de Convergência (Equilíbrio de Energia)
            for iteracao in range(cls.MAX_ITERACOES):
                A2, P2, _ = GeometriaCanal.calcular(forma, y2_estimado, b, lamb, D)
                Rh2 = A2 / P2 if P2 > 0 else 1e-6

                E2 = cls.calcular_energia_especifica(y2_estimado, Q, A2)
                H2 = z2 + E2

                sf_media = cls.calcular_perda_carga_atrito(n, Q, A1, Rh1, A2, Rh2)
                hf = sf_media * abs(dx)

                # Balanço Energético Absoluto
                if sentido_montante:
                    erro = H2 - (H1 + hf)
                else:
                    erro = (H2 + hf) - H1

                if abs(erro) < cls.TOLERANCIA:
                    break

                # Derivada Numérica Local para correção do chute
                dy = 0.001
                A2_dy, P2_dy, _ = GeometriaCanal.calcular(forma, y2_estimado + dy, b, lamb, D)
                Rh2_dy = A2_dy / P2_dy
                E2_dy = cls.calcular_energia_especifica(y2_estimado + dy, Q, A2_dy)
                H2_dy = z2 + E2_dy
                sf_media_dy = cls.calcular_perda_carga_atrito(n, Q, A1, Rh1, A2_dy, Rh2_dy)
                hf_dy = sf_media_dy * abs(dx)

                if sentido_montante:
                    erro_dy = H2_dy - (H1 + hf_dy)
                else:
                    erro_dy = (H2_dy + hf_dy) - H1

                derivada = (erro_dy - erro) / dy
                if abs(derivada) < 1e-12: break

                y2_estimado -= erro / derivada
                if y2_estimado <= 0: y2_estimado = 1e-6 # Prevenção de singularidade

            # Consolidação das Matrizes
            perfil_x[i] = x2
            perfil_y[i] = y2_estimado
            perfil_z[i] = z2
            perfil_E[i] = H2

            # Preparação para o próximo passo espacial
            A1, Rh1, H1 = A2, Rh2, H2

        return {
            "distancia": perfil_x,
            "tirante": perfil_y,
            "cota_fundo": perfil_z,
            "energia_total": perfil_E
        }