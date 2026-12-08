# -*- coding: utf-8 -*-
# =====================================================================
# HidrON - compilar.py
# Gera dist\HidrON.exe reaproveitando ambiente e análise do PyInstaller
# guardados em .build, na raiz do projeto. Da segunda compilação em
# diante apenas os módulos alterados são reanalisados, o que reduz o
# tempo total. A pasta .build fica fora do controle de versão.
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

VERSAO = "2.9.7"
NOME = "HidrON_v" + VERSAO

DEPENDENCIAS = ["numpy", "matplotlib", "fpdf2", "pyinstaller"]


def rodar(comando, descricao):
    inicio = time.perf_counter()
    if subprocess.run(comando, cwd=RAIZ).returncode != 0:
        sys.exit("Falha em: " + descricao)
    print(f"{descricao}: {time.perf_counter() - inicio:.1f} s")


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
        rodar([sys.executable, "-m", "uv", "pip", "install", "--python", PYTHON, *DEPENDENCIAS],
              "Dependências")


def compilar():
    os.makedirs(TRABALHO, exist_ok=True)
    rodar([PYTHON, "-m", "PyInstaller",
           "--noconfirm", "--onefile", "--windowed", "--name", NOME,
           "--add-data", os.path.join(RAIZ, "dados") + ";dados",
           "--workpath", TRABALHO,
           "--specpath", CACHE,
           os.path.join(RAIZ, "main.py")], "Compilação")


if __name__ == "__main__":
    inicio = time.perf_counter()
    preparar_ambiente()
    compilar()
    print(f"Executável: {os.path.join(RAIZ, 'dist', NOME + '.exe')}")
    print(f"Tempo total: {time.perf_counter() - inicio:.1f} s")
