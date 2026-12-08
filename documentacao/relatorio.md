# HidrON

**Cálculo, verificação e laudo de condutos livres.**

## Visão geral

Programa para Windows, escrito em Python, sem servidor e sem banco de dados. A seção do canal é escolhida, as grandezas conhecidas são informadas, e a incógnita é resolvida. O resultado vira desenho, laudo e PDF. O cálculo não depende da interface e pode ser testado sem abrir a janela.

![Diagrama de módulos do HidrON](arquitetura.svg)

A interface conhece o motor, e o motor não conhece a interface. Nenhum módulo de cálculo importa tkinter ou matplotlib. A versão anterior, 2.9.5, está preservada na branch `v2.9.5`, e a `main` mantém a versão ativa.

## Módulos

| Caminho | Papel |
|---|---|
| `main.py` | Cria a janela e entrega o controle a `interface/janela.py`. |
| `interface/` | Orquestra entradas, cálculo e exportação. Desenha a seção, mostra resultados e trata o remanso. |
| `calculo/` | `geometria.py` é a única fonte de área, perímetro e largura do topo. A incógnita é resolvida por quatro rotinas em ponto flutuante, com busca de raiz em `numerico.py`, e o perfil é traçado por `remanso.py`. |
| `normas/` | Lê os JSON uma vez, guarda os limites da ABNT e de Azevedo Netto e converte resultados em alertas. |
| `exportacao/` | Monta o laudo com fpdf2 e gera as figuras com matplotlib, sob demanda. O diálogo de salvamento propõe `HidrON_relatorio_DD-MM-AAAA_HH-MM-SS.pdf`. |
| `dados/` | Cinco tabelas JSON: Manning, taludes, velocidades, borda livre e coeficientes. |

Um cálculo percorre quatro etapas: as entradas são convertidas para o sistema internacional, a variável vazia define a rotina chamada, o dicionário de resultados alimenta o painel, o desenho e o laudo, e o histórico guarda o estado para desfazer e refazer.

## Bibliotecas

As dependências estão em `requirements.txt`, sem versão fixa, e são instaladas a partir das versões mínimas indicadas.

| Biblioteca | Versão mínima | Papel |
|---|---|---|
| `tkinter` | biblioteca padrão | Janela, menus, campos de entrada e canvas do desenho. |
| `numpy` | 2.0 | Vetores do perfil de remanso e das curvas dos gráficos. |
| `matplotlib` | 3.8 | Gráficos de energia específica, curva chave e remanso, salvos em PNG. |
| `fpdf2` | 2.7 | Montagem do laudo em PDF, com textos, tabelas e imagens. |
| `pyinstaller` | 6.10 | Empacotamento do executável, usado apenas na compilação. |

O Pillow e o fontTools chegam como dependências do fpdf2, para as imagens e as fontes do PDF. Nenhuma biblioteca de cálculo é externa: geometria, Manning, Bazin, Chézy, Kazemipour e bisseção são implementados em `calculo/`.

## Conceitos

| Termo | Em uma frase |
|---|---|
| Conduto livre | Escoamento com superfície em contato com o ar, sem pressão interna. |
| Tirante, área e raio hidráulico | Tirante é a altura da água. A área molhada é a parte ocupada, o perímetro molhado é a parede em contato, e o raio hidráulico é a razão entre os dois. |
| Rugosidade e métodos | A rugosidade mede a resistência das paredes. Manning, Bazin, Chézy e Kazemipour são as quatro formulações de resistência, cada uma com seu coeficiente. |
| Capacidade e borda livre | Capacidade é a vazão máxima da seção. Borda livre é a folga até o topo da parede. |
| Regime | O número de Froude classifica o escoamento em subcrítico, crítico ou supercrítico, conforme a estabilidade da superfície. |
| Remanso | Escoamento gradualmente variado. Mostra como o nível da água muda ao longo do canal, pelo método do passo padrão. |
| Normas | ABNT NBR 9649 para esgoto, ABNT NBR 10844 para águas pluviais e Manual de Hidráulica de Azevedo Netto. |
| Bisseção | As rotinas de cálculo usam ponto flutuante de precisão dupla e busca de raiz por bisseção, com convergência garantida e sem derivada numérica. |

## Para quem vai mexer no código

- `main.py` inicia a interface.
- `interface/` orquestra a janela, `calculo/` resolve as equações, `normas/` aplica os limites, `exportacao/` gera o laudo e `dados/` guarda os cinco JSON.
- A compilação local é feita por `python compilar.py`, com saída em `executavel\HidrON_v2.9.7.exe`.
- O GitHub Actions compila a cada alteração enviada e anexa o executável à versão publicada quando um marcador `v*` é enviado.
- Os requisitos estão em `requirements.txt`, sobre Python 3.12.
- `python testes/conferencia.py` confere os 282 casos dos quatro métodos, mais três alertas de velocidade, e `python testes/precisao.py` compara com uma referência em Decimal de 50 dígitos, sem abrir a interface.

## Compilar

