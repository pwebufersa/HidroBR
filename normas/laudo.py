# -*- coding: utf-8 -*-
from normas.base import BaseDadosHidraulica

class LaudoTecnico:
    """
    Gera avaliações técnicas dinâmicas comparando os resultados calculados
    com a base de dados de normas e critérios do Azevedo Netto.

    As comparações de velocidade seguem do maior limite para o menor, de
    modo que o aviso torrencial seja alcançado antes do aviso de erosão.
    """

    # [SISTEMA DE CORES - SINALIZAÇÃO VISUAL UI]
    COR_VERDE = "#57cc99"    # Condição Segura/Ideal
    COR_LARANJA = "#e6af2e"  # Condição de Alerta/Atenção
    COR_VERMELHA = "#ff6b6b" # Condição Crítica/Perigo

    @classmethod
    def gerar_laudo(cls, resultados, forma):
        """
        Analisa os resultados hidráulicos e retorna (texto_laudo, cor_hexadecimal).
        """
        # ---------------------------------------------------------
        # [EXTRAÇÃO SEGURA DE VARIÁVEIS]
        # Utiliza .get() com valores padrão de segurança e conversão
        # para float para evitar quebra de sistema caso venha do motor Darcy/Bazin
        # ---------------------------------------------------------
        v = float(resultados.get("v", 0.0))
        Fr = float(resultados.get("Fr", 0.0))
        y = float(resultados.get("y", 0.0))
        b = float(resultados.get("b", 0.0) or 0.0)
        D = float(resultados.get("D", 0.0) or 0.0)

        # Extrai 'n' (Manning/Kazemipour). Se não houver, assume 0.015 genérico para análise
        n = float(resultados.get("n", 0.015))
        regime = resultados.get("regime", "Desconhecido")

        texto_base = f"ANÁLISE DE REGIME: O escoamento é {regime} (Fr = {Fr:.3f}). "
        alertas = []
        cor_final = cls.COR_VERDE

        # ---------------------------------------------------------
        # 1. INFERÊNCIA DO MATERIAL DO CANAL
        # ---------------------------------------------------------
        material_provavel = BaseDadosHidraulica.avaliar_rugosidade(n)
        texto_base += f"Considerando n={n:.3f}, o canal assemelha-se a '{material_provavel}'. "

        # ---------------------------------------------------------
        # 2. LAUDO PARA SEÇÕES FECHADAS (TUBULAÇÕES E TÚNEIS)
        # ---------------------------------------------------------
        if forma in ["Circular", "Ovoide", "Ferradura"]:
            # Em seções fechadas, D é o diâmetro nominal e define a altura total
            diametro = D if D > 0 else b
            altura_total = 1.5 * diametro if forma == "Ovoide" else diametro
            taxa_ocupacao = y / altura_total if altura_total > 0 else 0

            texto_base += f"Ocupação da seção: {taxa_ocupacao*100:.1f}%. "

            # Checagem de Autolimpeza e Velocidade (NBR 9649)
            if v < BaseDadosHidraulica.ABNT_SANEAMENTO["v_min_autolimpeza"]:
                alertas.append(f"Atenção: Velocidade muito baixa ({v:.2f} m/s). Risco de sedimentação e entupimento segundo a ABNT.")
                cor_final = cls.COR_LARANJA
            elif v > BaseDadosHidraulica.ABNT_SANEAMENTO["v_max"]:
                alertas.append(f"CRÍTICO: Velocidade excessiva ({v:.2f} m/s). Pode causar abrasão no tubo e danos à jusante.")
                cor_final = cls.COR_VERMELHA

            # Checagem de Pressurização e Risco Extremo
            if taxa_ocupacao > 0.85:
                alertas.append("PERIGO IMINENTE: O canal está quase cheio. Em eventos extremos de chuva, o sistema operará sob pressão, podendo romper poços de visita (PVs).")
                cor_final = cls.COR_VERMELHA
            elif taxa_ocupacao > 0.75:
                alertas.append("Aviso: Ocupação acima de 75%. O espaço para ventilação de gases (esgoto) está comprometido, violando a ABNT NBR 9649.")
                if cor_final == cls.COR_VERDE: cor_final = cls.COR_LARANJA
            else:
                alertas.append("Condição de ventilação adequada.")

        # ---------------------------------------------------------
        # 3. LAUDO PARA CANAIS ABERTOS (ESCOAMENTO LIVRE)
        # ---------------------------------------------------------
        else:
            # Velocidade em canais abertos e risco de vetores/erosão
            if v < 0.40:
                alertas.append("Velocidade muito baixa. Propício para depósito de detritos e proliferação de vetores.")
                cor_final = cls.COR_LARANJA
            elif v > 5.0:
                alertas.append(f"CRÍTICO: Velocidade torrencial ({v:.2f} m/s). Requer estruturas dissipadoras de energia urgentemente.")
                cor_final = cls.COR_VERMELHA
            elif v > 3.0:
                alertas.append(f"Aviso: Velocidade alta ({v:.2f} m/s). Caso seja um canal de terra sem revestimento (n > 0.020), ocorrerá erosão severa do fundo (Lim. Azevedo Netto). Exige revestimento em concreto.")
                cor_final = cls.COR_LARANJA

            # Estabilidade de regime e ressalto hidráulico indesejado
            if 0.95 <= Fr <= 1.05:
                alertas.append("ATENÇÃO: O canal opera em Regime Crítico. Qualquer pequena obstrução causará forte instabilidade e ondas superficiais intensas no nível da água.")
                if cor_final == cls.COR_VERDE: cor_final = cls.COR_LARANJA

        # ---------------------------------------------------------
        # 4. COMPILAÇÃO DO LAUDO FINAL E RETORNO PARA A GUI
        # ---------------------------------------------------------
        if not alertas:
            texto_final = texto_base + "Todas as variáveis hidráulicas estão dentro dos padrões operacionais de excelência e segurança."
        else:
            texto_final = texto_base + " | ".join(alertas)

        return texto_final, cor_final