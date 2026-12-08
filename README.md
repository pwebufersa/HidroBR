# HidrON

**Cálculo, verificação e laudo de condutos livres.**

![compilar](https://github.com/pwebufersa/hidron/actions/workflows/compilar.yml/badge.svg)

## Baixar o programa

[Executável pronto para uso](https://github.com/pwebufersa/hidron/releases/latest)

O arquivo `HidrON_v2.9.6.exe` da versão 2.9.6 é encontrado na seção de anexos da versão mais recente, sob o rótulo `Assets`. O download exige uma conta do GitHub com acesso a este repositório, porque ele é privado. Nada precisa ser instalado no computador, e o Python não é necessário.

## Para quem vai mexer no código

- `main.py` inicia a interface
- `interface/`, `calculo/`, `normas/`, `exportacao/` e `dados/`
- Compilação local por `python compilar.py`, com saída em `dist\HidrON_v2.9.6.exe`
- O GitHub Actions compila a cada alteração enviada e anexa o executável à versão publicada quando um marcador `v*` é enviado
- Requisitos em `requirements.txt`, sobre Python 3.12

[Relatório completo](docs/relatorio.md) · [Registro no INPI](docs/registro-inpi-hidro-br.pdf)
