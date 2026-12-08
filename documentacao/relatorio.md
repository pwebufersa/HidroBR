# HidroBR

**Cálculo, verificação e laudo de condutos livres.**

## Visão geral

Programa para Windows, escrito em Python, sem servidor e sem banco de dados. A seção do canal é escolhida, as grandezas conhecidas são informadas, e a incógnita é resolvida. O resultado vira desenho, laudo e PDF. O cálculo não depende da interface e pode ser testado sem abrir a janela.

![Diagrama de módulos do HidroBR](arquitetura.svg)

A interface conhece o motor, e o motor não conhece a interface. Nenhum módulo de cálculo importa tkinter ou matplotlib. A `main` mantém a versão ativa, hoje a 2.9.9, e a 2.9.5 permanece na branch `v2.9.5`.

## Módulos

| Caminho | Papel |
|---|---|
| `main.py` | Cria a janela e entrega o controle a `interface/janela.py`. |
| `interface/` | Orquestra entradas, cálculo e exportação. Desenha a seção, mostra resultados e trata o remanso. |
| `calculo/` | Geometria em `geometria.py`, quatro métodos de resistência e busca de raiz em `numerico.py`. O perfil é traçado por `remanso.py`. |
| `normas/` | Lê os JSON uma vez, guarda os limites da ABNT e de Azevedo Netto e converte resultados em alertas. |
| `exportacao/` | Monta o laudo com fpdf2 e gera as figuras com matplotlib, sob demanda. |
| `dados/` | Cinco tabelas JSON: Manning, taludes, velocidades, borda livre e coeficientes. |

Um cálculo percorre quatro etapas: as entradas são convertidas para o sistema internacional, a variável vazia define a rotina chamada, o resultado alimenta o painel, o desenho e o laudo, e o histórico guarda o estado para desfazer e refazer.

## Bibliotecas

As dependências estão em `requirements.txt`, sem versão fixa, e são instaladas a partir das versões mínimas indicadas.

| Biblioteca | Versão mínima | Papel |
|---|---|---|
| `tkinter` | biblioteca padrão | Janela, menus, campos e canvas do desenho. |
| `numpy` | 2.0 | Vetores do remanso e das curvas. |
| `matplotlib` | 3.8 | Gráficos de energia, curva chave e remanso, em PNG. |
| `fpdf2` | 2.7 | Laudo em PDF, com textos, tabelas e imagens. |
| `pyinstaller` | 6.10 | Empacotamento, usado apenas na compilação. |

O Pillow e o fontTools chegam com o fpdf2, para as imagens e as fontes do PDF. Nenhuma biblioteca de cálculo é externa: geometria, Manning, Bazin, Chézy, Kazemipour e bisseção são implementados em `calculo/`.

## Conceitos

| Termo | Em uma frase |
|---|---|
| Conduto livre | Escoamento com superfície em contato com o ar, sem pressão interna. |
| Tirante, área e raio hidráulico | Tirante é a altura da água. A área molhada é a parte ocupada, o perímetro molhado é a parede em contato, e o raio hidráulico é a razão entre os dois. |
| Rugosidade e métodos | A rugosidade mede a resistência das paredes. Manning, Bazin, Chézy e Kazemipour são as quatro formulações, cada uma com seu coeficiente. |
| Capacidade e borda livre | Capacidade é a vazão máxima da seção. Borda livre é a folga até o topo da parede. |
| Regime | O número de Froude classifica o escoamento em subcrítico, crítico ou supercrítico. |
| Remanso | Escoamento gradualmente variado, pelo método do passo padrão. |
| Normas | ABNT NBR 9649 para esgoto, ABNT NBR 10844 para águas pluviais e o Manual de Hidráulica de Azevedo Netto. |
| Bisseção | Busca de raiz com ponto flutuante de precisão dupla, com convergência garantida e sem derivada numérica. |

## Compilar

