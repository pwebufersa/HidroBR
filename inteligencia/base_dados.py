# -*- coding: utf-8 -*-
# =====================================================================
# HidrON - base_dados.py
# Referências do Manual de Hidráulica (Azevedo Netto) e ABNT[cite: 5]
# =====================================================================

class BaseDadosHidraulica:
    """
    Tabelas de referência técnica para embasar os laudos gerados pelo software[cite: 5].
    Atua como o "Cérebro de Normas" estáticas do sistema.
    """

    # [BIBLIOTECA DE LIMITES]
    # Velocidades máximas recomendadas para evitar erosão do fundo (m/s)[cite: 5]
    LIMITES_EROSAO = {
        "Areia fina ou Lodo": 0.60,
        "Terra comum": 0.90,
        "Argila dura": 1.20,
        "Cascalho fino": 1.50,
        "Alvenaria / Pedra": 2.50,
        "Concreto": 4.50
    }

    # [DIRETRIZES ABNT - ESGOTO E SANEAMENTO]
    # Baseado na ABNT NBR 9649[cite: 5]
    ABNT_SANEAMENTO = {
        "v_min_autolimpeza": 0.60,  # Velocidade mínima (m/s) para evitar deposição
        "v_max": 5.00,              # Velocidade máxima (m/s) admissível
        "y_D_max": 0.75             # Limite operacional da tubulação (75% cheia) garantindo ventilação
    }

    # [DIRETRIZES ABNT - MACRODRENAGEM PLUVIAL]
    # Baseado na ABNT NBR 10844 e Manuais de Drenagem[cite: 5]
    ABNT_DRENAGEM = {
        "v_min": 0.75,              # Evitar assoreamento e acúmulo de areia/detritos
        "v_max": 4.00,              # Limite de segurança contra abrasão excessiva
        "y_D_max": 0.85             # Tubo operando em até 85% para pluvial
    }

    @staticmethod
    def avaliar_rugosidade(n):
        """
        [MOTOR DE INFERÊNCIA DE MATERIAL]
        Identifica o provável material do canal com base no coeficiente 'n' de Manning[cite: 5].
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