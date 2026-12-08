# -*- coding: utf-8 -*-
import tkinter as tk
import math

class DesenhistaCanvas:
    
    COR_FUNDO = "#1e242e"
    COR_LINHA = "#ffffff"
    COR_AGUA = "#a0d2eb"
    COR_BORDA_AGUA = "#005b96"
    COR_TEXTO = "#ff6b6b"
    COR_COTA = "#8892b0"
    COR_GRID = "#3a4454"  # Pontos do papel milimetrado (sutil)
    COR_EIXO = "#3a4659"  # Eixo de simetria central
    
    @classmethod
    def desenhar(cls, canvas, forma, b_str, y_str, lamb_str, Z_str, B_str="", D_str="", espessura = 0.05):
        canvas.delete("all")
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        if width <= 1 or height <= 1: return

        # 1. Obter valores REAIS informados pelo usuário
        try:
            b_real = float(b_str) if b_str and b_str != "." else 0.001
            B_real = float(B_str) if B_str and B_str != "." else None
            y_real = float(y_str) if y_str and y_str != "." else 0.0
            lamb_real = float(lamb_str) if lamb_str and lamb_str != "." else 0.0
            D_real = float(D_str) if D_str and D_str != "." else 0.001
            
            if forma in ["Circular", "Ferradura"]: 
                Z_real = D_real
            elif forma == "Ovoide": 
                Z_real = 1.5 * D_real
            else: 
                Z_real = float(Z_str) if Z_str and Z_str != "." else max(y_real * 1.5, 1.0)
                
            if Z_real <= 0: Z_real = 0.001
        except ValueError:
            return 

        # Proporção exata do nível da água (limitado a 100% visualmente)
        ratio_y = min(y_real / Z_real, 1.0) if y_real > 0 else 0.0

        # 2. Definir valores VISUAIS FIXOS para o desenho estático
        b_vis = 2.0
        Z_vis = 2.0
        lamb_vis = 0.5 

        if forma in ["Triangular", "Sarjeta"]:
            b_vis = 0.0
            lamb_vis = 1.5
        elif forma == "Retangular":
            lamb_vis = 0.0
        elif forma == "Ovoide":
            Z_vis = 3.0
            
        y_vis = ratio_y * Z_vis

        # 3. Escala fixa para um QUADRO PADRÃO perfeito
        LADO_QUADRO = 260
        
        if forma in ["Circular", "Ferradura", "Ovoide", "Retangular"]:
            w_virtual_vis = b_vis
        elif forma == "Sarjeta":
            w_virtual_vis = lamb_vis * Z_vis
        elif forma == "Triangular":
            w_virtual_vis = 2 * lamb_vis * Z_vis
        else: # Trapezoidal, Parabólica
            w_virtual_vis = b_vis + 2 * lamb_vis * Z_vis

        escala_x = LADO_QUADRO / max(w_virtual_vis, 0.01)
        escala_y = LADO_QUADRO / max(Z_vis, 0.01)
        escala = min(escala_x, escala_y)

        # 4. Centralização Perfeita e Variáveis de Água (NOVO LAYOUT)
        Z_px = Z_vis * escala
        
        # O centro (eixo) agora fica exatamente na quebra entre a 1ª e a 2ª coluna
        cx = width / 3
        cy = (height / 2) + (Z_px / 2)
        esp_px = 6 
        
        x_agua_esq = cx
        x_agua_dir = cx

        # --- MALHA DE PONTOS (Background milimetrado) ---
        passo_grid = 20
        for x in range(0, width, passo_grid):
            for y in range(0, height, passo_grid):
                canvas.create_rectangle(x, y, x+1, y+1, fill=cls.COR_GRID, outline="")

        # --- EIXO DE SIMETRIA (Traço-ponto) ---
        if forma != "Sarjeta":
            canvas.create_line(cx, 0, cx, height, fill=cls.COR_EIXO, dash=(10, 4, 2, 4), width=1)

        # --- DELIMITADORES DO PAINEL DIREITO (3ª Coluna) ---
        # Coordenada X onde começa o painel lateral
        x_painel = 2 * (width / 3)
        # Altura exata de cada um dos 3 blocos
        h_bloco = height / 3
        
        # 1. Linha vertical contínua separando a área de desenho (colunas 1 e 2) do painel (coluna 3)
        canvas.create_line(x_painel, 0, x_painel, height, fill=cls.COR_EIXO, width=2)
        
        # 2. Linhas horizontais cortando apenas a 3ª coluna para formar os 3 quadrados
        canvas.create_line(x_painel, h_bloco, width, h_bloco, fill=cls.COR_EIXO, width=2)
        canvas.create_line(x_painel, 2 * h_bloco, width, 2 * h_bloco, fill=cls.COR_EIXO, width=2)

        # --- FUNÇÃO DO SÍMBOLO D'ÁGUA ---
        def desenhar_simbolo_agua(x_pos, y_surf):
            l = 8 # Largura do triângulo
            h = 7 # Altura do triângulo
            # Triângulo invertido tocando a linha da água
            canvas.create_polygon(x_pos - l/2, y_surf - h, x_pos + l/2, y_surf - h, x_pos, y_surf, fill="", outline=cls.COR_BORDA_AGUA, width=1)
            # 3 Tracinhos horizontais clássicos acima
            canvas.create_line(x_pos - l/2, y_surf - h - 2, x_pos + l/2, y_surf - h - 2, fill=cls.COR_BORDA_AGUA, width=1)
            canvas.create_line(x_pos - l/3, y_surf - h - 5, x_pos + l/3, y_surf - h - 5, fill=cls.COR_BORDA_AGUA, width=1)
            canvas.create_line(x_pos - l/6, y_surf - h - 8, x_pos + l/6, y_surf - h - 8, fill=cls.COR_BORDA_AGUA, width=1)

        def fmt(v):
            s = f"{v:.2f}"
            if s.endswith(".00"): return s[:-3]
            if s.endswith("0"): return s[:-1]
            return s

        def desenhar_cota_horizontal(x1, x2, y_pos, texto):
            canvas.create_line(x1, y_pos, x2, y_pos, fill=cls.COR_COTA, arrow=tk.BOTH, width=1)
            canvas.create_text((x1+x2)/2, y_pos + 15, text=texto, fill=cls.COR_COTA, font=("Arial", 9))
            canvas.create_line(x1, y_pos-5, x1, y_pos+5, fill=cls.COR_COTA)
            canvas.create_line(x2, y_pos-5, x2, y_pos+5, fill=cls.COR_COTA)

        def desenhar_cota_vertical(x_pos, y1, y2, texto, offset=8, lado="dir"):
            canvas.create_line(x_pos, y1, x_pos, y2, fill=cls.COR_COTA, arrow=tk.BOTH, width=1)
            if lado == "dir":
                canvas.create_text(x_pos + offset, (y1+y2)/2, text=texto, fill=cls.COR_COTA, font=("Arial", 9), anchor="w")
            else:
                canvas.create_text(x_pos - offset, (y1+y2)/2, text=texto, fill=cls.COR_COTA, font=("Arial", 9), anchor="e")
            canvas.create_line(x_pos-5, y1, x_pos+5, y1, fill=cls.COR_COTA)
            canvas.create_line(x_pos-5, y2, x_pos+5, y2, fill=cls.COR_COTA)
        
        # ==========================================
        # CRIAÇÃO DA SEÇÃO FECHADA (Circular, Ovoide)
        # ==========================================
        if forma in ["Circular", "Ovoide"]:
            r = (b_vis / 2) * escala
            y_px = y_vis * escala
            
            # --- HACHURA E FUNDO DA SEÇÃO CIRCULAR/OVOIDE ---
            # stipple="gray25" gera o preenchimento texturizado (hachura do material)
            canvas.create_oval(cx - r - esp_px, cy - Z_px - esp_px, cx + r + esp_px, cy + esp_px, fill=cls.COR_COTA, stipple="gray25", outline="")
            canvas.create_oval(cx - r, cy - Z_px, cx + r, cy, fill=cls.COR_FUNDO, outline="")

            if y_px > 0:
                arg = max(-1.0, min(1.0, 1 - (2 * y_vis / Z_vis)))
                theta = 2 * math.acos(arg)
                ang_ini = 270 - math.degrees(theta / 2)
                ang_ext = math.degrees(theta)
                if y_vis >= Z_vis: ang_ini, ang_ext = 0, 359.9
                
                canvas.create_arc(cx - r, cy - Z_px, cx + r, cy,
                                  start=ang_ini, extent=ang_ext, style=tk.CHORD, 
                                  fill=cls.COR_AGUA, outline=cls.COR_BORDA_AGUA, width=1.5)
                
                meio_w = r * math.sin(theta / 2)
                x_agua_esq = cx - meio_w
                x_agua_dir = cx + meio_w
                
                ### --- CHAMADA MARCADOR DE SUPERFÍCIE DE ÁGUA (TRIÂNGULO INVRTIDO) --- ###
                x_marcador = x_agua_esq + (x_agua_dir - x_agua_esq) / 4
                desenhar_simbolo_agua(x_marcador, cy - y_px)
                # =========================================================================

            canvas.create_oval(cx - r - esp_px, cy - Z_px - esp_px, cx + r + esp_px, cy + esp_px, outline=cls.COR_LINHA, width=2)
            canvas.create_oval(cx - r, cy - Z_px, cx + r, cy, outline=cls.COR_LINHA, width=2)

            desenhar_cota_horizontal(cx - r, cx + r, cy + 25, f"D = {fmt(D_real)} m")
            
            if y_real > 0:
                x_cota_y = cx + r + esp_px + 25
                desenhar_cota_vertical(x_cota_y, cy, cy - y_px, f"y = {fmt(y_real)} m", lado="dir")

        # ==========================================
        # CRIAÇÃO DA SEÇÃO FERRADURA
        # ==========================================
        elif forma == "Ferradura":
            R = (b_vis / 2) * escala
            y_px = y_vis * escala
            C_y = cy - R
            
            pts_in = []
            for i in range(11):
                t = i / 10.0
                pts_in.append((cx + t * 0.7 * R, cy - 0.25 * R * (t**2)))
                
            pts_in.append((cx + R, cy - R))
            
            for i in range(1, 20):
                theta = i * math.pi / 20.0
                pts_in.append((cx + R * math.cos(theta), C_y - R * math.sin(theta)))
                
            pts_in.append((cx - R, cy - R))
            pts_in.append((cx - 0.7 * R, cy - 0.25 * R))
            
            for i in range(10):
                t = 1.0 - (i + 1) / 10.0
                pts_in.append((cx - t * 0.7 * R, cy - 0.25 * R * (t**2)))
                
            pts_out = []
            for px, py in pts_in:
                dx = px - cx
                dy = py - C_y
                dist = math.hypot(dx, dy)
                if dist > 0:
                    scale_pt = (dist + esp_px) / dist
                    pts_out.append((cx + dx * scale_pt, C_y + dy * scale_pt))
                else:
                    pts_out.append((px, py))
            
            # --- HACHURA E FUNDO DA SEÇÃO FERRADURA ---
            canvas.create_polygon(pts_out, fill=cls.COR_COTA, stipple="gray25", outline="")
            canvas.create_polygon(pts_in, fill=cls.COR_FUNDO, outline="")
            
            if y_px > 0:
                y_surf = cy - y_px
                water_pts = []
                for i in range(len(pts_in)):
                    p1 = pts_in[i]
                    p2 = pts_in[(i + 1) % len(pts_in)]
                    
                    if p1[1] >= y_surf:
                        water_pts.append(p1)
                        
                    if (p1[1] > y_surf and p2[1] < y_surf) or (p1[1] < y_surf and p2[1] > y_surf):
                        t_inter = (y_surf - p1[1]) / (p2[1] - p1[1])
                        x_int = p1[0] + t_inter * (p2[0] - p1[0])
                        water_pts.append((x_int, y_surf))
                        
                if water_pts:
                    canvas.create_polygon(water_pts, fill=cls.COR_AGUA, outline="")
                    surf_xs = [p[0] for p in water_pts if abs(p[1] - y_surf) < 1e-5]
                    if len(surf_xs) >= 2:
                        canvas.create_line(min(surf_xs), y_surf, max(surf_xs), y_surf, fill=cls.COR_BORDA_AGUA, width=1.5)
                        x_agua_esq = min(surf_xs)
                        x_agua_dir = max(surf_xs)
                        
                    ### --- CHAMADA MARCADOR DE SUPERFÍCIE DE ÁGUA (TRIÂNGULO INVRTIDO) --- ###
                    x_marcador = x_agua_esq + (x_agua_dir - x_agua_esq) / 4
                    desenhar_simbolo_agua(x_marcador, y_surf)
                    # =========================================================================
                        
            canvas.create_polygon(pts_out, fill="", outline=cls.COR_LINHA, width=1)
            canvas.create_polygon(pts_in, fill="", outline=cls.COR_LINHA, width=2)
            
            desenhar_cota_horizontal(cx - R, cx + R, cy + 25, f"D = {fmt(D_real)} m")
            
            if y_real > 0:
                x_cota_y = cx + R + esp_px + 25 
                desenhar_cota_vertical(x_cota_y, cy, cy - y_px, f"y = {fmt(y_real)} m", lado="dir")

        # ==========================================
        # CRIAÇÃO DA SEÇÃO PARABÓLICA
        # ==========================================
        elif forma == "Parabólica":
            topo_visivel_px = (b_vis + 2 * lamb_vis * Z_vis) * escala
            rx = topo_visivel_px / 2
            ry = Z_px
            y_px = y_vis * escala
            
            # --- HACHURA E FUNDO DA SEÇÃO PARABÓLICA ---
            canvas.create_arc(cx - rx - esp_px, cy - 2*ry - esp_px, cx + rx + esp_px, cy + esp_px, start=180, extent=180, style=tk.CHORD, fill=cls.COR_COTA, stipple="gray25", outline="")
            canvas.create_arc(cx - rx, cy - 2*ry, cx + rx, cy, start=180, extent=180, style=tk.CHORD, fill=cls.COR_FUNDO, outline="")
            
            canvas.create_arc(cx - rx, cy - 2*ry, cx + rx, cy, start=180, extent=180, style=tk.ARC, outline=cls.COR_LINHA, width=2)
            canvas.create_arc(cx - rx - esp_px, cy - 2*ry - esp_px, cx + rx + esp_px, cy + esp_px, start=180, extent=180, style=tk.ARC, outline=cls.COR_LINHA, width=1)
            
            # Margens do Chão - Parabólica
            comp_chao = 30
            
            # Esquerda (Desenha o preenchimento do chão, hachura e as 3 linhas de contorno)
            canvas.create_polygon(cx - rx, cy - ry, cx - rx - comp_chao, cy - ry, cx - rx - comp_chao, cy - ry + esp_px, cx - rx - esp_px, cy - ry + esp_px, fill=cls.COR_FUNDO, outline="")
            canvas.create_polygon(cx - rx, cy - ry, cx - rx - comp_chao, cy - ry, cx - rx - comp_chao, cy - ry + esp_px, cx - rx - esp_px, cy - ry + esp_px, fill=cls.COR_COTA, stipple="gray25", outline="")
            canvas.create_line(cx - rx, cy - ry, cx - rx - comp_chao, cy - ry, fill=cls.COR_LINHA, width=2)
            canvas.create_line(cx - rx - esp_px, cy - ry + esp_px, cx - rx - comp_chao, cy - ry + esp_px, fill=cls.COR_LINHA, width=1)
            canvas.create_line(cx - rx - comp_chao, cy - ry, cx - rx - comp_chao, cy - ry + esp_px, fill=cls.COR_LINHA, width=1)
            
            # Direita (Desenha o preenchimento do chão, hachura e as 3 linhas de contorno)
            canvas.create_polygon(cx + rx, cy - ry, cx + rx + comp_chao, cy - ry, cx + rx + comp_chao, cy - ry + esp_px, cx + rx + esp_px, cy - ry + esp_px, fill=cls.COR_FUNDO, outline="")
            canvas.create_polygon(cx + rx, cy - ry, cx + rx + comp_chao, cy - ry, cx + rx + comp_chao, cy - ry + esp_px, cx + rx + esp_px, cy - ry + esp_px, fill=cls.COR_COTA, stipple="gray25", outline="")
            canvas.create_line(cx + rx, cy - ry, cx + rx + comp_chao, cy - ry, fill=cls.COR_LINHA, width=2)
            canvas.create_line(cx + rx + esp_px, cy - ry + esp_px, cx + rx + comp_chao, cy - ry + esp_px, fill=cls.COR_LINHA, width=1)
            canvas.create_line(cx + rx + comp_chao, cy - ry, cx + rx + comp_chao, cy - ry + esp_px, fill=cls.COR_LINHA, width=1)

            if y_px > 0:
                v = max(-1.0, min(0.0, (y_vis / Z_vis) - 1.0))
                asin_rad = math.asin(v)
                asin_deg = math.degrees(asin_rad) 
                
                ang_ini = 180 - asin_deg
                ang_ext = 180 + 2 * asin_deg

                canvas.create_arc(cx - rx, cy - 2*ry, cx + rx, cy, start=ang_ini, extent=ang_ext, style=tk.CHORD, fill=cls.COR_AGUA, outline="")
                
                l_superficie_px = rx * math.cos(asin_rad)
                canvas.create_line(cx - l_superficie_px, cy - y_px, cx + l_superficie_px, cy - y_px, fill=cls.COR_BORDA_AGUA, width=1.5)
                
                x_agua_esq = cx - l_superficie_px
                x_agua_dir = cx + l_superficie_px
                
                ### --- CHAMADA MARCADOR DE SUPERFÍCIE DE ÁGUA (TRIÂNGULO INVRTIDO) --- ###
                x_marcador = x_agua_esq + (x_agua_dir - x_agua_esq) / 4
                desenhar_simbolo_agua(x_marcador, cy - y_px)
                # =========================================================================

            # ==========================================
            # COTA SUPERIOR (ABERTURA DA PARÁBOLA)
            # ==========================================
            topo_real_parabola = B_real if B_real is not None else (b_real + 2 * (lamb_real * Z_real))
            y_cota_sup = (cy - ry) - 25 # 25 pixels acima do topo da parábola
            
            # Desenha a linha, as setas e o texto da cota superior
            canvas.create_line(cx - rx, y_cota_sup, cx + rx, y_cota_sup, fill=cls.COR_COTA, arrow=tk.BOTH, width=1)
            canvas.create_text(cx, y_cota_sup - 10, text=f"B = {fmt(topo_real_parabola)} m", fill=cls.COR_COTA, font=("Arial", 9))
            canvas.create_line(cx - rx, y_cota_sup - 5, cx - rx, y_cota_sup + 5, fill=cls.COR_COTA)
            canvas.create_line(cx + rx, y_cota_sup - 5, cx + rx, y_cota_sup + 5, fill=cls.COR_COTA)
            # ==========================================
            
            if y_real > 0:
                x_cota_y = cx + rx + esp_px + 25 
                desenhar_cota_vertical(x_cota_y, cy, cy - y_px, f"y = {fmt(y_real)} m", lado="dir")
            
            x_cota_z = cx - rx - esp_px - 35
            desenhar_cota_vertical(x_cota_z, cy, cy - Z_px, f"Z = {fmt(Z_real)} m", lado="esq")

        # ==========================================
        # CRIAÇÃO DAS OUTRAS SEÇÕES ABERTAS (Trapezoidal, Retangular, Triangular, Sarjeta)
        # ==========================================
        else:
            y_px = y_vis * escala 
            b_px = b_vis * escala

            if forma == "Retangular": topo_px = b_px
            elif forma == "Triangular": topo_px = 2 * (lamb_vis * Z_vis) * escala
            elif forma == "Sarjeta": topo_px = (lamb_vis * Z_vis) * escala
            else: topo_px = b_px + 2 * (lamb_vis * Z_vis) * escala

            x_fe = cx - b_px/2 if forma != "Sarjeta" else cx + topo_px/2
            x_fd = cx + b_px/2 if forma != "Sarjeta" else x_fe
            x_te = cx - topo_px/2
            x_td = cx + topo_px/2
            y_topo = cy - Z_px

            comp_chao = 30
            
            # Calcula a intersecção exata do fundo do chão com a parede externa (mantendo a inclinação)
            dy_out = (cy + esp_px) - y_topo
            
            dx_esq = (x_fe - x_te)
            m_esq_wall = dx_esq / dy_out if dy_out > 0 else 0
            x_ext_te_baixo = (x_te - esp_px) + m_esq_wall * esp_px
            
            dx_dir = (x_fd - x_td)
            m_dir_wall = dx_dir / dy_out if dy_out > 0 else 0
            x_ext_td_baixo = (x_td + esp_px) + m_dir_wall * esp_px

            # --- HACHURA E CRIAÇÃO DO CHÃO / PAREDES (Seções Abertas) ---
            # Polígono unificado: Paredes + Chão com a mesma textura (stipple atua como hachura)
            canvas.create_polygon(
                x_te - comp_chao, y_topo,                    # Chão esq topo
                x_te - comp_chao, y_topo + esp_px,           # Chão esq baixo
                x_ext_te_baixo, y_topo + esp_px,             # Parede esq externa topo
                x_fe - esp_px, cy + esp_px,                  # Parede esq externa base
                x_fd + esp_px, cy + esp_px,                  # Parede dir externa base
                x_ext_td_baixo, y_topo + esp_px,             # Parede dir externa topo
                x_td + comp_chao, y_topo + esp_px,           # Chão dir baixo
                x_td + comp_chao, y_topo,                    # Chão dir topo
                x_td, y_topo,                                # Parede dir interna topo
                x_fd, cy,                                    # Parede dir interna base
                x_fe, cy,                                    # Parede esq interna base
                x_te, y_topo,                                # Parede esq interna topo
                fill=cls.COR_COTA, stipple="gray25", outline=""
            )

            if y_px > 0:
                if forma == "Retangular": x_ae, x_ad = x_fe, x_fd
                elif forma == "Triangular": l_a = (lamb_vis * y_vis) * escala; x_ae, x_ad = cx - l_a, cx + l_a
                elif forma == "Sarjeta": l_a = (lamb_vis * y_vis) * escala; x_ae, x_ad = x_fe - l_a, x_fe 
                else: l_a = (b_vis/2 + lamb_vis * y_vis) * escala; x_ae, x_ad = cx - l_a, cx + l_a
                    
                canvas.create_polygon(x_fe, cy, x_fd, cy, x_ad, cy - y_px, x_ae, cy - y_px, fill=cls.COR_AGUA, outline="")
                canvas.create_line(x_ae, cy - y_px, x_ad, cy - y_px, fill=cls.COR_BORDA_AGUA, width=1.5)
                
                x_agua_esq = x_ae
                x_agua_dir = x_ad
                
                ### --- CHAMADA MARCADOR DE SUPERFÍCIE DE ÁGUA (TRIÂNGULO INVRTIDO) --- ###
                x_marcador = x_agua_esq + (x_agua_dir - x_agua_esq) / 4
                desenhar_simbolo_agua(x_marcador, cy - y_px)
                # =========================================================

            # Linha Interna (contato com a água)
            canvas.create_line(x_te, y_topo, x_fe, cy, x_fd, cy, x_td, y_topo, fill=cls.COR_LINHA, width=2)
            
            # Linha Externa (fundo do canal) parando no nível inferior do chão
            canvas.create_line(x_ext_te_baixo, y_topo + esp_px, 
                               x_fe - esp_px, cy + esp_px, 
                               x_fd + esp_px, cy + esp_px, 
                               x_ext_td_baixo, y_topo + esp_px, fill=cls.COR_LINHA, width=1)

            # Contornos do chão (Esquerda)
            canvas.create_line(x_te, y_topo, x_te - comp_chao, y_topo, fill=cls.COR_LINHA, width=2)
            canvas.create_line(x_ext_te_baixo, y_topo + esp_px, x_te - comp_chao, y_topo + esp_px, fill=cls.COR_LINHA, width=1)
            canvas.create_line(x_te - comp_chao, y_topo, x_te - comp_chao, y_topo + esp_px, fill=cls.COR_LINHA, width=1)

            # Contornos do chão (Direita)
            canvas.create_line(x_td, y_topo, x_td + comp_chao, y_topo, fill=cls.COR_LINHA, width=2)
            canvas.create_line(x_ext_td_baixo, y_topo + esp_px, x_td + comp_chao, y_topo + esp_px, fill=cls.COR_LINHA, width=1)
            canvas.create_line(x_td + comp_chao, y_topo, x_td + comp_chao, y_topo + esp_px, fill=cls.COR_LINHA, width=1)

            if forma not in ["Triangular", "Sarjeta"]:
                desenhar_cota_horizontal(x_fe, x_fd, cy + 25, f"b = {fmt(b_real)} m")

            # ==========================================
            # NOVA COTA SUPERIOR (BASE MAIOR DO CANAL)
            # ==========================================
            if forma != "Retangular":
                if forma == "Triangular": 
                    topo_real = B_real if B_real is not None else 2 * (lamb_real * Z_real)
                elif forma == "Sarjeta": 
                    topo_real = B_real if B_real is not None else lamb_real * Z_real
                else: # Trapezoidal
                    topo_real = B_real if B_real is not None else (b_real + 2 * (lamb_real * Z_real))

                y_cota_sup = y_topo - 25 # Posição da linha 25 pixels acima do canal
                centro_topo_x = x_te + (x_td - x_te) / 2
                
                # Desenha a linha, as setas e o texto da cota superior
                canvas.create_line(x_te, y_cota_sup, x_td, y_cota_sup, fill=cls.COR_COTA, arrow=tk.BOTH, width=1)
                canvas.create_text(centro_topo_x, y_cota_sup - 10, text=f"B = {fmt(topo_real)} m", fill=cls.COR_COTA, font=("Arial", 9))
                canvas.create_line(x_te, y_cota_sup - 5, x_te, y_cota_sup + 5, fill=cls.COR_COTA)
                canvas.create_line(x_td, y_cota_sup - 5, x_td, y_cota_sup + 5, fill=cls.COR_COTA)
            # ==========================================
            
            
            if y_real > 0:
                x_cota_y = x_td + comp_chao + 15 
                desenhar_cota_vertical(x_cota_y, cy, cy - y_px, f"y = {fmt(y_real)} m", lado="dir")
            
            has_slope = lamb_vis > 0 and forma in ["Trapezoidal", "Triangular", "Sarjeta"]
            
            if has_slope:
                dy = 30
                dx = 30 * lamb_vis
                gap = 15 
                yt_top = y_topo + 20
                yt_bot = yt_top + dy
                
                m_esq = (x_fe - x_te) / Z_px if Z_px > 0 else 0
                x_wall_top = (x_te - esp_px) + (yt_top - y_topo) * m_esq
                x_wall_bot = (x_te - esp_px) + (yt_bot - y_topo) * m_esq
                
                xt_top = min(x_wall_top - gap, x_wall_bot - gap - dx)
                
                x_cota_z = xt_top - 50
            else:
                x_cota_z = x_te - comp_chao - 50 
                
            desenhar_cota_vertical(x_cota_z, cy, y_topo, f"Z = {fmt(Z_real)} m", lado="esq")

            if has_slope:
                xt_bot = xt_top + dx
                canvas.create_polygon(xt_top, yt_top, xt_top, yt_bot, xt_bot, yt_bot, outline=cls.COR_COTA, fill="", width=1)
                canvas.create_text(xt_top - 10, yt_top + dy/2, text="1", fill=cls.COR_COTA, font=("Arial", 8))
                canvas.create_text(xt_top + dx/2, yt_bot + 10, text=f"{fmt(lamb_real)}", fill=cls.COR_COTA, font=("Arial", 8))
        
        # ==========================================
        # BLOCO 1: MOTOR 3D - PERSPECTIVA AÉREA AVANÇADA (EMPURRÃO DINÂMICO)
        # ==========================================
        
        # Pega a largura do Canvas principal
        cw = canvas.winfo_width()
        if cw <= 1: cw = 800

        # ====================================================================
        # 1. POSIÇÕES BASE (Para a tela pequena) E TAMANHOS FIXOS
        # ====================================================================
        if forma == "Retangular":
            pos_x, pos_y = 590, 170
            escala_3d = escala * 0.30
            L_3d = 195
        elif forma == "Trapezoidal":
            pos_x, pos_y = 580, 175 
            escala_3d = escala * 0.34
            L_3d = 255
        elif forma == "Triangular":
            pos_x, pos_y = 575, 170
            escala_3d = escala * 0.41
            L_3d = 255
        elif forma == "Sarjeta":
            pos_x, pos_y = 635, 170
            escala_3d = escala * 0.34
            L_3d = 225
        elif forma == "Circular":
            pos_x, pos_y = 620, 180
            escala_3d = escala * 0.30
            L_3d = 210
        elif forma == "Parabólica":
            pos_x, pos_y = 590, 160
            escala_3d = escala * 0.34
            L_3d = 225
        elif forma == "Ferradura":
            pos_x, pos_y = 600, 170
            escala_3d = escala * 0.30
            L_3d = 210
        elif forma == "Ovoide":
            pos_x, pos_y = 600, 170
            escala_3d = escala * 0.30
            L_3d = 210
        else:
            pos_x, pos_y = 500, 200
            escala_3d = escala * 0.30
            L_3d = 210

        # ====================================================================
        # 2. A MÁGICA: EMPURRAR PARA A DIREITA
        # ====================================================================
        # Calcula o quanto a tela cresceu além do tamanho padrão de 800px.
        crescimento_tela = max(0, cw - 800)
        
        # O fator 0.5 empurra o desenho até a metade do crescimento da tela.
        # Ajuste esse valor! Se quiser empurrar mais rápido para a direita, 
        # mude para 0.7 ou 1.0. Se estiver indo demais, diminua para 0.3.
        empurrao_direita = crescimento_tela * 1.0
        
        # Aplica o empurrão APENAS no eixo horizontal
        cx_3d = pos_x + empurrao_direita
        cy_3d = pos_y

        # Variáveis Visuais Comuns
        alpha = math.radians(45)
        k = 0.6
        I_vis = 0.05
        L_chao = 30 
        
        b_px = b_vis * escala_3d
        y_px = y_vis * escala_3d
        Z_px_3d = Z_vis * escala_3d
        
        if forma == "Retangular":
            Z_px_3d *= 0.70
            y_px *= 0.70

        def projetar(X, Y, Z):
            xp = cx_3d + X + (Z * k * math.cos(alpha))
            yp = cy_3d - Y - (Z * k * math.sin(alpha)) + (Z * I_vis)
            return xp, yp

        # ====================================================================
        # AGORA SIM, SEPARAMOS A GEOMETRIA: SEÇÕES ABERTAS VS CURVAS
        # ====================================================================
        
        if forma in ["Retangular", "Trapezoidal", "Triangular", "Sarjeta"]:
            
            # 1. Vértices Cartesianos Locais
            if forma == "Sarjeta":
                x_fe, y_fe = 0, 0
                x_fd, y_fd = 0, 0
                x_te, y_te = -lamb_vis * Z_px_3d, Z_px_3d
                x_td, y_td = 0, Z_px_3d
                x_ae, y_ae = -lamb_vis * y_px, y_px
                x_ad, y_ad = 0, y_px
            elif forma == "Triangular":
                x_fe, y_fe = 0, 0
                x_fd, y_fd = 0, 0
                x_te, y_te = -lamb_vis * Z_px_3d, Z_px_3d
                x_td, y_td = lamb_vis * Z_px_3d, Z_px_3d
                x_ae, y_ae = -lamb_vis * y_px, y_px
                x_ad, y_ad = lamb_vis * y_px, y_px
            else: # Trapezoidal e Retangular
                x_fe, y_fe = -b_px/2, 0
                x_fd, y_fd = b_px/2, 0
                x_te, y_te = -b_px/2 - lamb_vis * Z_px_3d, Z_px_3d
                x_td, y_td = b_px/2 + lamb_vis * Z_px_3d, Z_px_3d
                x_ae, y_ae = -b_px/2 - lamb_vis * y_px, y_px
                x_ad, y_ad = b_px/2 + lamb_vis * y_px, y_px

            # Vértices do Chão Externo
            x_ce, y_ce = x_te - L_chao, y_te
            x_cd, y_cd = x_td + L_chao, y_td

            # 2. Projetar Faces (Frente e Fundo)
            pf_fe, p0_fe = projetar(x_fe, y_fe, L_3d), projetar(x_fe, y_fe, 0)
            pf_fd, p0_fd = projetar(x_fd, y_fd, L_3d), projetar(x_fd, y_fd, 0)
            pf_te, p0_te = projetar(x_te, y_te, L_3d), projetar(x_te, y_te, 0)
            pf_td, p0_td = projetar(x_td, y_td, L_3d), projetar(x_td, y_td, 0)
            pf_ae, p0_ae = projetar(x_ae, y_ae, L_3d), projetar(x_ae, y_ae, 0)
            pf_ad, p0_ad = projetar(x_ad, y_ad, L_3d), projetar(x_ad, y_ad, 0)
            pf_ce, p0_ce = projetar(x_ce, y_ce, L_3d), projetar(x_ce, y_ce, 0)
            pf_cd, p0_cd = projetar(x_cd, y_cd, L_3d), projetar(x_cd, y_cd, 0)

            # --- RENDERIZAÇÃO 3D E HACHURAS (Superfícies Texturizadas) ---
            canvas.create_polygon(*pf_ce, *pf_te, *p0_te, *p0_ce, fill=cls.COR_EIXO, stipple="gray25", outline="") 
            canvas.create_polygon(*pf_td, *pf_cd, *p0_cd, *p0_td, fill=cls.COR_EIXO, stipple="gray25", outline="") 

            canvas.create_polygon(*pf_te, *pf_fe, *p0_fe, *p0_te, fill=cls.COR_COTA, stipple="gray25", outline="") 
            if forma != "Triangular" and forma != "Sarjeta":
                canvas.create_polygon(*pf_fe, *pf_fd, *p0_fd, *p0_fe, fill=cls.COR_COTA, stipple="gray25", outline="") 
                canvas.create_polygon(*pf_fd, *pf_td, *p0_td, *p0_fd, fill=cls.COR_COTA, stipple="gray25", outline="") 

            canvas.create_line(*pf_ce, *pf_te, *pf_fe, *pf_fd, *pf_td, *pf_cd, fill=cls.COR_EIXO, dash=(2,2))

            if y_px > 0:
                canvas.create_polygon(*p0_ae, *p0_ad, *pf_ad, *pf_ae, fill=cls.COR_AGUA, outline=cls.COR_BORDA_AGUA)
                cor_agua_frente = "#6BA4D8"
                canvas.create_polygon(*p0_ae, *p0_ad, *p0_fd, *p0_fe, fill=cor_agua_frente, outline="")
                
                canvas.create_line(*p0_ae, *p0_ad, fill=cls.COR_BORDA_AGUA, width=2)
                canvas.create_line(*p0_ae, *pf_ae, fill=cls.COR_BORDA_AGUA, width=1) 
                canvas.create_line(*p0_ad, *pf_ad, fill=cls.COR_BORDA_AGUA, width=1) 

                x_centro = (x_ae + x_ad) / 2
                p1_tri = projetar(x_centro, y_px, 0)
                p2_tri = projetar(x_centro - 6, y_px + 10, 0)
                p3_tri = projetar(x_centro + 6, y_px + 10, 0)
                
                canvas.create_polygon(*p1_tri, *p2_tri, *p3_tri, fill="blue", outline="white", width=1)
                canvas.create_line(*projetar(x_centro - 10, y_px + 10, 0), *projetar(x_centro + 10, y_px + 10, 0), fill="blue", width=1) 

            canvas.create_line(*p0_te, *pf_te, fill=cls.COR_LINHA) 
            canvas.create_line(*p0_fe, *pf_fe, fill=cls.COR_LINHA) 
            canvas.create_line(*p0_ce, *pf_ce, fill=cls.COR_LINHA) 
            canvas.create_line(*p0_td, *pf_td, fill=cls.COR_LINHA) 
            if forma != "Triangular" and forma != "Sarjeta":
                canvas.create_line(*p0_fd, *pf_fd, fill=cls.COR_LINHA) 
            canvas.create_line(*p0_cd, *pf_cd, fill=cls.COR_LINHA) 
            
            canvas.create_line(*p0_ce, *p0_te, *p0_fe, *p0_fd, *p0_td, *p0_cd, fill=cls.COR_LINHA, width=2)
            if y_px > 0:
                canvas.create_line(*p0_ae, *p0_ad, fill=cls.COR_BORDA_AGUA, width=2)

        # ==========================================
        # BLOCO 1.2: MOTOR 3D - CANAIS CURVOS E FECHADOS
        # ==========================================
        elif forma in ["Circular", "Ovoide", "Ferradura", "Parabólica"]:

            # 1. Gerador Paramétrico de Curvas (Fatiamento em N pontos)
            N = 25  
            pts_perfil = [] 
            pts_teto = []   
            x_ae, x_ad = 0, 0 

            if forma == "Circular":
                R = Z_px_3d / 2
                for i in range(N + 1):
                    theta = math.pi + (math.pi * i / N)
                    pts_perfil.append((R * math.cos(theta), R + R * math.sin(theta)))
                for i in range(N + 1):
                    theta = 0 + (math.pi * i / N)
                    pts_teto.append((R * math.cos(theta), R + R * math.sin(theta)))
                dx = math.sqrt(max(0, R**2 - (y_px - R)**2)) if y_px > 0 else 0
                x_ae, x_ad = -dx, dx

            elif forma == "Parabólica":
                H = Z_px_3d
                W = b_px + 2 * (lamb_vis * Z_px_3d) 
                for i in range(N + 1):
                    x = -W/2 + (W * i / N)
                    y = H * (2*x / W)**2
                    pts_perfil.append((x, y))
                dx = (W/2) * math.sqrt(y_px / H) if (y_px > 0 and H > 0) else 0
                x_ae, x_ad = -dx, dx

            elif forma == "Ferradura":
                H = Z_px_3d        
                W = b_px
                R = W / 2
                H_str = H - R      
                
                pts_perfil.append((-R, R)) 
                for i in range(11):
                    t = 1.0 - (i / 10.0)
                    pts_perfil.append((-t * 0.7 * R, (t**2) * 0.25 * R))
                for i in range(1, 11):
                    t = i / 10.0
                    pts_perfil.append((t * 0.7 * R, (t**2) * 0.25 * R))
                pts_perfil.append((R, R)) 
                
                for i in range(N + 1):
                    theta = 0 + (math.pi * i / N)
                    pts_teto.append((R * math.cos(theta), R + R * math.sin(theta)))
                    
                if y_px > 0:
                    if y_px <= 0.25 * R:
                        t_val = math.sqrt(y_px / (0.25 * R)) if R > 0 else 0
                        dx = t_val * 0.7 * R
                    elif y_px <= R:
                        dx = 0.7 * R + (0.3 * R) * ((y_px - 0.25 * R) / (0.75 * R)) if R > 0 else 0
                    else:
                        dx = math.sqrt(max(0, R**2 - (y_px - R)**2))
                    x_ae, x_ad = -dx, dx

            elif forma == "Ovoide":
                H, W = Z_px_3d, b_px
                Hc = H / 2  
                for i in range(N + 1):
                    theta = math.pi + (math.pi * i / N)
                    pts_perfil.append(((W/2) * math.cos(theta), Hc + Hc * math.sin(theta)))
                for i in range(N + 1):
                    theta = 0 + (math.pi * i / N)
                    pts_teto.append(((W/2) * math.cos(theta), Hc + Hc * math.sin(theta)))
                if y_px > 0:
                    dx = (W/2) * math.sqrt(max(0, 1 - ((y_px - Hc)/Hc)**2))
                    x_ae, x_ad = -dx, dx

            # 2. Renderização do "Chão Externo" 3D e Hachuras
            if forma == "Parabólica":
                x_ce, y_ce = -W/2 - L_chao, H
                x_cd, y_cd = W/2 + L_chao, H
                p0_ce, pf_ce = projetar(x_ce, y_ce, 0), projetar(x_ce, y_ce, L_3d)
                p0_cd, pf_cd = projetar(x_cd, y_cd, 0), projetar(x_cd, y_cd, L_3d)
                p0_te, pf_te = projetar(-W/2, H, 0), projetar(-W/2, H, L_3d)
                p0_td, pf_td = projetar(W/2, H, 0), projetar(W/2, H, L_3d)
                
                canvas.create_polygon(*pf_ce, *pf_te, *p0_te, *p0_ce, fill=cls.COR_EIXO, stipple="gray25", outline="")
                canvas.create_polygon(*pf_td, *pf_cd, *p0_cd, *p0_td, fill=cls.COR_EIXO, stipple="gray25", outline="")
                canvas.create_line(*p0_ce, *p0_te, fill=cls.COR_LINHA, width=2)
                canvas.create_line(*p0_cd, *p0_td, fill=cls.COR_LINHA, width=2)
                canvas.create_line(*p0_ce, *pf_ce, fill=cls.COR_LINHA)
                canvas.create_line(*p0_cd, *pf_cd, fill=cls.COR_LINHA)
                canvas.create_line(*p0_te, *pf_te, fill=cls.COR_LINHA)
                canvas.create_line(*p0_td, *pf_td, fill=cls.COR_LINHA)

            # 3. Perfis Traseiros 
            pts_fundo_tras = [projetar(X, Y, L_3d) for X, Y in pts_perfil]
            canvas.create_line(*[c for pt in pts_fundo_tras for c in pt], fill=cls.COR_EIXO, dash=(2,2))
            if pts_teto:
                pts_teto_tras = [projetar(X, Y, L_3d) for X, Y in pts_teto]
                canvas.create_line(*[c for pt in pts_teto_tras for c in pt], fill=cls.COR_EIXO, dash=(2,2))

            # 4. Superfície Interna 3D e Hachuras
            for i in range(len(pts_perfil) - 1):
                p0_A = projetar(*pts_perfil[i], 0)
                p0_B = projetar(*pts_perfil[i+1], 0)
                pf_B = projetar(*pts_perfil[i+1], L_3d)
                pf_A = projetar(*pts_perfil[i], L_3d)
                canvas.create_polygon(*p0_A, *p0_B, *pf_B, *pf_A, fill=cls.COR_COTA, stipple="gray25", outline="")

            # --- MELHORIAS DE SOMBREADO ---
            if forma in ["Circular", "Ferradura", "Ovoide"]:
                N_shadow = 8  
                pts_shadow = []
                
                for i in range(N_shadow + 1):
                    theta = math.pi - (math.pi / 3) * (i / N_shadow)
                    if forma == "Circular":
                        R_s = Z_px_3d / 2
                        pts_shadow.append((R_s * math.cos(theta), R_s + R_s * math.sin(theta)))
                    elif forma == "Ferradura":
                        R_s = b_px / 2
                        pts_shadow.append((R_s * math.cos(theta), R_s + R_s * math.sin(theta)))
                    elif forma == "Ovoide":
                        W_s = b_px
                        H_s = Z_px_3d
                        Hc_s = H_s / 2  
                        pts_shadow.append(((W_s/2) * math.cos(theta), Hc_s + Hc_s * math.sin(theta)))

                stipples = ["gray25", "gray25", "gray25", "gray12", "gray12", "gray12", "", ""]
                for i in range(len(pts_shadow) - 1):
                    p0_A = projetar(*pts_shadow[i], 0)
                    p0_B = projetar(*pts_shadow[i+1], 0)
                    pf_B = projetar(*pts_shadow[i+1], L_3d)
                    pf_A = projetar(*pts_shadow[i], L_3d)
                    
                    stip = stipples[i] if i < len(stipples) else ""
                    if stip:
                        canvas.create_polygon(*p0_A, *p0_B, *pf_B, *pf_A, fill=cls.COR_COTA, stipple=stip, outline="")

            # 5. Volume D'Água Curvo e Símbolo 
            if y_px > 0:
                p0_ae, pf_ae = projetar(x_ae, y_px, 0), projetar(x_ae, y_px, L_3d)
                p0_ad, pf_ad = projetar(x_ad, y_px, 0), projetar(x_ad, y_px, L_3d)
                
                canvas.create_polygon(*p0_ae, *p0_ad, *pf_ad, *pf_ae, fill=cls.COR_AGUA, outline=cls.COR_BORDA_AGUA)
                
                cor_agua_frente = "#6BA4D8" 
                pts_agua_frente = [(x_ae, y_px)]
                for pt in pts_perfil:
                    if pt[1] < y_px: pts_agua_frente.append(pt)
                pts_agua_frente.append((x_ad, y_px))
                
                pts_poly = []
                for X, Y in pts_agua_frente:
                    pts_poly.extend(projetar(X, Y, 0))
                canvas.create_polygon(*pts_poly, fill=cor_agua_frente, outline="")
                
                canvas.create_line(*p0_ae, *p0_ad, fill=cls.COR_BORDA_AGUA, width=2) 
                canvas.create_line(*p0_ae, *pf_ae, fill=cls.COR_BORDA_AGUA, width=1)
                canvas.create_line(*p0_ad, *pf_ad, fill=cls.COR_BORDA_AGUA, width=1)

                x_centro = (x_ae + x_ad) / 2
                p1_tri = projetar(x_centro, y_px, 0)         
                p2_tri = projetar(x_centro - 6, y_px + 10, 0) 
                p3_tri = projetar(x_centro + 6, y_px + 10, 0) 
                
                canvas.create_polygon(*p1_tri, *p2_tri, *p3_tri, fill="blue", outline="white", width=1)
                canvas.create_line(*projetar(x_centro - 10, y_px + 10, 0), *projetar(x_centro + 10, y_px + 10, 0), fill="blue", width=1)

            # 6. Perfis Frontais 
            pts_fundo_frente = [projetar(X, Y, 0) for X, Y in pts_perfil]
            canvas.create_line(*[c for pt in pts_fundo_frente for c in pt], fill=cls.COR_LINHA, width=2)
                
            if pts_teto:
                pts_teto_frente = [projetar(X, Y, 0) for X, Y in pts_teto]
                canvas.create_line(*[c for pt in pts_teto_frente for c in pt], fill=cls.COR_LINHA, width=2)
            
            if forma == "Ferradura":
                p0_c1, pf_c1 = projetar(-R, H_str, 0), projetar(-R, H_str, L_3d)
                p0_c2, pf_c2 = projetar(R, H_str, 0), projetar(R, H_str, L_3d)
                canvas.create_line(*p0_c1, *pf_c1, fill=cls.COR_LINHA)
                canvas.create_line(*p0_c2, *pf_c2, fill=cls.COR_LINHA)

            # --- MELHORIAS DO CANAL CIRCULAR ---
            if forma == "Circular":
                R = Z_px_3d / 2
                x_11 = R * math.cos(2 * math.pi / 3)
                y_11 = R + R * math.sin(2 * math.pi / 3)
                p0_11 = projetar(x_11, y_11, 0)
                pf_11 = projetar(x_11, y_11, L_3d)
                canvas.create_line(*p0_11, *pf_11, fill=cls.COR_EIXO, dash=(4, 4), width=1)
                
                x_9 = R * math.cos(math.pi)
                y_9 = R + R * math.sin(math.pi)
                p0_9 = projetar(x_9, y_9, 0)
                pf_9 = projetar(x_9, y_9, L_3d)
                canvas.create_line(*p0_9, *pf_9, fill=cls.COR_EIXO, dash=(2, 6), width=1)