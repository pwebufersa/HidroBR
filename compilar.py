# -*- coding: utf-8 -*-
# =====================================================================
# HidrON - compilar.py
# Gera executavel\HidrON.exe reaproveitando ambiente e análise do PyInstaller
# guardados em .build, na raiz do projeto. Da segunda compilação em
# diante apenas os módulos alterados são reanalisados, o que reduz o
# tempo total. A pasta .build fica fora do controle de versão.
#
# As dependências vêm de requirements.txt. A instalação tenta primeiro
# o cache local do uv, com --offline, e recorre à rede apenas quando o
# cache não tem o pacote resolvido.
# =====================================================================

import os
import subprocess
import sys
import time

RAIZ = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(RAIZ, ".build")
AMBIENTE = os.path.join(CACHE, "venv312")
TRABALHO = os.path.join(CACHE, "pyinstaller")
PYTHON = os.path.join(AMBIENTE, "Scripts", "python.exe")
REQUISITOS = os.path.join(RAIZ, "requirements.txt")
SAIDA = os.path.join(RAIZ, "executavel")

VERSAO = "2.9.8"
NOME = "HidrON_v" + VERSAO

# Módulos que jamais são carregados pelo HidrON. A exclusão encurta a análise
# do PyInstaller e reduz o tamanho do executável sem alterar o comportamento.
# unittest fica de fora da lista porque fpdf/sign.py importa unittest.mock.
EXCLUIR = [
    "mpl_toolkits",
    "PyQt5", "PyQt6", "PySide2", "PySide6", "gi", "cairo",
    "test", "pydoc", "doctest", "xmlrpc", "pdb",
]


def rodar(comando, descricao):
    inicio = time.perf_counter()
    if subprocess.run(comando, cwd=RAIZ).returncode != 0:
        sys.exit("Falha em: " + descricao)
    print(f"{descricao}: {time.perf_counter() - inicio:.1f} s")


def instalar(comando):
    inicio = time.perf_counter()
    offline = subprocess.run(comando + ["--offline"], cwd=RAIZ, capture_output=True)
    if offline.returncode == 0:
        print(f"Dependências em cache: {time.perf_counter() - inicio:.1f} s")
        return
    print("Cache incompleto, instalando pela rede...")
    rodar(comando, "Dependências")


def preparar_ambiente():
    os.makedirs(CACHE, exist_ok=True)
    if not os.path.exists(PYTHON):
        print("Criando ambiente Python 3.12 em cache...")
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "uv"], check=True)
        rodar([sys.executable, "-m", "uv", "venv", "--python", "3.12", AMBIENTE], "Ambiente")

    teste = subprocess.run(
        [PYTHON, "-c", "import PyInstaller, numpy, matplotlib, fpdf"],
        capture_output=True,
    )
    if teste.returncode != 0:
        print("Instalando dependências no ambiente em cache...")
        instalar([sys.executable, "-m", "uv", "pip", "install",
                  "--python", PYTHON, "-r", REQUISITOS])


def compilar():
    os.makedirs(TRABALHO, exist_ok=True)
    comando = [PYTHON, "-m", "PyInstaller",
               "--noconfirm", "--onefile", "--windowed", "--optimize", "1",
               "--name", NOME,
               "--add-data", os.path.join(RAIZ, "dados") + ";dados",
               "--workpath", TRABALHO,
               "--specpath", CACHE,
               "--distpath", SAIDA]
    for modulo in EXCLUIR:
        comando += ["--exclude-module", modulo]
    comando.append(os.path.join(RAIZ, "main.py"))
    rodar(comando, "Compilação")


if __name__ == "__main__":
    inicio = time.perf_counter()
    preparar_ambiente()
    compilar()
    print(f"Executável: {os.path.join(SAIDA, NOME + '.exe')}")
    print(f"Tempo total: {time.perf_counter() - inicio:.1f} s")
