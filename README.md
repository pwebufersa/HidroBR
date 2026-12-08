# HidrON

**Sistema especialista em condutos livres: cálculo, verificação e laudo em PDF.**

![compilar](https://github.com/pwebufersa/hidron/actions/workflows/compilar.yml/badge.svg)

- `main.py` inicia a interface
- `interface/`, `calculo/`, `normas/`, `exportacao/` e `dados/`
- Compilação local por `python compilar.py`, com saída em `dist\HidrON.exe`
- O GitHub Actions gera o executável a cada push e o anexa a releases com tag `v*`
- Requisitos: Python 3.12, numpy, matplotlib e fpdf2

[Relatório completo](relatorio.md)
