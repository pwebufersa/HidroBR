# -*- coding: utf-8 -*-
"""Gera o PDF da apostila de conceitos do HidroBR.

Execução: gerar.cmd, ou "python gerar_conceitos.py" nesta pasta.
Saída: ..\\conceitos.pdf.

Não há dependência externa. O PDF é escrito diretamente, com as fontes
padrão do formato (Times e Helvetica) e as fotos em JPEG. Nenhum pacote
precisa ser instalado e nenhuma conexão é usada.
"""

import datetime
import os
import re
import struct
import zlib

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.normpath(os.path.join(AQUI, "..", "conceitos.pdf"))

LARGURA = 595.276
ALTURA = 841.89
ESQ = 68.0
DIR = LARGURA - ESQ
TOPO = 84.0
LIMITE = 752.0
LARGURA_TEXTO = DIR - ESQ

AZUL = "143E78"
AZUL_CLARO = "E9F0F9"
VERDE = "1C7A5E"
VERDE_CLARO = "ECF6F1"
AMBAR = "A96408"
AMBAR_CLARO = "FBF2E3"
VERMELHO = "A3231B"
CINZA = "59636F"
LINHA = "D7DDE5"
TEXTO = "1F252D"
FUNDO_SUAVE = "F7F9FC"

# Larguras das fontes padrão, em milésimos de em, para os caracteres 32 a 255
# na codificação WinAnsi. Extraídas das métricas oficiais das catorze fontes.
_T = "250 333 408 500 500 833 778 180 333 333 500 564 250 333 250 278 500 500 500 500 500 500 500 500 500 500 278 278 564 564 564 444 921 722 667 667 722 611 556 722 722 333 389 722 611 889 722 722 556 722 667 556 611 722 722 944 722 722 611 333 278 333 469 500 333 444 500 444 500 444 333 500 500 278 278 500 278 778 500 500 500 500 333 389 278 500 500 722 500 500 444 480 200 480 541 350 500 350 333 500 444 1000 500 500 333 1000 556 333 889 350 611 350 350 333 333 444 444 350 500 1000 333 980 389 333 722 350 444 722 250 333 500 500 500 500 200 500 333 760 276 500 564 333 760 333 400 564 300 300 333 500 453 250 333 300 310 500 750 750 750 444 722 722 722 722 722 722 889 667 611 611 611 611 333 333 333 333 722 722 722 722 722 722 722 564 722 722 722 722 722 722 556 500 444 444 444 444 444 444 667 444 444 444 444 444 278 278 278 278 500 500 500 500 500 500 500 564 500 500 500 500 500 500 500 500"
_TB = "250 333 555 500 500 1000 833 278 333 333 500 570 250 333 250 278 500 500 500 500 500 500 500 500 500 500 333 333 570 570 570 500 930 722 667 722 722 667 611 778 778 389 500 778 667 944 722 778 611 778 722 556 667 722 722 1000 722 722 667 333 278 333 581 500 333 500 556 444 556 444 333 500 556 278 333 556 278 833 556 500 556 556 444 389 333 556 500 722 500 500 444 394 220 394 520 350 500 350 333 500 500 1000 500 500 333 1000 556 333 1000 350 667 350 350 333 333 500 500 350 500 1000 333 1000 389 333 722 350 444 722 250 333 500 500 500 500 220 500 333 747 300 500 570 333 747 333 400 570 300 300 333 556 540 250 333 300 330 500 750 750 750 500 722 722 722 722 722 722 1000 722 667 667 667 667 389 389 389 389 722 722 778 778 778 778 778 570 778 722 722 722 722 722 611 556 500 500 500 500 500 500 722 444 444 444 444 444 278 278 278 278 500 556 500 500 500 500 500 570 500 556 556 556 556 500 556 500"
_TI = "250 333 420 500 500 833 778 214 333 333 500 675 250 333 250 278 500 500 500 500 500 500 500 500 500 500 333 333 675 675 675 500 920 611 611 667 722 611 611 722 722 333 444 667 556 833 667 722 611 722 611 500 556 722 611 833 611 556 556 389 278 389 422 500 333 500 500 444 500 444 278 500 500 278 278 444 278 722 500 500 500 500 389 389 278 500 444 667 444 444 389 400 275 400 541 350 500 350 333 500 556 889 500 500 333 1000 500 333 944 350 556 350 350 333 333 556 556 350 500 889 333 980 389 333 667 350 389 556 250 389 500 500 500 500 275 500 333 760 276 500 675 333 760 333 400 675 300 300 333 500 523 250 333 300 310 500 750 750 750 500 611 611 611 611 611 611 889 667 611 611 611 611 333 333 333 333 722 667 722 722 722 722 722 675 722 722 722 722 722 556 611 500 500 500 500 500 500 500 667 444 444 444 444 444 278 278 278 278 500 500 500 500 500 500 500 675 500 500 500 500 500 444 500 444"
_H = "278 278 355 556 556 889 667 191 333 333 389 584 278 333 278 278 556 556 556 556 556 556 556 556 556 556 278 278 584 584 584 556 1015 667 667 722 722 667 611 778 722 278 500 667 556 833 722 778 667 778 722 667 611 722 667 944 667 667 611 278 278 278 469 556 333 556 556 500 556 556 278 556 556 222 222 500 222 833 556 556 556 556 333 500 278 556 500 722 500 500 500 334 260 334 584 350 556 350 222 556 333 1000 556 556 333 1000 667 333 1000 350 611 350 350 222 222 333 333 350 556 1000 333 1000 500 333 944 350 500 667 278 333 556 556 556 556 260 556 333 737 370 556 584 333 737 333 400 584 333 333 333 556 537 278 333 333 365 556 834 834 834 611 667 667 667 667 667 667 1000 722 667 667 667 667 278 278 278 278 722 722 778 778 778 778 778 584 778 722 722 722 722 667 667 611 556 556 556 556 556 556 889 500 556 556 556 556 278 278 278 278 556 556 556 556 556 556 556 584 611 556 556 556 556 500 556 500"
_HB = "278 333 474 556 556 889 722 238 333 333 389 584 278 333 278 278 556 556 556 556 556 556 556 556 556 556 333 333 584 584 584 611 975 722 722 722 722 667 611 778 722 278 556 722 611 833 722 778 667 778 722 667 611 722 667 944 667 667 611 333 278 333 584 556 333 556 611 556 611 556 333 611 611 278 278 556 278 889 611 611 611 611 389 556 333 611 556 778 556 556 500 389 280 389 584 350 556 350 278 556 500 1000 556 556 333 1000 667 333 1000 350 611 350 350 278 278 500 500 350 556 1000 333 1000 556 333 944 350 500 667 278 333 556 556 556 556 280 556 333 737 370 556 584 333 737 333 400 584 333 333 333 611 556 278 333 333 365 556 834 834 834 611 722 722 722 722 722 722 1000 722 667 667 667 667 278 278 278 278 722 722 778 778 778 778 778 584 778 722 722 722 722 667 667 611 556 556 556 556 556 556 889 556 556 556 556 556 278 278 278 278 611 611 611 611 611 611 611 584 611 611 611 611 611 556 611 556"

LARGURAS = {
    ("T", False): [int(v) for v in _T.split()],
    ("T", True): [int(v) for v in _TB.split()],
    ("T", "I"): [int(v) for v in _TI.split()],
    ("H", False): [int(v) for v in _H.split()],
    ("H", True): [int(v) for v in _HB.split()],
}

PADRAO = re.compile(r"\*\*(.+?)\*\*|_\{([^}]*)\}|\^\{([^}]*)\}")
ROTULO_FIG = re.compile(r"@fig:([a-z0-9_]+)")