- `python compilar.py` gera `executavel\HidroBR_v2.9.9.exe`, arquivo único de cerca de 39 MB com a pasta `dados` embutida.
- O ambiente e a análise do PyInstaller ficam em `.build`, fora do controle de versão, e funcionam como cache: só os módulos alterados são reanalisados. A pasta não deve ser apagada. Quando o executável já é mais novo que todas as fontes e os JSON, `compilar.py` encerra sem recompilar.
- A compilação usa Python 3.12, `--optimize 2` e exclui os módulos não carregados: `mpl_toolkits`, `matplotlib.tests`, `numpy.tests`, `numpy.f2py`, `numpy.distutils`, `PIL.ImageQt`, `PIL.ImageGrab`, `PyQt5`, `PyQt6`, `PySide2`, `PySide6`, `gi`, `cairo`, `test`, `pydoc`, `doctest`, `xmlrpc` e `pdb`. O `unittest` fica de fora da lista, porque `fpdf/sign.py` importa `unittest.mock`. O resumo de `requirements.txt` é gravado em `.build/requisitos.sha256`, e a sondagem de importação só ocorre quando ele muda.
- O GitHub Actions repete a compilação a cada envio, executa `testes/conferencia.py` e `testes/precisao.py`, guarda o executável entre os artefatos e o anexa à release quando uma tag `v*` é enviada.
- `python testes/conferencia.py` confere os 282 casos dos quatro métodos, mais três alertas de velocidade, e `python testes/precisao.py` compara com uma bisseção em Decimal de 50 dígitos, sem abrir a interface.

## Desempenho

- A abertura caiu de 3,97 s na 2.9.5 para 0,19 s na 2.9.9. O sympy foi removido, o matplotlib passou a carregar só na exportação e o fpdf só na geração do relatório.
- As 282 soluções de conferência levam cerca de 25 ms, média de 0,1 ms. O tempo por solução caiu de 0,66 ms na 2.9.5 para 0,12 ms, ganho de 5,7 vezes.
- Um redesenho completo de 900 x 700 pontos leva 6,8 ms. A malha passou de 1.575 retângulos para 80 linhas pontilhadas, a camada `grade` é criada uma vez e cada tecla substitui apenas a camada `secao`.
- O laço de redesenho contínuo foi eliminado, e a interface fica ociosa com a janela parada. As janelas de Manning e de tabelas de referência são criadas na primeira abertura e reaproveitadas.

## Inventário

Estado atual do repositório, com 52 arquivos versionados e 3.966,7 KB no total.

| Pasta ou arquivo | Arquivos | Tamanho | Papel |
|---|---|---|---|
| `main.py`, `compilar.py`, `requirements.txt`, `README.md`, `.gitignore` | 5 | 6,5 KB | Entrada, compilação, dependências e apresentação. |
| `calculo/` | 8 | 24,7 KB | Geometria, rotinas numéricas, quatro métodos e remanso. |
| `interface/` | 5 | 113,5 KB | Janela, desenho, painel e janela de remanso. |
| `normas/` | 4 | 8,9 KB | Tabelas, limites normativos e alertas. |
| `exportacao/` | 3 | 11,4 KB | Laudo em PDF e gráficos. |
| `dados/` | 5 | 8,3 KB | Tabelas JSON de Manning, taludes, velocidades, borda livre e coeficientes. |
| `testes/` | 3 | 18,8 KB | Conferência e precisão, sem abrir a interface. |
| `documentacao/` | 7 | 1.992,1 KB | Relatório, diagrama, certificado do INPI, comparação, conceitos, laudo e mudanças. |
| `documentacao/conceitos/` | 10 | 1.780,0 KB | Gerador do PDF de conceitos, comando e imagens. |
| `.github/workflows/` | 2 | 2,4 KB | Compilação automática e PDF de conceitos. |

Cada pasta de código tem um `__init__.py`. Fora do controle de versão ficam `executavel/`, `.build/`, `__pycache__/` e os arquivos `*.pyc`.

## Registro no INPI

O programa está registrado no Instituto Nacional da Propriedade Industrial sob o título Hidro-BR, e o certificado acompanha o repositório em `documentacao/registro-inpi-hidro-br.pdf`.

| Campo | Valor |
|---|---|
| Processo | BR512026011031-9 |
| Título | Hidro-BR |
| Titular | Universidade Federal Rural do Semi-Árido, UFERSA |
| Autores | Francisco de Assis Pereira Vasconcelos de Arruda, Bruno da Silva de Souza Oliveira e Osvaldo Nogueira de Sousa Neto |
| Criação | 20/06/2026 |
| Publicação | 05/08/2026 |
| Expedição | 24/11/2026 |
| Vigência | 50 anos a partir de 1º de janeiro de 2027 |
| Linguagem | Python |

## Para quem vai mexer no código

- `main.py` inicia a interface. `interface/` orquestra, `calculo/` resolve, `normas/` aplica limites, `exportacao/` gera o laudo e `dados/` guarda os JSON.
- Nenhum módulo de cálculo importa tkinter ou matplotlib, então o motor pode ser testado isolado.
