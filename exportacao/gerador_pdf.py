# -*- coding: utf-8 -*-
from fpdf import FPDF
import datetime
import os

class PDFPersonalizado(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 16)
        self.set_text_color(28, 117, 188)
        self.cell(0, 8, 'HidrON - Sistema Especialista em Condutos Livres', 0, 1, 'C')
        self.set_font('Arial', 'I', 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 5, 'Relatório de Dimensionamento e Verificação Hidráulica', 0, 1, 'C')
        self.line(10, 25, 200, 25)
        self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(128, 128, 128)
        data_geracao = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        self.cell(0, 10, f'Página {self.page_no()} | Gerado em: {data_geracao}', 0, 0, 'C')

class GeradorRelatorio:
    
    @staticmethod
    def _sanitizar_texto(texto):
        """
        Garante um texto estritamente técnico e compatível com a codificação do PDF.
        Filtra emojis e mapeia marcadores de tópicos para caracteres visualmente 
        idênticos suportados pelo FPDF, mantendo os recuos e a hierarquia originais.
        """
        if not texto: return ""
        
        # Conversão de eventuais ícones do sistema para termos técnicos e rigorosos
        texto = texto.replace("⚠️", "ATENÇÃO: ")
        texto = texto.replace("🚨", "ALARME: ")
        texto = texto.replace("✅", "VERIFICADO: ")
        texto = texto.replace("🌊", "OBSERVAÇÃO: ")
        texto = texto.replace("📊", "")
        texto = texto.replace("📄", "")
        texto = texto.replace("📐", "")
        
        # Manutenção de Tópicos e Recuos
        # A fonte Arial padrão do FPDF restringe-se à tabela cp1252.
        # Substituímos marcadores estendidos por substitutos visuais suportados.
        texto = texto.replace("◦", "º") # Bolinha vazada mapeada para símbolo suportado
        texto = texto.replace("▪", "•") # Quadradinho não suportado, trocado por bolinha padrão
        
        # Garante que tabulações reais virem espaços padronizados para o PDF não errar a margem
        texto = texto.replace("\t", "    ")
        
        # Força a codificação Windows-1252 (cp1252) que suporta o marcador '•' sem quebrar
        return texto.encode('cp1252', 'ignore').decode('cp1252')

    @staticmethod
    def gerar_pdf(dados, laudo, obs_usuario, grafico_energia, grafico_chave, arquivo, grafico_remanso=None):
        pdf = PDFPersonalizado()
        pdf.add_page()
        
        # Aplicação do filtro de rigor técnico nos textos descritivos
        laudo_seguro = GeradorRelatorio._sanitizar_texto(laudo)
        obs_segura = GeradorRelatorio._sanitizar_texto(obs_usuario)
        
        num_topico = 1
        
        # 1. PARÂMETROS DE ENTRADA
        pdf.set_font("Arial", 'B', 11)
        pdf.set_fill_color(230, 230, 230)
        pdf.cell(0, 7, f" {num_topico}. PARÂMETROS DE ENTRADA (Fornecidos)", ln=True, fill=True)
        pdf.set_font("Arial", '', 10)
        
        entradas_originais = dados.get('entradas', {})
        
        # Tenta identificar qual equação foi usada nos parâmetros da interface
        funcao_utilizada = str(dados.get('funcao', 'Manning'))
        for k, v in entradas_originais.items():
            if "Função" in k or "Método" in k or "Equação" in k:
                funcao_utilizada = str(v)
                
        for k, v in entradas_originais.items():
            chave_exibicao = k
            
            # Substituição dinâmica do rótulo de coeficiente baseada na função
            if "Rugosidade" in k or "(n)" in k:
                if "Bazin" in funcao_utilizada:
                    # Usamos 'gama' por extenso devido à limitação do cp1252 no FPDF
                    chave_exibicao = "Coef. Bazin (gama)" 
                elif "Chézy" in funcao_utilizada:
                    chave_exibicao = "Coef. Chézy (C)"
                else:
                    chave_exibicao = "Rugosidade (n)"
                    
            pdf.cell(90, 6, f" {chave_exibicao}:", border=0)
            pdf.cell(0, 6, f"{v}", border=0, ln=True)
        pdf.ln(3)
        num_topico += 1

        # 2. PROPRIEDADES GEOMÉTRICAS E HIDRÁULICAS
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(0, 7, f" {num_topico}. PROPRIEDADES GEOMÉTRICAS CALCULADAS", ln=True, fill=True)
        pdf.set_font("Arial", '', 10)
        for k, v in dados.get('geometria', {}).items():
            pdf.cell(90, 6, f" {k}:", border=0)
            pdf.cell(0, 6, f"{v}", border=0, ln=True)
        pdf.ln(3)
        num_topico += 1

        # 3. CAPACIDADE E TRANSBORDAMENTO
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(0, 7, f" {num_topico}. VERIFICAÇÃO DE CAPACIDADE", ln=True, fill=True)
        pdf.set_font("Arial", '', 10)
        for k, v in dados.get('capacidade', {}).items():
            pdf.cell(90, 6, f" {k}:", border=0)
            pdf.cell(0, 6, f"{v}", border=0, ln=True)
        pdf.ln(3)
        num_topico += 1
        
        # X. ANÁLISE DE REMANSO (Aparece apenas se calculado)
        if 'remanso' in dados and dados['remanso']:
            pdf.set_font("Arial", 'B', 11)
            pdf.cell(0, 7, f" {num_topico}. ANÁLISE DE REMANSO (PERFIL D'ÁGUA)", ln=True, fill=True)
            pdf.set_font("Arial", '', 10)
            for k, v in dados['remanso'].items():
                pdf.cell(90, 6, f" {k}:", border=0)
                pdf.cell(0, 6, f"{v}", border=0, ln=True)
            pdf.ln(3)
            num_topico += 1

        # 4. ANÁLISE GRÁFICA
        
        # CORREÇÃO: Verificação de espaço antes de iniciar a seção de gráficos
        if pdf.get_y() > 200:
            pdf.add_page()
            
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(0, 7, f" {num_topico}. ANÁLISE GRÁFICA", ln=True, fill=True)
        pdf.ln(3)
        y_pos = pdf.get_y()
        
        if grafico_remanso and os.path.exists(grafico_remanso):
            if os.path.exists(grafico_energia) and os.path.exists(grafico_chave):
                pdf.image(grafico_energia, x=10, y=y_pos, w=90)
                pdf.image(grafico_chave, x=105, y=y_pos, w=90)
                pdf.ln(65)
                
                # CORREÇÃO: Nova verificação de espaço exclusiva para o gráfico de remanso
                if pdf.get_y() > 200:
                    pdf.add_page()
                    
                y_pos_2 = pdf.get_y()
                pdf.image(grafico_remanso, x=55, y=y_pos_2, w=100)
                pdf.ln(70)
        else:
            if os.path.exists(grafico_energia) and os.path.exists(grafico_chave):
                pdf.image(grafico_energia, x=10, y=y_pos, w=90)
                pdf.image(grafico_chave, x=105, y=y_pos, w=90)
                pdf.ln(65)
        num_topico += 1

        # 5. CONCLUSÕES E LAUDO
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(0, 7, f" {num_topico}. LAUDO TÉCNICO", ln=True, fill=True)
        pdf.set_font("Arial", '', 10)
        pdf.multi_cell(0, 6, laudo_seguro)
        pdf.ln(3)
        num_topico += 1

        # 6. OBSERVAÇÕES DO PROJETISTA
        if obs_segura and obs_segura.strip():
            pdf.set_font("Arial", 'B', 11)
            pdf.cell(0, 7, f" {num_topico}. OBSERVAÇÕES DO PROJETISTA", ln=True, fill=True)
            pdf.set_font("Arial", 'I', 9)
            aviso = ("Nota de Responsabilidade: As informações descritas neste tópico são de autoria "
                     "exclusiva do usuário. O sistema HidrON restringe sua garantia computacional "
                     "estritamente aos cálculos matemáticos dos tópicos anteriores.")
            pdf.set_text_color(150, 0, 0)
            pdf.multi_cell(0, 5, aviso)
            pdf.set_text_color(0, 0, 0)
            pdf.ln(2)
            pdf.set_font("Arial", '', 10)
            pdf.multi_cell(0, 6, obs_segura)
            pdf.ln(3)
            num_topico += 1

        # 7. REFERÊNCIAS
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(0, 7, f" {num_topico}. REFERÊNCIAS NORMATIVAS", ln=True, fill=True)
        pdf.set_font("Arial", '', 9)
        pdf.multi_cell(0, 5, "- ABNT NBR 9649: Projeto de redes coletoras de esgoto sanitário.\n"
                             "- ABNT NBR 10844: Instalações prediais de águas pluviais.\n"
                             "- AZEVEDO NETTO, J. M. Manual de Hidráulica.")

        pdf.output(arquivo)
        return arquivo