def rgb(hexa):
    return tuple(int(hexa[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def largura_texto(texto, familia, negrito, tamanho):
    chave = ("T", "I") if familia == "I" else (familia, negrito)
    tabela = LARGURAS[chave]
    total = 0
    for caractere in texto:
        codigo = ord(caractere)
        if 32 <= codigo <= 255:
            total += tabela[codigo - 32]
        else:
            total += 500
    return total * tamanho / 1000.0


def analisar(texto):
    partes = []
    posicao = 0
    for achado in PADRAO.finditer(texto):
        if achado.start() > posicao:
            partes.append((texto[posicao:achado.start()], False, None))
        if achado.group(1) is not None:
            partes.append((achado.group(1), True, None))
        elif achado.group(2) is not None:
            partes.append((achado.group(2), False, "sub"))
        else:
            partes.append((achado.group(3), False, "sup"))
        posicao = achado.end()
    if posicao < len(texto):
        partes.append((texto[posicao:], False, None))

    fundidas = []
    for trecho in partes:
        if fundidas and fundidas[-1][1:] == trecho[1:] and trecho[0]:
            fundidas[-1] = (fundidas[-1][0] + trecho[0],) + trecho[1:]
        elif trecho[0]:
            fundidas.append(trecho)
    return fundidas


def fragmentos(texto):
    itens = []
    for trecho, negrito, tipo in analisar(texto):
        for pedaco in re.split(r"(\s+)", trecho):
            if pedaco:
                itens.append((pedaco, negrito, tipo))
    return itens


def largura_fragmento(item, tamanho, familia):
    texto, negrito, tipo = item
    escala = 0.7 if tipo == "sub" else 0.62 if tipo == "sup" else 1.0
    return largura_texto(texto, familia, negrito, tamanho * escala)


def quebrar(texto, largura, tamanho, familia):
    itens = fragmentos(texto) if isinstance(texto, str) else texto
    linhas = []
    atual = []
    usado = 0.0
    for item in itens:
        texto_item = item[0]
        largura_item = largura_fragmento(item, tamanho, familia)
        if texto_item.isspace():
            if atual:
                atual.append(item)
                usado += largura_item
            continue
        if atual and usado + largura_item > largura:
            while atual and atual[-1][0].isspace():
                atual.pop()
            linhas.append(atual)
            atual = []
            usado = 0.0
        atual.append(item)
        usado += largura_item
    if atual:
        linhas.append(atual)
    return linhas


def escapar(texto):
    return texto.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def dimensoes_jpeg(dados):
    posicao = 2
    while posicao < len(dados):
        if dados[posicao] != 0xFF:
            posicao += 1
            continue
        marcador = dados[posicao + 1]
        posicao += 2
        if marcador in (0xD8, 0xD9):
            continue
        comprimento = struct.unpack(">H", dados[posicao:posicao + 2])[0]
        if marcador in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                        0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            altura, largura = struct.unpack(">HH", dados[posicao + 3:posicao + 7])
            return largura, altura
        posicao += comprimento
    raise ValueError("JPEG sem marcador de dimensões")


class Caixa:
    """Resultado do arranjo de uma expressão matemática."""

    __slots__ = ("largura", "subida", "descida", "partes")

    def __init__(self, largura, subida, descida, partes):
        self.largura = largura
        self.subida = subida
        self.descida = descida
        self.partes = partes


def _argumento(fonte, posicao):
    while posicao < len(fonte) and fonte[posicao].isspace():
        posicao += 1
    if posicao >= len(fonte):
        return "", posicao
    if fonte[posicao] == "{":
        nivel = 1
        fim = posicao + 1
        while fim < len(fonte) and nivel:
            if fonte[fim] == "{":
                nivel += 1
            elif fonte[fim] == "}":
                nivel -= 1
            fim += 1
        return fonte[posicao + 1:fim - 1], fim
    return fonte[posicao], posicao + 1


def analisar_matematica(fonte):
    nos = []
    posicao = 0
    while posicao < len(fonte):
        caractere = fonte[posicao]
        if caractere.isspace():
            posicao += 1
            continue
        if caractere == "\\":
            fim = posicao + 1
            while fim < len(fonte) and fonte[fim].isalpha():
                fim += 1
            nome = fonte[posicao + 1:fim]
            if not nome:
                nome = fonte[posicao + 1] if posicao + 1 < len(fonte) else ""
                fim = posicao + 2
            posicao = fim
            if nome == "frac":
                numerador, posicao = _argumento(fonte, posicao)
                denominador, posicao = _argumento(fonte, posicao)
                nos.append(("frac", analisar_matematica(numerador),
                            analisar_matematica(denominador)))
            elif nome == "sqrt":
                conteudo, posicao = _argumento(fonte, posicao)
                nos.append(("sqrt", analisar_matematica(conteudo)))
            elif nome == "mathrm":
                conteudo, posicao = _argumento(fonte, posicao)
                for letra in conteudo:
                    nos.append(("t", letra, "T", False, 1.0))
            elif nome == "cdot":
                nos.append(("esp", 0.22))
                nos.append(("t", "·", "T", False, 1.0))
                nos.append(("esp", 0.22))
            elif nome in ("qquad", "quad"):
                nos.append(("esp", 1.6 if nome == "qquad" else 1.0))
            elif nome in (",", ";"):
                nos.append(("esp", 0.16 if nome == "," else 0.22))
            elif nome in ("left", "right"):
                if posicao < len(fonte):
                    nos.append(("t", fonte[posicao], "T", False, 1.0))
                    posicao += 1
            elif nome == " ":
                nos.append(("esp", 0.22))
            else:
                raise ValueError("Comando matemático desconhecido: \\%s" % nome)
        elif caractere in "^_":
            if not nos:
                raise ValueError("Sobrescrito sem base: %r" % fonte)
            base = nos.pop()
            subscrito = sobrescrito = None
            while posicao < len(fonte) and fonte[posicao] in "^_":
                marcador = fonte[posicao]
                conteudo, posicao = _argumento(fonte, posicao + 1)
                arranjo = analisar_matematica(conteudo)
                if marcador == "_":
                    subscrito = arranjo
                else:
                    sobrescrito = arranjo
            nos.append(("script", base, subscrito, sobrescrito))
        elif caractere.isalpha():
            nos.append(("t", caractere, "I", False, 1.0))
            posicao += 1
        elif caractere in "+-=<>":
            nos.append(("esp", 0.24))
            nos.append(("t", caractere, "T", False, 1.0))
            nos.append(("esp", 0.24))
            posicao += 1
        else:
            nos.append(("t", caractere, "T", False, 1.0))
            posicao += 1
    return nos


def _deslocar(caixa, dx, dy):
    partes = []
    for parte in caixa.partes:
        if parte[0] == "texto":
            partes.append(("texto", parte[1] + dx, parte[2] + dy) + parte[3:])
        else:
            pontos = [(x + dx, y + dy) for x, y in parte[3]]
            partes.append(("linha", 0, 0, pontos, parte[4]))
    return Caixa(caixa.largura, caixa.subida, caixa.descida, partes)


def _caixa_texto(texto, familia, negrito, tamanho):
    partes = [("texto", 0.0, 0.0, texto, familia, negrito, tamanho)]
    return Caixa(largura_texto(texto, familia, negrito, tamanho),
                 0.70 * tamanho, 0.22 * tamanho, partes)


def compor_matematica(nos, tamanho):
    if not nos:
        return Caixa(0.0, 0.0, 0.0, [])
    partes = []
    x = 0.0
    subida = 0.0
    descida = 0.0
    for no in nos:
        caixa = _compor_no(no, tamanho)
        partes.extend(_deslocar(caixa, x, 0.0).partes)
        x += caixa.largura
        subida = max(subida, caixa.subida)
        descida = max(descida, caixa.descida)
    return Caixa(x, subida, descida, partes)


def _compor_no(no, tamanho):
    tipo = no[0]
    if tipo == "t":
        _, texto, familia, negrito, escala = no
        return _caixa_texto(texto, familia, negrito, tamanho * escala)
    if tipo == "esp":
        return Caixa(no[1] * tamanho, 0.0, 0.0, [])
    if tipo == "frac":
        numerador = compor_matematica(no[1], tamanho * 0.94)
        denominador = compor_matematica(no[2], tamanho * 0.94)
        largura = max(numerador.largura, denominador.largura) + 0.30 * tamanho
        subida = 0.56 * tamanho + numerador.subida
        descida = 0.44 * tamanho + denominador.descida
        partes = []
        partes.extend(_deslocar(numerador, (largura - numerador.largura) / 2,
                                -0.56 * tamanho).partes)
        partes.extend(_deslocar(denominador, (largura - denominador.largura) / 2,
                                0.44 * tamanho).partes)
        partes.append(("linha", 0, 0,
                       [(0.03 * tamanho, -0.30 * tamanho),
                        (largura - 0.03 * tamanho, -0.30 * tamanho)], 0.7))
        return Caixa(largura, subida, descida, partes)
    if tipo == "sqrt":
        dentro = compor_matematica(no[1], tamanho)
        largura = 0.52 * tamanho + dentro.largura + 0.06 * tamanho
        subida = dentro.subida + 0.14 * tamanho
        descida = max(dentro.descida, 0.18 * tamanho)
        topo = -(dentro.subida + 0.06 * tamanho)
        partes = [("linha", 0, 0,
                   [(0.0, -0.30 * tamanho),
                    (0.13 * tamanho, 0.02 * tamanho),
                    (0.34 * tamanho, topo),
                    (largura, topo)], 0.8)]
        partes.extend(_deslocar(dentro, 0.40 * tamanho, 0.0).partes)
        return Caixa(largura, subida, descida, partes)
    if tipo == "script":
        _, base_no, subscrito, sobrescrito = no
        base = _compor_no(base_no, tamanho)
        menor = tamanho * 0.66
        caixa_sub = compor_matematica(subscrito, menor) if subscrito else None
        caixa_sobre = compor_matematica(sobrescrito, menor) if sobrescrito else None
        largura_extra = max(caixa_sub.largura if caixa_sub else 0.0,
                            caixa_sobre.largura if caixa_sobre else 0.0)
        largura = base.largura + largura_extra + 0.03 * tamanho
        subida = base.subida
        descida = base.descida
        partes = list(base.partes)
        if caixa_sobre:
            dy = -0.44 * tamanho
            partes.extend(_deslocar(caixa_sobre, base.largura + 0.02 * tamanho,
                                    dy).partes)
            subida = max(subida, -dy + caixa_sobre.subida)
        if caixa_sub:
            dy = 0.24 * tamanho
            partes.extend(_deslocar(caixa_sub, base.largura + 0.02 * tamanho,
                                    dy).partes)
            descida = max(descida, dy + caixa_sub.descida)
        return Caixa(largura, subida, descida, partes)
    raise ValueError("Nó matemático desconhecido: %r" % (tipo,))


class Documento:
    """Escritor mínimo de PDF, com coordenadas medidas a partir do topo."""

    def __init__(self):
        self.objetos = [b"", b""]
        self.fontes = {}
        self.imagens = {}
        self.paginas = []
        self.atual = None
        self.numero = 0
        self._criar_fontes()

    def _criar_fontes(self):
        catalogo = [
            ("F1", "Times-Roman"), ("F2", "Times-Bold"), ("F3", "Times-Italic"),
            ("F4", "Helvetica"), ("F5", "Helvetica-Bold"),
        ]
        for nome, base in catalogo:
            corpo = ("<< /Type /Font /Subtype /Type1 /BaseFont /%s "
                     "/Encoding /WinAnsiEncoding >>" % base).encode("latin-1")
            self.fontes[nome] = self._obj(corpo)

    def _obj(self, corpo):
        self.objetos.append(corpo)
        return len(self.objetos) - 1

    @staticmethod
    def fonte(familia, negrito):
        if familia == "H":
            return "F5" if negrito else "F4"
        if familia == "I":
            return "F3"
        return "F2" if negrito else "F1"

    @staticmethod
    def Y(y):
        return ALTURA - y

    def nova_pagina(self):
        self.numero += 1
        self.atual = []
        self.paginas.append(self.atual)
        return self.atual

    def registrar_imagem(self, nome, caminho):
        if nome in self.imagens:
            return self.imagens[nome]
        with open(caminho, "rb") as arquivo:
            dados = arquivo.read()
        largura, altura = dimensoes_jpeg(dados)
        ident = "Im%d" % (len(self.imagens) + 1)
        corpo = (("<< /Type /XObject /Subtype /Image /Width %d /Height %d "
                  "/ColorSpace /DeviceRGB /BitsPerComponent 8 "
                  "/Filter /DCTDecode /Length %d >>\nstream\n")
                 % (largura, altura, len(dados))).encode("latin-1")
        corpo += dados + b"\nendstream"
        registro = (ident, self._obj(corpo), largura, altura)
        self.imagens[nome] = registro
        return registro

    def retangulo(self, x, y, largura, altura, fundo=None, borda=None,
                  espessura=1.0, raio=0.0):
        if raio:
            self._caminho_arredondado(x, y, largura, altura, raio, fundo, borda,
                                      espessura)
            return
        if fundo:
            self.atual.append("%.3f %.3f %.3f rg" % rgb(fundo))
            self.atual.append("%.3f %.3f %.3f %.3f re f" %
                              (x, self.Y(y + altura), largura, altura))
        if borda:
            self.atual.append("%.3f %.3f %.3f RG" % rgb(borda))
            self.atual.append("%.3f w" % espessura)
            self.atual.append("%.3f %.3f %.3f %.3f re S" %
                              (x, self.Y(y + altura), largura, altura))

    def _caminho_arredondado(self, x, y, largura, altura, raio, fundo, borda,
                             espessura):
        k = 0.5523 * raio
        x1, y1 = x, y
        x2, y2 = x + largura, y + altura
        caminho = [
            "%.3f %.3f m" % (x1 + raio, self.Y(y1)),
            "%.3f %.3f l" % (x2 - raio, self.Y(y1)),
            "%.3f %.3f %.3f %.3f %.3f %.3f c" %
            (x2 - raio + k, self.Y(y1), x2, self.Y(y1 + raio - k),
             x2, self.Y(y1 + raio)),
            "%.3f %.3f l" % (x2, self.Y(y2 - raio)),
            "%.3f %.3f %.3f %.3f %.3f %.3f c" %
            (x2, self.Y(y2 - raio + k), x2 - raio + k, self.Y(y2),
             x2 - raio, self.Y(y2)),
            "%.3f %.3f l" % (x1 + raio, self.Y(y2)),
            "%.3f %.3f %.3f %.3f %.3f %.3f c" %
            (x1 + raio - k, self.Y(y2), x1, self.Y(y2 - raio + k),
             x1, self.Y(y2 - raio)),
            "%.3f %.3f l" % (x1, self.Y(y1 + raio)),
            "%.3f %.3f %.3f %.3f %.3f %.3f c" %
            (x1, self.Y(y1 + raio - k), x1 + raio - k, self.Y(y1),
             x1 + raio, self.Y(y1)),
            "h",
        ]
        self.atual.extend(caminho)
        if fundo:
            self.atual.append("%.3f %.3f %.3f rg" % rgb(fundo))
            self.atual.append("f")
        if borda:
            self.atual.append("%.3f %.3f %.3f RG" % rgb(borda))
            self.atual.append("%.3f w" % espessura)
            self.atual.append("S")

    def linha(self, x1, y1, x2, y2, cor, espessura=1.0, tracejado=None):
        self.atual.append("%.3f %.3f %.3f RG" % rgb(cor))
        self.atual.append("%.3f w" % espessura)
        if tracejado:
            self.atual.append("[%.1f %.1f] 0 d" % tracejado)
        self.atual.append("%.3f %.3f m %.3f %.3f l S" %
                          (x1, self.Y(y1), x2, self.Y(y2)))
        if tracejado:
            self.atual.append("[] 0 d")

    def poligono(self, pontos, fundo=None, borda=None, espessura=1.0):
        if not pontos:
            return
        caminho = ["%.3f %.3f m" % (pontos[0][0], self.Y(pontos[0][1]))]
        for x, y in pontos[1:]:
            caminho.append("%.3f %.3f l" % (x, self.Y(y)))
        caminho.append("h")
        self.atual.extend(caminho)
        if fundo:
            self.atual.append("%.3f %.3f %.3f rg" % rgb(fundo))
            self.atual.append("f")
        if borda:
            self.atual.append("%.3f %.3f %.3f RG" % rgb(borda))
            self.atual.append("%.3f w" % espessura)
            self.atual.append("S")

    def polilinha(self, pontos, cor, espessura=1.0):
        if len(pontos) < 2:
            return
        self.atual.append("%.3f %.3f %.3f RG" % rgb(cor))
        self.atual.append("%.3f w" % espessura)
        self.atual.append("%.3f %.3f m" % (pontos[0][0], self.Y(pontos[0][1])))
        for x, y in pontos[1:]:
            self.atual.append("%.3f %.3f l" % (x, self.Y(y)))
        self.atual.append("S")

    def circulo(self, cx, cy, raio, cor):
        k = 0.5523 * raio
        y = self.Y(cy)
        self.atual.append("%.3f %.3f %.3f rg" % rgb(cor))
        self.atual.append("%.3f %.3f m" % (cx + raio, y))
        self.atual.append("%.3f %.3f %.3f %.3f %.3f %.3f c" %
                          (cx + raio, y + k, cx + k, y + raio, cx, y + raio))
        self.atual.append("%.3f %.3f %.3f %.3f %.3f %.3f c" %
                          (cx - k, y + raio, cx - raio, y + k, cx - raio, y))
        self.atual.append("%.3f %.3f %.3f %.3f %.3f %.3f c" %
                          (cx - raio, y - k, cx - k, y - raio, cx, y - raio))
        self.atual.append("%.3f %.3f %.3f %.3f %.3f %.3f c" %
                          (cx + k, y - raio, cx + raio, y - k, cx + raio, y))
        self.atual.append("f")

    def seta(self, x1, y1, x2, y2, cor, espessura=1.0, ponta=6.0):
        self.linha(x1, y1, x2, y2, cor, espessura)
        import math
        angulo = math.atan2(y2 - y1, x2 - x1)
        base_x = x2 - ponta * math.cos(angulo)
        base_y = y2 - ponta * math.sin(angulo)
        largura = ponta * 0.36
        p1 = (x2, y2)
        p2 = (base_x + largura * math.sin(angulo),
              base_y - largura * math.cos(angulo))
        p3 = (base_x - largura * math.sin(angulo),
              base_y + largura * math.cos(angulo))
        self.poligono([p1, p2, p3], fundo=cor)

    def arco(self, cx, cy, raio, inicio, fim, cor, espessura=1.0):
        import math
        passos = 18
        pontos = []
        for i in range(passos + 1):
            angulo = math.radians(inicio + (fim - inicio) * i / passos)
            pontos.append((cx + raio * math.cos(angulo),
                           cy + raio * math.sin(angulo)))
        self.polilinha(pontos, cor, espessura)

    def imagem(self, nome, x, y, largura, altura):
        ident = self.imagens[nome][0]
        self.atual.append("q %.3f 0 0 %.3f %.3f %.3f cm /%s Do Q" %
                          (largura, altura, x, self.Y(y + altura), ident))

    def texto(self, x, y, itens, tamanho, cor, familia="T", espacamento=0.0,
              espaco_palavra=0.0):
        self.atual.append("BT")
        if espaco_palavra:
            self.atual.append("%.3f Tw" % espaco_palavra)
        self.atual.append("%.4f %.4f %.4f rg" % rgb(cor))
        for texto, negrito, tipo in itens:
            escala = 0.7 if tipo == "sub" else 0.62 if tipo == "sup" else 1.0
            deslocamento = 0.22 * tamanho if tipo == "sub" else \
                -0.34 * tamanho if tipo == "sup" else 0.0
            corpor = tamanho * escala
            self.atual.append("/%s %.3f Tf" % (self.fonte(familia, negrito), corpor))
            self.atual.append("%.3f Tc" % espacamento)
            self.atual.append("1 0 0 1 %.3f %.3f Tm" %
                              (x, self.Y(y + deslocamento)))
            try:
                convertido = texto.encode("cp1252").decode("latin-1")
            except UnicodeEncodeError:
                raise ValueError("Caractere fora da codificação WinAnsi: %r" %
                                 texto)
            self.atual.append("(%s) Tj" % escapar(convertido))
            x += largura_texto(texto, familia, negrito, corpor)
            x += espacamento * len(texto)
        if espaco_palavra:
            self.atual.append("0 Tw")
        self.atual.append("ET")

    def matematica(self, caixa, x, y, cor):
        for parte in caixa.partes:
            if parte[0] == "texto":
                _, dx, dy, texto, familia, negrito, tamanho = parte
                self.texto(x + dx, y + dy, [(texto, negrito, None)], tamanho,
                           cor, familia=familia)
            else:
                _, _, _, pontos, espessura = parte
                for (ax, ay), (bx, by) in zip(pontos, pontos[1:]):
                    self.linha(x + ax, y + ay, x + bx, y + by, cor, espessura)

    def salvar(self, caminho):
        recursos = []
        recursos.append("/Font << %s >>" % " ".join(
            "/%s %d 0 R" % (nome, ident) for nome, ident in self.fontes.items()))
        if self.imagens:
            recursos.append("/XObject << %s >>" % " ".join(
                "/%s %d 0 R" % (registro[0], registro[1])
                for registro in self.imagens.values()))
        recursos.append("/ProcSet [/PDF /Text /ImageC]")
        id_recursos = self._obj(("<< %s >>" % " ".join(recursos)).encode("latin-1"))

        id_conteudos = []
        for operacoes in self.paginas:
            dados = zlib.compress("\n".join(operacoes).encode("latin-1"))
            id_conteudos.append(self._obj(
                b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(dados)
                + dados + b"\nendstream"))

        id_paginas = self._obj(b"")
        id_paginas_objetos = []
        for conteudo in id_conteudos:
            id_paginas_objetos.append(self._obj(
                ("<< /Type /Page /Parent %d 0 R /MediaBox [0 0 %.3f %.3f] "
                 "/Resources %d 0 R /Contents %d 0 R >>" %
                 (id_paginas, LARGURA, ALTURA, id_recursos, conteudo))
                .encode("latin-1")))
        self.objetos[id_paginas] = (
            ("<< /Type /Pages /Count %d /Kids [%s] >>" %
             (len(id_paginas_objetos),
              " ".join("%d 0 R" % i for i in id_paginas_objetos)))
            .encode("latin-1"))
        self.objetos[1] = (
            "<< /Type /Catalog /Pages %d 0 R >>" % id_paginas).encode("latin-1")
        id_info = self._obj(
            "<< /Title (Agua em canais abertos: conceitos de hidraulica de "
            "condutos livres) /Author (HidroBR - UFERSA) "
            "/Subject (Apostila de apoio) /Creator (HidroBR) >>".encode("latin-1"))
        total = len(self.objetos)

        saida = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        posicoes = [0]
        for indice, corpo in enumerate(self.objetos[1:], start=1):
            posicoes.append(len(saida))
            saida += b"%d 0 obj\n" % indice
            saida += corpo
            saida += b"\nendobj\n"
        inicio = len(saida)
        saida += b"xref\n0 %d\n" % total
        saida += b"0000000000 65535 f \n"
        for posicao in posicoes[1:]:
            saida += b"%010d 00000 n \n" % posicao
        saida += (b"trailer\n<< /Size %d /Root 1 0 R /Info %d 0 R >>\n"
                  b"startxref\n%d\n%%%%EOF\n" % (total, id_info, inicio))
        with open(caminho, "wb") as arquivo:
            arquivo.write(saida)
        return caminho


# --------------------------------------------------------------------------
# Diagramas
# --------------------------------------------------------------------------

def desenhar_fluxo(d, x, y, largura, altura):
    caixas = [
        ("Entradas", "geometria, Q, I e n"),
        ("Incógnita", "uma grandeza em branco"),
        ("Solução", "álgebra ou busca de raiz"),
        ("Saída", "alertas e laudo"),
    ]
    vao = 16.0
    largura_caixa = (largura - 3 * vao) / 4.0
    altura_caixa = 50.0
    topo = y + 16.0
    for indice, (titulo, detalhe) in enumerate(caixas):
        cx = x + indice * (largura_caixa + vao)
        d.retangulo(cx, topo, largura_caixa, altura_caixa, fundo=AZUL_CLARO,
                    borda=AZUL, espessura=0.8, raio=5)
        d.texto(cx + largura_caixa / 2, topo + 20, [(titulo, True, None)],
                8.7, AZUL, familia="H", espacamento=0.2)
        # centraliza manualmente o detalhe
        pedacos = fragmentos(detalhe)
        medida = sum(largura_fragmento(p, 7.2, "H") for p in pedacos)
        d.texto(cx + (largura_caixa - medida) / 2, topo + 34, pedacos,
                7.2, CINZA, familia="H")
    for indice in range(3):
        inicio = x + (indice + 1) * largura_caixa + indice * vao
        d.seta(inicio + 1.0, topo + altura_caixa / 2, inicio + vao - 1.0,
               topo + altura_caixa / 2, AZUL, 0.9, 5.0)


def desenhar_secao(d, x, y, largura, altura):
    escala = min(largura / 380.0, altura / 215.0)
    ox = x + (largura - 380 * escala) / 2
    oy = y + (altura - 215 * escala) / 2

    def P(px, py):
        return (ox + px * escala, oy + py * escala)

    fundo = d.poligono([P(50, 120), P(330, 120), P(290, 170), P(90, 170)],
                       fundo="E4EEF9")
    d.polilinha([P(26, 90), P(90, 170), P(290, 170), P(354, 90)],
                AZUL, 1.6)
    d.polilinha([P(50, 120), P(330, 120)], AZUL, 1.2)

    # tirante
    d.seta(P(72, 120)[0], P(72, 120)[1], P(72, 170)[0], P(72, 170)[1],
           CINZA, 0.7, 4.5)
    d.seta(P(72, 170)[0], P(72, 170)[1], P(72, 120)[0], P(72, 120)[1],
           CINZA, 0.7, 4.5)
    d.texto(P(66, 149)[0], P(66, 149)[1], [("y", False, None)], 8.4, CINZA,
            familia="T")

    # base
    d.seta(P(90, 194)[0], P(90, 194)[1], P(290, 194)[0], P(290, 194)[1],
           CINZA, 0.7, 4.5)
    d.seta(P(290, 194)[0], P(290, 194)[1], P(90, 194)[0], P(90, 194)[1],
           CINZA, 0.7, 4.5)
    d.texto(P(190, 205)[0], P(190, 205)[1], [("b", False, None)], 8.4, CINZA,
            familia="T")

    # largura do topo
    d.linha(P(50, 120)[0], P(50, 120)[1], P(50, 74)[0], P(50, 74)[1],
            CINZA, 0.6, (2, 2))
    d.linha(P(330, 120)[0], P(330, 120)[1], P(330, 74)[0], P(330, 74)[1],
            CINZA, 0.6, (2, 2))
    d.seta(P(50, 82)[0], P(50, 82)[1], P(330, 82)[0], P(330, 82)[1],
           CINZA, 0.7, 4.5)
    d.seta(P(330, 82)[0], P(330, 82)[1], P(50, 82)[0], P(50, 82)[1],
           CINZA, 0.7, 4.5)
    d.texto(P(190, 72)[0], P(190, 72)[1], [("B", False, None)], 8.4, CINZA,
            familia="T")

    # talude
    d.arco(P(290, 170)[0], P(290, 170)[1], 25 * escala, -51.3, 0, CINZA, 0.7)
    d.texto(P(322, 154)[0], P(322, 154)[1], [("z", False, None)], 8.2, CINZA)
    d.texto(P(180, 148)[0], P(180, 148)[1], [("A", False, None)], 9.0, AZUL,
            familia="H")
    d.texto(P(58, 142)[0], P(58, 142)[1], [("P", False, None)], 8.2, AZUL)


def desenhar_energia(d, x, y, largura, altura):
    import math
    ox = x + 40.0
    oy = y + altura - 30.0
    eixo_x = largura - 62.0
    eixo_y = altura - 54.0
    d.seta(ox, oy, ox + eixo_x + 12, oy, CINZA, 0.8, 5.5)
    d.seta(ox, oy, ox, oy - eixo_y - 12, CINZA, 0.8, 5.5)
    d.texto(ox + eixo_x + 14, oy + 3, [("E", False, None)], 9.0, CINZA)
    d.texto(ox - 4, oy - eixo_y - 16, [("y", False, None)], 9.0, CINZA)

    def curva(e):
        return 0.5 * e + 1.4 / e

    pontos = []
    e = 0.62
    while e <= 7.4:
        pontos.append((ox + e * eixo_x / 8.0, oy - curva(e) * eixo_y / 5.8))
        e += 0.06
    d.polilinha(pontos, AZUL, 1.8)

    e_min, y_min = math.sqrt(2.8), 2 * math.sqrt(2.8) * 0.5 + 1.4 / math.sqrt(2.8)
    px = ox + e_min * eixo_x / 8.0
    py = oy - y_min * eixo_y / 5.8
    d.linha(px, py, px, oy, CINZA, 0.6, (2, 2))
    d.linha(px, py, ox, py, CINZA, 0.6, (2, 2))
    d.circulo(px, py, 2.6, VERDE)
    d.texto(px, oy + 14, [("E", False, None), ("min", False, "sub")], 8.0,
            CINZA, espacamento=0.0)
    d.texto(ox - 4, py + 3, [("y", False, None), ("c", False, "sub")], 8.0,
            CINZA, espacamento=0.0)
    d.texto(ox + eixo_x * 0.60, oy - eixo_y * 0.10,
            [("subcrítico", False, None)], 8.6, VERDE, familia="H")
    d.texto(ox + eixo_x * 0.04, oy - eixo_y * 0.80,
            [("supercrítico", False, None)], 8.6, VERMELHO, familia="H")


def desenhar_bissecao(d, x, y, largura, altura):
    ox = x + 40.0
    oy = y + altura - 30.0
    eixo_x = largura - 62.0
    eixo_y = altura - 54.0
    d.seta(ox, oy, ox + eixo_x + 12, oy, CINZA, 0.8, 5.5)
    d.seta(ox, oy, ox, oy - eixo_y - 12, CINZA, 0.8, 5.5)
    d.texto(ox + eixo_x + 10, oy + 3, [("tirante", False, None)], 8.4, CINZA)
    d.texto(ox - 6, oy - eixo_y - 16, [("vazão", False, None)], 8.4, CINZA)

    pontos = []
    t = 0.3
    while t <= 7.0:
        pontos.append((ox + t * eixo_x / 8.0, oy - 0.1 * t * t * eixo_y / 5.2))
        t += 0.08
    d.polilinha(pontos, AZUL, 1.8)

    t_raiz = (2.6 / 0.1) ** 0.5
    px = ox + t_raiz * eixo_x / 8.0
    py = oy - 2.6 * eixo_y / 5.2
    d.linha(ox, py, px, py, CINZA, 0.6, (2, 2))
    d.linha(px, py, px, oy, CINZA, 0.6, (2, 2))
    d.circulo(px, py, 2.6, VERDE)
    d.texto(ox + 2, py - 6, [("Q pedida", False, None)], 7.8, CINZA)
    d.texto(px, oy + 14, [("y", False, None)], 8.4, CINZA)

    a, b = 4.0, 6.0
    xa = ox + a * eixo_x / 8.0
    xb = ox + b * eixo_x / 8.0
    d.linha(xa, oy, xa, oy + 8, AMBAR, 0.8)
    d.linha(xb, oy, xb, oy + 8, AMBAR, 0.8)
    d.seta(xa, oy + 14, xb, oy + 14, AMBAR, 0.8, 5.0)
    d.texto(xa - 2, oy + 26, [("a", False, None)], 8.2, CINZA)
    d.texto(xb - 2, oy + 26, [("b", False, None)], 8.2, CINZA)


DIAGRAMAS = {
    "fluxo": (desenhar_fluxo, 88.0, 1.0),
    "secao": (desenhar_secao, 170.0, 0.82),
    "energia": (desenhar_energia, 185.0, 0.78),
    "bissecao": (desenhar_bissecao, 185.0, 0.74),
}


# --------------------------------------------------------------------------
# Conteúdo
# --------------------------------------------------------------------------

CONTEUDO = [
    ("secao_aberta", "Para quem nunca estudou o assunto"),

    ("p", "A água em um canal aberto ganha energia quando o terreno desce, "
          "perde energia no atrito com as paredes e ajusta a própria altura "
          "até que as duas coisas se equilibrem. Todo o cálculo decorre desse "
          "acerto."),

    ("p", "A apostila segue a ordem usual de ensino: geometria, declividade, "
          "atrito, regime e remanso. Um mesmo canal é usado nos exemplos. O "
          "programa HidroBR reúne essas etapas e exporta o resultado em laudo, "
          "como o exemplo disponível em documentacao/laudo-exemplo.pdf."),

    ("caixa", "frase", "Em uma frase",
     ["A geometria diz quanta água cabe, a declividade diz quanta energia "
      "existe, e a rugosidade diz quanta energia é perdida."]),

    ("diagrama", "fluxo", "Percurso de um cálculo no HidroBR. A incógnita "
                 "escolhida define o caminho.", "fluxo"),

    # ------------------------------------------------------------------
    ("secao", "A água em conduto livre"),

    ("sub", "O que é um conduto livre"),

    ("p", "Em um conduto livre, a água escoa com uma superfície em contato "
          "com o ar, sob pressão atmosférica. O movimento é mantido pela "
          "componente do peso na direção da declividade. Canais de irrigação, "
          "galerias pluviais e redes de esgoto funcionam assim."),

    ("fig", "canal_concreto.jpg", 0.78,
     "Canal de irrigação revestido em concreto, com a superfície livre "
     "visível.",
     "Vraj Acharya, WELL Labs, Wikimedia Commons, CC BY-SA 4.0.", "concreto"),

    ("p", "Nem todo canal é revestido. A @fig:grama mostra um canal de grama, "
          "usado para conduzir água de chuva em área agrícola. A forma é a "
          "mesma, e a diferença está na rugosidade das paredes, muito maior "
          "que no concreto."),

    ("fig", "canal_grama.jpg", 0.58,
     "Canal de grama em área agrícola, com traçado sinuoso.",
     "C. Rahm, USDA Natural Resources Conservation Service, domínio público.",
     "grama"),

    ("sub", "Vazão e declividade"),

    ("p", "A vazão Q informa o volume que passa por segundo, em metros "
          "cúbicos por segundo. A declividade I informa quanto o fundo cai "
          "por metro de percurso. Com a geometria, a rugosidade e essas duas "
          "grandezas, a altura da água pode ser calculada."),

    ("caixa", "frase", "Em uma frase",
     ["Conduto livre é todo escoamento com superfície livre. Dentro de um "
      "tubo, o regime continua livre enquanto a água não ocupa a seção "
      "inteira."]),

    # ------------------------------------------------------------------
    ("secao", "A geometria da seção"),

    ("sub", "As cinco medidas"),

    ("p", "O corte perpendicular ao movimento define cinco medidas. O tirante "
          "y é a altura da água. A área molhada A é a parte ocupada pela "
          "água. O perímetro molhado P é o trecho de parede em contato com a "
          "água. A largura do topo B é a distância entre as margens na "
          "superfície. O talude z é a inclinação lateral, em metros "
          "horizontais por metro vertical."),

    ("diagrama", "secao", "Seção trapezoidal. O tirante delimita a área "
                 "molhada, e o perímetro molhado é a parte da parede em "
                 "contato com a água.", "secao"),

    ("p", "A razão entre área e perímetro define o raio hidráulico. Uma seção "
          "com muita área e pouco perímetro conduz mais água com menos "
          "atrito."),

    ("formula", "R_h = \\frac{A}{P}"),

    ("sub", "Fórmulas do trapézio"),

    ("p", "Para o trapézio da @fig:secao, valem as três relações a seguir."),

    ("formula", "A = (b + zy)\\,y"),
    ("formula", "P = b + 2y\\sqrt{1 + z^2}"),
    ("formula", "B = b + 2zy"),

    ("p", "As demais seções usam fórmulas próprias. A retangular tem z igual "
          "a zero, e a triangular tem b igual a zero. As seções fechadas usam "
          "ângulos e arcos, e a sarjeta e a parabólica usam curvas."),

    ("sub", "Exemplo"),

    ("caixa", "exemplo", "Exemplo resolvido",
     ["Canal trapezoidal de concreto com b = 2,0 m, z = 1,5, y = 0,8 m, "
      "I = 0,001 e n = 0,013.",
      "A = (2,0 + 1,5 × 0,8) × 0,8 = 2,56 m^{2}.",
      "P = 2,0 + 2 × 0,8 × (1 + 1,5^{2})^{1/2} = 4,88 m.",
      "R_{h} = 2,56 / 4,88 = 0,524 m e B = 2,0 + 2 × 1,5 × 0,8 = 4,40 m."]),

    # ------------------------------------------------------------------
    ("secao", "Declividade e energia"),

    ("sub", "Declividade"),

    ("p", "Em um trecho de comprimento L, com desnível h, a declividade é a "
          "razão entre os dois. O valor 0,001 corresponde a uma queda de 1 "
          "metro em 1.000 metros, suficiente para sustentar o movimento em "
          "canais longos."),

    ("formula", "I = \\frac{h}{L}"),

    ("sub", "Energia específica"),

    ("p", "A energia em uma seção tem duas parcelas: a posição da água, "
          "medida pelo tirante, e a energia de velocidade, em que g é a "
          "aceleração da gravidade, igual a 9,81 m/s^{2}."),

    ("formula", "E = y + \\frac{v^2}{2g}"),

    ("p", "Para uma vazão fixa, a curva de energia tem um mínimo, no tirante "
          "crítico. À esquerda dele o escoamento é supercrítico, e à direita "
          "é subcrítico."),

    ("diagrama", "energia", "Energia específica para uma vazão constante. O "
                 "mínimo ocorre no tirante crítico.", "energia"),

    ("p", "No escoamento uniforme, a perda iguala a queda do fundo e o tirante "
          "não muda. No escoamento gradualmente variado, o tirante varia de "
          "uma seção para outra, e o cálculo de remanso se torna necessário."),

    # ------------------------------------------------------------------
    ("secao", "A resistência das paredes"),

    ("p", "Quatro formulações são usadas, todas com vazão, área, raio "
          "hidráulico, declividade e um coeficiente de rugosidade."),

    ("tabela", "Formulações de resistência usadas pelo HidroBR.",
     ["Método", "Coeficiente", "Equação da vazão"],
     [["Manning", "n", "Q = \\frac{1}{n}\\,A\\,R_h^{2/3}\\sqrt{I}"],
      ["Bazin", "gama", "Q = A\\,C\\,\\sqrt{R_h I}"],
      ["Chézy", "C", "Q = A\\,C\\,\\sqrt{R_h I}"],
      ["Kazemipour", "n e psi", "Q = \\frac{1}{n}\\,A\\,(R_h/psi)^{2/3}\\sqrt{I}"]],
     [0.17, 0.17, 0.66], "formulacoes", [False, False, True]),

    ("p", "No método de Bazin, o coeficiente C depende do raio hidráulico e "
          "do coeficiente gama,"),

    ("formula", "C = \\frac{87}{1 + \\mathrm{gama}/\\sqrt{R_h}}"),

    ("p", "O coeficiente de Manning é o mais usado no Brasil, com valores de "
          "0,012 a 0,014 para concreto novo e de 0,022 a 0,030 para terra. "
          "Bazin usa escala próxima de 0,16 para concreto, e Chézy, de 50 a "
          "70. O programa converte os coeficientes e mostra o equivalente."),

    ("caixa", "exemplo", "Exemplo resolvido, continuação",
     ["v = (1/0,013) × 0,524^{2/3} × 0,001^{1/2} = 1,58 m/s, e "
      "Q = 1,58 × 2,56 = 4,05 m^{3}/s.",
      "O mesmo canal em terra, com n = 0,025, conduziria apenas "
      "2,10 m^{3}/s. A rugosidade muda o resultado, e a geometria permanece."]),

    # ------------------------------------------------------------------
    ("secao", "O regime do escoamento"),

    ("sub", "Número de Froude"),

    ("p", "O número de Froude compara a velocidade com a celeridade de uma "
          "onda superficial, e D é a profundidade hidráulica, igual à área "
          "dividida pela largura do topo."),

    ("formula", "Fr = \\frac{v}{\\sqrt{gD}} \\qquad D = \\frac{A}{B}"),

    ("p", "Abaixo de 1, o escoamento é subcrítico e o controle está a jusante. "
          "Acima de 1, é supercrítico e o controle está a montante. Perto de "
          "1, o regime é crítico e instável."),

    ("tabela", "Faixas de regime adotadas pelo programa.",
     ["Regime", "Faixa", "Comportamento"],
     [["Subcrítico", "Fr menor que 0,95", "o nível a jusante controla o escoamento"],
      ["Crítico", "Fr entre 0,95 e 1,05", "instável, com ondas na superfície"],
      ["Supercrítico", "Fr maior que 1,05", "o nível a montante controla o escoamento"]],
     [0.20, 0.24, 0.56], "regimes"),

    ("sub", "Ressalto hidráulico"),

    ("p", "A passagem de supercrítico para subcrítico produz um ressalto, com "
          "perda de velocidade, ganho de altura e dissipação de energia em "
          "turbulência. Um ressalto mal posicionado pode erodir o canal."),

    ("fig", "ressalto.jpg", 0.60,
     "Ressalto hidráulico em curso de água.",
     "aokomoriuta, Wikimedia Commons, CC BY-SA 3.0.", "ressalto"),

    # ------------------------------------------------------------------
    ("secao", "Capacidade e seções fechadas"),

    ("sub", "Borda livre e capacidade"),

    ("p", "A borda livre é a folga entre a superfície da água e o topo da "
          "parede. Ela absorve oscilações e aumento de vazão, e é exigida "
          "pelas normas."),

    ("p", "Em tubos, a vazão máxima não ocorre com a seção cheia. Perto de 94 "
          "por cento do diâmetro, o perímetro cresce mais que a área, e a "
          "vazão começa a cair."),

    ("caixa", "atencao", "Atenção",
     ["Em um tubo de 1,0 m de diâmetro, com n = 0,013 e I = 0,001, a vazão "
      "máxima é 0,816 m^{3}/s, com tirante de 0,94 m. Com o tubo cheio, a "
      "vazão cai para 0,758 m^{3}/s."]),

    ("sub", "Seções fechadas"),

    ("p", "As seções fechadas do programa são a circular, a ferradura e o "
          "ovoide. A ferradura é usada em galerias, e o ovoide, em redes de "
          "esgoto, porque mantém velocidade adequada com vazões pequenas."),

    ("fig", "tubo.jpg", 0.50,
     "Interior de tubo circular de grande diâmetro.",
     "Tomascastelazo, Wikimedia Commons, CC BY-SA 4.0.", "tubo"),

    ("p", "Quando a vazão pedida supera a capacidade, não existe tirante que a "
          "reproduza. Desde a versão 2.9.6, o programa recusa o cálculo e "
          "informa o motivo."),

    # ------------------------------------------------------------------
    ("secao", "Remanso"),

    ("p", "Uma barragem, um bueiro ou uma curva estreita eleva o nível a "
          "montante. Esse efeito é o remanso, e o cálculo divide o canal em "
          "trechos curtos."),

    ("p", "Em cada trecho, a energia de montante iguala a de jusante mais a "
          "perda por atrito. Como o tirante aparece dos dois lados, a equação "
          "é resolvida por iteração. O perfil resultante indica até onde a "
          "água sobe e se a borda livre continua suficiente."),

    ("fig", "canal_encosta.jpg", 0.56,
     "Canal de drenagem em encosta, com degraus que acompanham a "
     "declividade.",
     "Tombus20032000, Wikimedia Commons, CC BY-SA 4.0.", "encosta"),

    # ------------------------------------------------------------------
    ("secao", "Como o programa resolve"),

    ("p", "Quando a incógnita é vazão, velocidade, declividade ou coeficiente, "
          "a solução é algébrica. Quando é tirante, base ou diâmetro, a "
          "solução exige busca de raiz."),

    ("p", "A função de busca é a diferença entre a vazão calculada e a vazão "
          "pedida. A raiz zera essa diferença, e o intervalo é reduzido por "
          "bisseção até o limite da precisão dupla."),

    ("diagrama", "bissecao", "Busca de raiz por bisseção. O intervalo entre a "
                 "e b é reduzido até conter o tirante que reproduz a vazão "
                 "pedida.", "bissecao"),

    ("caixa", "exemplo", "Exemplo resolvido, conclusão",
     ["Pedida a vazão de 4,05 m^{3}/s no canal trapezoidal do início, o "
      "programa devolve y = 0,800 m.",
      "A conferência refaz a conta e obtém 4,05 m^{3}/s, com diferença "
      "inferior a 2 × 10^{-10}."]),

    # ------------------------------------------------------------------
    ("secao", "Cálculo numérico, derivada e integral"),

    ("p", "As contas do HidroBR combinam três ideias do cálculo. Elas aparecem "
          "em pontos distintos do programa e explicam por que alguns "
          "resultados exigem iteração."),

    ("sub", "Busca de raiz"),

    ("p", "Em seções com arcos, o tirante não pode ser isolado, e a inversão "
          "exige método numérico. A bisseção dispensa derivada e chute "
          "inicial, e o pico de vazão em seção fechada é localizado por busca "
          "ternária. O custo por solução ficou em 0,12 ms na versão 2.9.6, "
          "contra 0,66 ms na anterior."),

    ("sub", "Derivada"),

    ("p", "A declividade é a derivada da cota em relação ao comprimento, e a "
          "velocidade é a derivada da posição no tempo. A energia específica "
          "derivada em relação ao tirante se anula no regime crítico. Em "
          "seção fechada, a derivada da vazão muda de sinal perto de 94 por "
          "cento do diâmetro, e por isso o pico é localizado antes da "
          "bisseção."),

    ("sub", "Integral"),

    ("p", "A área molhada é a integral da largura ao longo do tirante, a "
          "vazão é a integral do perfil de velocidade, e a perda de energia é "
          "a integral do atrito no comprimento. O programa usa as fórmulas "
          "fechadas das oito seções e integra o remanso por trechos."),

    ("tabela", "Onde cada recurso aparece no programa.",
     ["Recurso", "Uso no programa"],
     [["Busca de raiz", "tirante, base e diâmetro a partir da vazão"],
      ["Busca ternária", "pico de vazão em seções fechadas"],
      ["Derivada", "declividade, velocidade e condição de mínimo"],
      ["Integral", "área molhada, vazão e perda de energia"],
      ["Iteração por trechos", "perfil de remanso"]],
     [0.32, 0.68], "calculo"),

    # ------------------------------------------------------------------
    ("secao", "Normas e alertas"),

    ("p", "O resultado é comparado com a NBR 9649, a NBR 10844 e o Manual de "
          "Hidráulica de Azevedo Netto. Os alertas cobrem velocidade baixa, "
          "velocidade alta, tirante acima da borda livre e preenchimento "
          "inadequado em seção fechada."),

    ("p", "Cada alerta vem com o motivo e a referência que o sustenta. O laudo "
          "pode ser exportado em PDF, e o critério aplicado fica visível."),

    # ------------------------------------------------------------------
    ("secao", "Resumo"),

    ("p", "O cálculo de um conduto livre combina geometria, declividade, "
          "resistência e regime. O HidroBR reúne essas etapas em uma janela, "
          "confere o resultado contra normas, desenha o perfil e exporta o "
          "laudo."),

    ("tabela", "Perguntas do projeto e grandezas que respondem.",
     ["Pergunta", "Grandeza que responde"],
     [["Quanta água cabe na seção", "área molhada e raio hidráulico"],
      ["Quanta energia existe", "declividade"],
      ["Quanta energia é perdida", "coeficiente de rugosidade"],
      ["Onde está o controle", "número de Froude"],
      ["Como o nível varia no percurso", "cálculo de remanso"]],
     [0.46, 0.54], "resumo"),

    ("referencias", [
        "ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. **NBR 9649**: projeto de "
        "redes coletoras de esgoto sanitário. Rio de Janeiro: ABNT, 1986.",
        "ASSOCIAÇÃO BRASILEIRA DE NORMAS TÉCNICAS. **NBR 10844**: instalações "
        "prediais de águas pluviais. Rio de Janeiro: ABNT, 1989.",
        "AZEVEDO NETTO, J. M. de. **Manual de hidráulica**. 8. ed. São Paulo: "
        "Edgard Blücher, 1998.",
        "BURDEN, R. L., FAIRES, J. D. **Numerical analysis**. 9. ed. Boston: "
        "Cengage Learning, 2011.",
        "CHOW, V. T. **Open-channel hydraulics**. New York: McGraw-Hill, 1959.",
        "PORTO, R. M. **Hidráulica básica**. 4. ed. São Carlos: EESC-USP, 2006.",
    ]),

    ("creditos", [
        "Açude na capa: Christian Ferrer, Orb River weir, Roquebrun, Wikimedia "
        "Commons, CC BY 4.0.",
        "Canal de irrigação: Vraj Acharya, WELL Labs, Narayanpur Right Bank "
        "Canal, Karnataka, Wikimedia Commons, CC BY-SA 4.0.",
        "Canal de grama: C. Rahm, Grassed waterway, Missouri, USDA Natural "
        "Resources Conservation Service, domínio público.",
        "Ressalto hidráulico: aokomoriuta, Hydraulic jump on Naramatagawa "
        "River, Wikimedia Commons, CC BY-SA 3.0.",
        "Tubo circular: Tomascastelazo, Inside 118 inch HDPE pipe, Wikimedia "
        "Commons, CC BY-SA 4.0.",
        "Canal de drenagem em encosta: Tombus20032000, Mong Tung Hang "
        "Trapezoidal Drainage Channel 2024, Wikimedia Commons, CC BY-SA 4.0.",
        "Marca institucional: Universidade Federal Rural do Semi-Árido.",
    ]),
]


def numerar(conteudo):
    figuras = {}
    tabelas = {}
    proxima_figura = 0
    proxima_tabela = 0
    for item in conteudo:
        if item[0] in ("fig", "diagrama"):
            proxima_figura += 1
            figuras[item[-1]] = proxima_figura
        elif item[0] == "tabela":
            proxima_tabela += 1
            tabelas[item[5]] = proxima_tabela
    return figuras, tabelas


class Revista:
    def __init__(self, documento, figuras, tabelas):
        self.d = documento
        self.y = TOPO
        self.figuras = figuras
        self.tabelas = tabelas
        self.secao_atual = 0
        self.subsecao_atual = 0
        self.pendente = None

    # -- infraestrutura ---------------------------------------------------
    def pagina(self, capa=False):
        self.d.nova_pagina()
        if not capa:
            self.cabecalho()
            self.y = TOPO
            if getattr(self, "pendente", None):
                item = self.pendente
                self.pendente = None
                self.bloco(item)

    def cabecalho(self):
        d = self.d
        registro = d.registrar_imagem("logo", os.path.join(AQUI, "img",
                                                           "logo_ufersa.jpg"))
        largura = 17.0 * registro[2] / registro[3]
        d.imagem("logo", ESQ, 26.0, largura, 17.0)
        titulo = "CONCEITOS DE HIDRÁULICA DE CONDUTOS LIVRES"
        medida = largura_texto(titulo, "H", False, 7.0) + 0.6 * len(titulo)
        d.texto(DIR - medida, 38.0, [(titulo, False, None)], 7.0, CINZA,
                familia="H", espacamento=0.6)
        d.linha(ESQ, 54.0, DIR, 54.0, LINHA, 0.8)
        d.linha(ESQ, 792.0, DIR, 792.0, LINHA, 0.8)
        d.texto(ESQ, 804.0, [("HIDROBR · UFERSA", False, None)], 7.0, CINZA,
                familia="H", espacamento=0.5)
        numero = str(d.numero)
        medida_numero = largura_texto(numero, "H", True, 9.0)
        d.texto(DIR - medida_numero, 804.0, [(numero, True, None)], 9.0, AZUL,
                familia="H")

    def garantir(self, altura):
        if self.y + altura > LIMITE:
            self.pagina()

    def paragrafo(self, texto, tamanho=11.0, cor=TEXTO, espaco=7.0,
                  familia="T", recuo=0.0, entrelinha=1.44, justificar=True):
        linhas = quebrar(texto, LARGURA_TEXTO - recuo, tamanho, familia)
        indice = 0
        while indice < len(linhas):
            por_pagina = int((LIMITE - self.y) // (tamanho * entrelinha))
            if por_pagina < 1:
                self.pagina()
                continue
            restantes = len(linhas) - indice
            if por_pagina >= restantes:
                bloco = linhas[indice:]
            else:
                corte = por_pagina
                if corte == 1:
                    self.pagina()
                    continue
                if restantes - corte == 1:
                    corte = max(2, corte - 1)
                bloco = linhas[indice:indice + corte]
            for posicao, linha in enumerate(bloco):
                ultima = (indice + posicao) == len(linhas) - 1
                adicional = 0.0
                if justificar and not ultima:
                    medida = sum(largura_fragmento(item, tamanho, familia)
                                 for item in linha)
                    espacos = sum(1 for item in linha if item[0].isspace())
                    if espacos and medida < LARGURA_TEXTO - recuo:
                        adicional = (LARGURA_TEXTO - recuo - medida) / espacos
                self.d.texto(ESQ + recuo, self.y + tamanho, linha, tamanho, cor,
                             familia=familia, espaco_palavra=adicional)
                self.y += tamanho * entrelinha
            indice += len(bloco)
            if indice < len(linhas):
                self.pagina()
        self.y += espaco

    def secao(self, titulo):
        self.secao_atual += 1
        self.subsecao_atual = 0
        self.garantir(78)
        d = self.d
        numero = "%d." % self.secao_atual
        d.texto(ESQ, self.y + 13, [(numero, True, None)], 13.5, AZUL,
                familia="H")
        x = ESQ + largura_texto(numero, "H", True, 13.5) + 8
        d.texto(x, self.y + 13, [(titulo.upper(), True, None)], 13.5, AZUL,
                familia="H", espacamento=0.3)
        self.y += 21
        d.linha(ESQ, self.y, DIR, self.y, "B9CBE3", 1.0)
        self.y += 13

    def subsecao(self, titulo):
        self.subsecao_atual += 1
        self.garantir(62)
        d = self.d
        numero = "%d.%d" % (self.secao_atual, self.subsecao_atual)
        d.texto(ESQ, self.y + 10.5, [(numero, True, None)], 11.5, AZUL,
                familia="H")
        x = ESQ + largura_texto(numero, "H", True, 11.5) + 6
        d.texto(x, self.y + 10.5, [(titulo, True, None)], 11.5, "233240",
                familia="H")
        self.y += 21

    def titulo_aberto(self, titulo):
        self.garantir(70)
        self.d.texto(ESQ, self.y + 15, [(titulo, True, None)], 15.0, AZUL,
                     familia="H")
        self.y += 30.0

    def formula(self, texto):
        caixa = compor_matematica(analisar_matematica(texto), 13.5)
        self.garantir(caixa.subida + caixa.descida + 16)
        x = ESQ + (LARGURA_TEXTO - caixa.largura) / 2
        base = self.y + caixa.subida + 3
        self.d.matematica(caixa, x, base, AZUL)
        self.y = base + caixa.descida + 9

    def caixa(self, tipo, titulo, blocos):
        fundos = {"frase": (AZUL_CLARO, AZUL), "exemplo": (VERDE_CLARO, VERDE),
                  "atencao": (AMBAR_CLARO, AMBAR)}
        fundo, barra = fundos[tipo]
        tamanho = 9.7
        pad = 13.0
        largura = LARGURA_TEXTO - 2 * pad - 3
        preparados = [quebrar(bloco, largura, tamanho, "T") for bloco in blocos]
        total_linhas = sum(len(bloco) for bloco in preparados)
        altura = 10.0 + 14.0 + total_linhas * tamanho * 1.44 + \
            (len(blocos) - 1) * 4.0 + 8.0
        self.garantir(altura + 10)
        d = self.d
        d.retangulo(ESQ, self.y, LARGURA_TEXTO, altura, fundo=fundo)
        d.retangulo(ESQ, self.y, 3.2, altura, fundo=barra)
        yy = self.y + 10.0
        d.texto(ESQ + pad + 3, yy + 6.4, [(titulo.upper(), True, None)], 7.3,
                CINZA, familia="H", espacamento=1.0)
        yy += 14.0
        for indice, bloco in enumerate(preparados):
            for linha in bloco:
                d.texto(ESQ + pad + 3, yy + tamanho, linha, tamanho, TEXTO,
                        familia="T")
                yy += tamanho * 1.44
            if indice < len(preparados) - 1:
                yy += 4.0
        self.y += altura + 12.0

    def legenda(self, prefixo, numero, texto, largura):
        marca = "%s %d." % (prefixo, numero)
        itens = [(marca, True, None), (" ", False, None)] + fragmentos(texto)
        linhas = quebrar(itens, largura, 9.0, "T")
        for indice, linha in enumerate(linhas):
            x = ESQ
            for posicao, item in enumerate(linha):
                cor = AZUL if (indice == 0 and posicao == 0) else CINZA
                self.d.texto(x, self.y + 9.0, [item], 9.0, cor, familia="T")
                x += largura_fragmento(item, 9.0, "T")
            self.y += 12.0

    def figura(self, arquivo, fracao, legenda, fonte, rotulo):
        caminho = os.path.join(AQUI, "img", arquivo)
        registro = self.d.registrar_imagem(arquivo, caminho)
        largura = LARGURA_TEXTO * fracao
        altura = largura * registro[3] / registro[2]
        if altura > 240:
            largura *= 240.0 / altura
            altura = 240.0
        linhas_legenda = quebrar(legenda, LARGURA_TEXTO, 9.0, "T")
        linhas_fonte = quebrar("Fonte: " + fonte, LARGURA_TEXTO, 8.0, "T")
        total = altura + 8 + (len(linhas_legenda) + len(linhas_fonte)) * 11.0 + 14
        self.garantir(total)
        x = ESQ + (LARGURA_TEXTO - largura) / 2
        self.d.imagem(arquivo, x, self.y, largura, altura)
        self.y += altura + 7
        self.legenda("Figura", self.figuras[rotulo], legenda, LARGURA_TEXTO)
        for linha in linhas_fonte:
            self.d.texto(ESQ, self.y + 8, linha, 8.0, CINZA, familia="H")
            self.y += 10.5
        self.y += 12

    def tabela(self, legenda, cabecalho, linhas, pesos, rotulo,
               matematicas=None):
        d = self.d
        largura_total = LARGURA_TEXTO
        soma = sum(pesos)
        larguras = [largura_total * peso / soma for peso in pesos]
        linhas_cabecalho = [quebrar(celula, largura - 14, 8.3, "H")
                            for celula, largura in zip(cabecalho, larguras)]
        altura_cabecalho = max(len(l) for l in linhas_cabecalho) * 10.4 + 11
        preparadas = []
        for linha in linhas:
            celulas = []
            altura_linha = 0.0
            for indice, (celula, largura) in enumerate(zip(linha, larguras)):
                if matematicas and matematicas[indice]:
                    tamanho = 9.4
                    caixa = compor_matematica(analisar_matematica(celula),
                                              tamanho)
                    while caixa.largura > largura - 18 and tamanho > 7.4:
                        tamanho -= 0.2
                        caixa = compor_matematica(analisar_matematica(celula),
                                                  tamanho)
                    celulas.append(("mat", caixa))
                    altura_linha = max(altura_linha,
                                       caixa.subida + caixa.descida + 11)
                else:
                    linhas_texto = quebrar(celula, largura - 18, 8.3, "H")
                    celulas.append(("txt", linhas_texto))
                    altura_linha = max(altura_linha,
                                       len(linhas_texto) * 11 + 8)
            preparadas.append((celulas, altura_linha))
        altura = altura_cabecalho + sum(item[1] for item in preparadas) + 4
        linhas_legenda = quebrar(legenda, LARGURA_TEXTO, 9.0, "T")
        self.garantir(altura + len(linhas_legenda) * 12 + 24)
        self.legenda("Tabela", self.tabelas[rotulo], legenda, LARGURA_TEXTO)
        self.y += 4

        d.retangulo(ESQ, self.y, largura_total, altura_cabecalho, fundo=AZUL)
        x = ESQ
        for indice, celulas in enumerate(linhas_cabecalho):
            deslocamento = (altura_cabecalho - len(celulas) * 10.4) / 2 + 7.5
            for numero_linha, linha in enumerate(celulas):
                d.texto(x + 7, self.y + deslocamento + numero_linha * 10.4,
                        linha, 8.3, "FFFFFF", familia="H")
            x += larguras[indice]
        y = self.y + altura_cabecalho
        for indice, (celulas, altura_linha) in enumerate(preparadas):
            if indice % 2 == 1:
                d.retangulo(ESQ, y, largura_total, altura_linha,
                            fundo=FUNDO_SUAVE)
            x = ESQ
            for coluna, (tipo_celula, conteudo) in enumerate(celulas):
                if tipo_celula == "mat":
                    base = y + (altura_linha - conteudo.subida -
                                conteudo.descida) / 2 + conteudo.subida
                    d.matematica(conteudo, x + 9, base, TEXTO)
                else:
                    for numero_linha, texto_linha in enumerate(conteudo):
                        d.texto(x + 7, y + 5 + 11.0 * 0.8 + numero_linha * 11.0,
                                texto_linha, 8.3, TEXTO, familia="H")
                x += larguras[coluna]
            d.linha(ESQ, y + altura_linha, DIR, y + altura_linha, LINHA, 0.5)
            y += altura_linha
        d.linha(ESQ, y, DIR, y, AZUL, 0.9)
        self.y = y + 16

    def diagrama(self, ident, legenda, rotulo):
        desenhista, altura, fracao = DIAGRAMAS[ident]
        largura = LARGURA_TEXTO * fracao
        linhas_legenda = quebrar(legenda, LARGURA_TEXTO, 9.0, "T")
        total = altura + len(linhas_legenda) * 12 + 24
        self.garantir(total)
        x = ESQ + (LARGURA_TEXTO - largura) / 2
        desenhista(self.d, x, self.y, largura, altura)
        self.y += altura + 2
        self.legenda("Figura", self.figuras[rotulo], legenda, LARGURA_TEXTO)
        self.y += 14

    def referencias(self, itens):
        self.garantir(60)
        self.d.texto(ESQ, self.y + 13, [("Referências", True, None)], 12.0,
                     AZUL, familia="H")
        self.y += 24
        for item in itens:
            linhas = quebrar(item, LARGURA_TEXTO - 16, 9.2, "T")
            self.garantir(len(linhas) * 13 + 8)
            for indice, linha in enumerate(linhas):
                self.d.texto(ESQ + (16 if indice else 0), self.y + 9, linha,
                             9.2, TEXTO, familia="T")
                self.y += 12.6
            self.y += 4

    def bloco(self, item):
        tipo = item[0]
        if tipo == "secao_aberta":
            self.titulo_aberto(item[1])
        elif tipo == "secao":
            self.secao(item[1])
        elif tipo == "sub":
            self.subsecao(item[1])
        elif tipo == "p":
            texto = ROTULO_FIG.sub(
                lambda achado: "Figura %d" % self.figuras[achado.group(1)],
                item[1])
            self.paragrafo(texto)
        elif tipo == "formula":
            self.formula(item[1])
        elif tipo == "caixa":
            self.caixa(item[1], item[2], item[3])
        elif tipo == "fig":
            self.figura(item[1], item[2], item[3], item[4], item[5])
        elif tipo == "diagrama":
            self.diagrama(item[1], item[2], item[3])
        elif tipo == "tabela":
            self.tabela(item[1], item[2], item[3], item[4], item[5],
                        item[6] if len(item) > 6 else None)
        elif tipo == "referencias":
            self.referencias(item[1])
        elif tipo == "creditos":
            self.creditos(item[1])
        else:
            raise ValueError("Tipo desconhecido: %r" % (tipo,))

    def cabe(self, item):
        tipo = item[0]
        if tipo == "fig":
            caminho = os.path.join(AQUI, "img", item[1])
            registro = self.d.registrar_imagem(item[1], caminho)
            largura = LARGURA_TEXTO * item[2]
            altura = min(largura * registro[3] / registro[2], 240.0)
            linhas = len(quebrar(item[3], LARGURA_TEXTO, 9.0, "T"))
            fontes = len(quebrar("Fonte: " + item[4], LARGURA_TEXTO, 8.0, "T"))
            total = altura + 8 + (linhas + fontes) * 11.0 + 14
        elif tipo == "diagrama":
            total = DIAGRAMAS[item[1]][1] + 2 + \
                len(quebrar(item[2], LARGURA_TEXTO, 9.0, "T")) * 12 + 14
        elif tipo == "tabela":
            total = 50 + len(item[3]) * 28 + \
                len(quebrar(item[1], LARGURA_TEXTO, 9.0, "T")) * 12
        else:
            return True
        return self.y + total <= LIMITE

    def creditos(self, itens):
        self.garantir(70)
        self.d.texto(ESQ, self.y + 12, [("Créditos das imagens", True, None)],
                     10.5, CINZA, familia="H")
        self.y += 20
        for item in itens:
            linhas = quebrar(item, LARGURA_TEXTO, 7.8, "T")
            self.garantir(len(linhas) * 10.5 + 4)
            for linha in linhas:
                self.d.texto(ESQ, self.y + 7.5, linha, 7.8, CINZA, familia="T")
                self.y += 10.2
            self.y += 2.5


def capa(documento):
    d = documento
    d.nova_pagina()
    registro = d.registrar_imagem("logo", os.path.join(AQUI, "img",
                                                       "logo_ufersa.jpg"))
    largura_logo = 250.0
    altura_logo = largura_logo * registro[3] / registro[2]
    d.imagem("logo", (LARGURA - largura_logo) / 2, 58, largura_logo, altura_logo)

    d.retangulo(ESQ, 168, LARGURA_TEXTO, 2.5, fundo=AZUL)
    medida = largura_texto("Água em canais abertos", "H", True, 30.0)
    d.texto((LARGURA - medida) / 2, 228,
            [("Água em canais abertos", True, None)], 30.0, AZUL, familia="H")

    medida = largura_texto("Conceitos de hidráulica de condutos livres", "H",
                           False, 14.5)
    d.texto((LARGURA - medida) / 2, 258,
            [("Conceitos de hidráulica de condutos livres", False, None)], 14.5,
            CINZA, familia="H")
    d.retangulo(ESQ, 282, LARGURA_TEXTO, 0.9, fundo=AZUL)
    medida = largura_texto("Apostila de apoio ao programa HidroBR", "T", False,
                           12.5)
    d.texto((LARGURA - medida) / 2, 308,
            [("Apostila de apoio ao programa HidroBR", False, None)], 12.5,
            TEXTO, familia="T")

    registro = d.registrar_imagem("capa", os.path.join(AQUI, "img", "capa.jpg"))
    largura = LARGURA_TEXTO
    altura = largura * registro[3] / registro[2]
    d.imagem("capa", ESQ, 340, largura, altura)
    d.texto(ESQ, 340 + altura + 14,
            [("Açude em rio, com a lâmina vertente sobre a soleira.",
              False, None)], 8.4, CINZA, familia="T")
    d.texto(ESQ, 340 + altura + 26,
            [("Fonte: Christian Ferrer, Wikimedia Commons, CC BY 4.0.",
              False, None)], 7.8, CINZA, familia="H")

    base = 748
    for indice, linha in enumerate([
            "Universidade Federal Rural do Semi-Árido",
            "Campus Angicos", str(datetime.date.today().year)]):
        medida = largura_texto(linha, "H", indice == 0, 10.0)
        d.texto((LARGURA - medida) / 2, base + indice * 15, [(linha,
                indice == 0, None)], 10.0, CINZA, familia="H")


def montar():
    figuras, tabelas = numerar(CONTEUDO)
    documento = Documento()
    revista = Revista(documento, figuras, tabelas)
    capa(documento)
    revista.pagina()

    for item in CONTEUDO:
        tipo = item[0]
        if tipo == "fig":
            if revista.pendente:
                revista.pagina()
            if revista.cabe(item):
                revista.bloco(item)
            else:
                revista.pendente = item
            continue
        if tipo in ("diagrama", "tabela"):
            if revista.pendente:
                revista.pagina()
            if not revista.cabe(item):
                revista.pagina()
            revista.bloco(item)
            continue
        if revista.pendente and tipo != "p":
            revista.pagina()
        revista.bloco(item)
    if revista.pendente:
        revista.pagina()

    return documento.salvar(SAIDA)


if __name__ == "__main__":
    caminho = montar()
    print("PDF gerado em %s" % caminho)
    print("%.1f KB" % (os.path.getsize(caminho) / 1024.0))
