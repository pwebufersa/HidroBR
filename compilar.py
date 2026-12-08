# -*- coding: utf-8 -*-
# =====================================================================
# HidroBR - compilar.py
# Gera executavel\HidroBR_v<versao>.exe reaproveitando o ambiente e a
# análise do PyInstaller guardados em .build, na raiz do projeto.
# A pasta .build é o cache da compilação e não deve ser apagada: com ela,
# apenas os módulos alterados são reanalisados, e uma segunda execução
# sem mudanças termina em segundos.
# =====================================================================

import hashlib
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
MARCA = os.path.join(CACHE, "requisitos.sha256")

VERSAO = "2.9.9"
NOME = "HidroBR_v" + VERSAO
EXE = os.path.join(SAIDA, NOME + ".exe")

# Módulos que jamais são carregados pelo HidroBR. A exclusão encurta a análise
# do PyInstaller e reduz o tamanho do executável sem alterar o comportamento.
# unittest fica de fora da lista porque fpdf/sign.py importa unittest.mock.
EXCLUIR = [
    "mpl_toolkits",
    "matplotlib.tests", "numpy.tests", "numpy.f2py", "numpy.distutils",
    "PIL.ImageQt", "PIL.ImageGrab",
    "PyQt5", "PyQt6", "PySide2", "PySide6", "gi", "cairo",
    "test", "pydoc", "doctest", "xmlrpc", "pdb",
]

# Pastas cujo conteúdo entra no executável e serve de base para saber se o
# binário já está atualizado.
PASTAS = ("calculo", "interface", "normas", "exportacao", "dados")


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


def resumo_requisitos():
    with open(REQUISITOS, "rb") as arquivo:
        return hashlib.sha256(arquivo.read()).hexdigest()


def preparar_ambiente():
    os.makedirs(CACHE, exist_ok=True)
    if not os.path.exists(PYTHON):
        print("Criando ambiente Python 3.12 em cache...")
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "uv"], check=True)
        rodar([sys.executable, "-m", "uv", "venv", "--python", "3.12", AMBIENTE], "Ambiente")

    # A marca evita repetir a verificação de importação a cada compilação.
    resumo = resumo_requisitos()
    if os.path.exists(MARCA):
        with open(MARCA, encoding="utf-8") as arquivo:
            if arquivo.read().strip() == resumo:
                return

    teste = subprocess.run(
        [PYTHON, "-c", "import PyInstaller, numpy, matplotlib, fpdf"],
        capture_output=True,
    )
    if teste.returncode != 0:
        print("Instalando dependências no ambiente em cache...")
        instalar([sys.executable, "-m", "uv", "pip", "install",
                  "--python", PYTHON, "-r", REQUISITOS])

    with open(MARCA, "w", encoding="utf-8") as arquivo:
        arquivo.write(resumo)


def fontes():
    arquivos = [os.path.join(RAIZ, "main.py"),
                os.path.join(RAIZ, "compilar.py"),
                REQUISITOS]
    for pasta in PASTAS:
        for raiz, _, nomes in os.walk(os.path.join(RAIZ, pasta)):
            arquivos += [os.path.join(raiz, n) for n in nomes if not n.endswith(".pyc")]
    return arquivos


def atualizado():
    """Verdadeiro quando o executável é mais novo que todas as fontes."""
    if not os.path.exists(EXE):
        return False
    instante = os.path.getmtime(EXE)
    return all(os.path.getmtime(arquivo) <= instante for arquivo in fontes())


def compilar():
    os.makedirs(TRABALHO, exist_ok=True)
    comando = [PYTHON, "-m", "PyInstaller",
               "--noconfirm", "--onefile", "--windowed", "--optimize", "2",
               "--log-level", "WARN",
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
    if atualizado():
        print(f"Executável já atualizado: {EXE}")
    else:
        compilar()
        print(f"Executável: {EXE}")
    print(f"Tempo total: {time.perf_counter() - inicio:.1f} s")
