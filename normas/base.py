# -*- coding: utf-8 -*-
# =====================================================================
# HidroBR - normas/base.py
# Referências do Manual de Hidráulica (Azevedo Netto) e ABNT
# =====================================================================

class BaseDadosHidraulica:
    """
    Tabelas de referência técnica para embasar os laudos gerados pelo programa.
    """

    # [DIRETRIZES ABNT - ESGOTO E SANEAMENTO]
    # Baseado na ABNT NBR 9649
    ABNT_SANEAMENTO = {
        "v_min_autolimpeza": 0.60,  # Velocidade mínima (m/s) para evitar deposição
        "v_max": 5.00,              # Velocidade máxima (m/s) admissível
        "y_D_max": 0.75             # Limite operacional da tubulação (75% cheia) garantindo ventilação
    }

    @staticmethod
    def avaliar_rugosidade(n):
        """
        Identifica o provável material do canal com base no coeficiente 'n' de Manning.
        """
        # Garante que o valor recebido seja tratável numericamente
        n_val = float(n) if n else 0.015

        if n_val < 0.012:
            return "Plástico (PVC), Vidro ou Metal muito liso"
        elif 0.012 <= n_val <= 0.016:
            return "Concreto liso, Alvenaria rebocada ou Cimento"
        elif 0.016 < n_val <= 0.025:
            return "Terra reta e uniforme ou Concreto rugoso"
        elif 0.025 < n_val <= 0.035:
            return "Canal de terra com vegetação rasteira ou pedras"
        else:
            return "Canal natural irregular, com pedras grandes e mato denso"