- `python compilar.py` gera `executavel\HidrON_v2.9.7.exe`, arquivo único de cerca de 43 MB com a pasta `dados` embutida.
- O ambiente e a pasta de trabalho do PyInstaller ficam em `.build`, na raiz do projeto, fora do controle de versão. A primeira compilação cria o ambiente e leva alguns minutos. As seguintes reaproveitam a análise anterior e ficam bem mais rápidas.
- A compilação usa `--optimize 1` e exclui os módulos que o programa não carrega: `mpl_toolkits`, `PyQt5`, `PyQt6`, `PySide2`, `PySide6`, `gi`, `cairo`, `test`, `pydoc`, `doctest`, `xmlrpc` e `pdb`. O `unittest` não entra na lista, porque `fpdf/sign.py` importa `unittest.mock`. A análise do PyInstaller fica menor, e as mesmas opções estão no fluxo do GitHub Actions.
- A compilação exige Python 3.12. Em Python 3.15 o executável abre e encerra com violação de acesso.
- O GitHub Actions executa a mesma compilação a cada alteração enviada, guarda o executável entre os artefatos da execução e o anexa à versão publicada quando um marcador `v*` é enviado.
- As quatro ações do fluxo estão nas versões que rodam em Node 24: `checkout@v7`, `setup-python@v7`, `upload-artifact@v7` e `action-gh-release@v3`. O aviso de descontinuação do Node 20 deixou de aparecer.
- Antes da compilação, o fluxo executa `testes/conferencia.py` e `testes/precisao.py`. Uma falha de cálculo interrompe a execução antes do PyInstaller.

## Desempenho

A importação dos módulos caiu de 3,97 s para 1,64 s. O sympy era importado em três arquivos e nunca usado, e o matplotlib passou a ser carregado só na exportação e no remanso. Com a carga do fpdf movida para o momento da exportação, a importação de `interface/janela.py` caiu de 1,35 s para 0,19 s. No motor de cálculo, o `Decimal` de 50 dígitos e a derivada numérica foram substituídos por ponto flutuante e bisseção. As 282 soluções de conferência, cobrindo os quatro métodos, as oito seções e cada incógnita, foram resolvidas em cerca de 25 ms, com média de 0,1 ms por solução. Na comparação com a 2.9.5, o tempo por solução caiu de 0,66 ms para 0,12 ms, ganho de 5,7 vezes.

Na interface, o redesenho da área do desenho é agrupado por 60 ms, e os JSON são lidos uma única vez por sessão. A malha do desenho passou de 1.575 retângulos para 80 linhas pontilhadas. Um redesenho completo de 900 x 700 pontos leva 6,8 ms, e os eventos de redimensionamento também são agrupados por 60 ms. O painel de entradas passou a ser empacotado ao final da montagem, e o reempacotamento só ocorre quando a visibilidade muda. Com isso, o ciclo de `<Configure>` deixou de existir, e a janela passou a ser dimensionada pelo tamanho da tela.

O laço de redesenho contínuo também foi eliminado. A limpeza dos campos ocultos acionava o `trace` das variáveis e agendava um novo desenho a cada ciclo, mesmo com a janela parada. Uma marca de silêncio durante a limpeza interrompeu o ciclo, e a interface fica ociosa. A malha e as divisórias do canvas formam a camada `grade`, criada uma vez por forma e tamanho, e cada tecla substitui apenas a camada `secao`. As janelas de Manning e de tabelas de referência são criadas na primeira abertura e reaproveitadas nas seguintes.

## Inventário

Estado atual do repositório, com 52 arquivos versionados e 3.988,4 KB no total.

| Pasta ou arquivo | Arquivos | Tamanho | Papel |
|---|---|---|---|
| `main.py`, `compilar.py`, `requirements.txt`, `README.md`, `.gitignore` | 5 | 7,2 KB | Entrada, compilação, dependências e apresentação. |
| `calculo/` | 8 | 24,7 KB | Geometria, rotinas numéricas, quatro métodos de resistência e remanso. |
| `interface/` | 5 | 110,5 KB | Janela, desenho da seção, painel e janela de remanso. |
| `normas/` | 4 | 8,9 KB | Carregamento das tabelas, limites normativos e geração de alertas. |
| `exportacao/` | 3 | 11,4 KB | Laudo em PDF e gráficos. |
| `dados/` | 5 | 8,3 KB | Tabelas JSON de Manning, taludes, velocidades, borda livre e coeficientes. |
| `testes/` | 3 | 18,8 KB | Conferência dos quatro métodos, dos alertas e das precisões, sem abrir a interface. |
| `documentacao/` | 7 | 2.013,2 KB | Relatório, diagrama, certificado do INPI, comparação, conceitos, laudo de exemplo e mudanças. |
| `documentacao/conceitos/` | 10 | 1.780,0 KB | Gerador do PDF de conceitos, comando de geração e imagens. |
| `.github/workflows/` | 2 | 2,4 KB | Compilação automática e geração do PDF de conceitos. |

Cada pasta de código tem um `__init__.py`, o que a transforma em pacote Python. Fora do controle de versão ficam `executavel/`, `.build/`, `__pycache__/` e os arquivos `*.pyc`.

### Registro no INPI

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
