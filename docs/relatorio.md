# HidrON

**Cálculo, verificação e laudo de condutos livres.**

## Visão geral

Programa para Windows, escrito em Python, sem servidor e sem banco de dados. A seção do canal é escolhida, as grandezas conhecidas são informadas, e a incógnita é resolvida. O resultado vira desenho, laudo e PDF. O cálculo não depende da interface e pode ser testado sem abrir a janela.

![Diagrama de módulos do HidrON](arquitetura.svg)

A interface conhece o motor, e o motor não conhece a interface. Nenhum módulo de cálculo importa tkinter ou matplotlib.

## Módulos

| Caminho | Papel |
|---|---|
| `main.py` | Cria a janela e entrega o controle a `interface/janela.py`. |
| `interface/` | Orquestra entradas, cálculo e exportação. Desenha a seção, mostra resultados e trata o remanso. |
| `calculo/` | `geometria.py` é a única fonte de área, perímetro e largura do topo. A incógnita é resolvida por quatro rotinas em ponto flutuante, com busca de raiz em `numerico.py`, e o perfil é traçado por `remanso.py`. |
| `normas/` | Lê os JSON uma vez, guarda os limites da ABNT e de Azevedo Netto e converte resultados em alertas. |
| `exportacao/` | Monta o laudo com fpdf2 e gera as figuras com matplotlib, sob demanda. |
| `dados/` | Cinco tabelas JSON: Manning, taludes, velocidades, borda livre e coeficientes. |

Um cálculo percorre quatro etapas: as entradas são convertidas para o sistema internacional, a variável vazia define a rotina chamada, o dicionário de resultados alimenta o painel, o desenho e o laudo, e o histórico guarda o estado para desfazer e refazer.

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

## Compilar

- `python compilar.py` gera `dist\HidrON_v2.9.6.exe`, arquivo único de 41,3 MB com a pasta `dados` embutida.
- O ambiente e a pasta de trabalho do PyInstaller ficam em `.build`, na raiz do projeto, fora do controle de versão. A primeira compilação cria o ambiente e leva alguns minutos. As seguintes reaproveitam a análise anterior e ficam bem mais rápidas.
- A compilação exige Python 3.12. Em Python 3.15 o executável abre e encerra com violação de acesso.
- O GitHub Actions executa a mesma compilação a cada alteração enviada, guarda o executável entre os artefatos da execução e o anexa à versão publicada quando um marcador `v*` é enviado.
- As quatro ações do fluxo estão nas versões que rodam em Node 24: `checkout@v7`, `setup-python@v7`, `upload-artifact@v7` e `action-gh-release@v3`. O aviso de descontinuação do Node 20 deixou de aparecer.

## Desempenho

A importação dos módulos caiu de 3,97 s para 1,64 s. O sympy era importado em três arquivos e nunca usado, e o matplotlib passou a ser carregado só na exportação e no remanso. No motor de cálculo, o `Decimal` de 50 dígitos e a derivada numérica foram substituídos por ponto flutuante e bisseção. As 171 soluções de conferência, cobrindo os quatro métodos, as oito seções e cada incógnita, foram resolvidas em cerca de 20 ms, com média inferior a 0,15 ms por solução. O redesenho da área do desenho é agrupado por 60 ms, e os JSON são lidos uma única vez por sessão.

## Inventário

Estado atual do repositório, com 34 arquivos versionados e 539,5 KB no total.

| Pasta ou arquivo | Arquivos | Tamanho | Papel |
|---|---|---|---|
| `main.py`, `compilar.py`, `requirements.txt`, `README.md`, `.gitignore` | 5 | 4,3 KB | Entrada, compilação, dependências e apresentação. |
| `calculo/` | 8 | 23,2 KB | Geometria, rotinas numéricas, quatro métodos de resistência e remanso. |
| `interface/` | 5 | 107,2 KB | Janela, desenho da seção, painel e janela de remanso. |
| `normas/` | 4 | 8,9 KB | Carregamento das tabelas, limites normativos e geração de alertas. |
| `exportacao/` | 3 | 11,4 KB | Laudo em PDF e gráficos. |
| `dados/` | 5 | 8,3 KB | Tabelas JSON de Manning, taludes, velocidades, borda livre e coeficientes. |
| `docs/` | 3 | 375,2 KB | Relatório, diagrama e certificado do INPI. |
| `.github/workflows/` | 1 | 0,9 KB | Compilação automática. |

Cada pasta de código tem um `__init__.py`, o que a transforma em pacote Python. Fora do controle de versão ficam `dist/`, `.build/`, `__pycache__/` e os arquivos `*.pyc`.

### Registro no INPI

O programa está registrado no Instituto Nacional da Propriedade Industrial sob o título Hidro-BR, e o certificado acompanha o repositório em `docs/registro-inpi-hidro-br.pdf`.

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

## Divulgação

Um programa de computador criado na disciplina de Hidrologia da UFERSA, Campus Angicos, promete simplificar uma etapa decisiva do projeto de obras como canais de irrigação, galerias de águas pluviais e redes de esgoto. A ferramenta recebe informações como o diâmetro do tubo, a queda do terreno e o tipo de revestimento e devolve, em poucos segundos, cálculos que antes exigiam planilhas, aplicação de fórmulas e conferências demoradas. Também apresenta desenhos e gráficos que mostram o comportamento da água ao longo do percurso.

Desenvolvido em Python, linguagem gratuita e amplamente utilizada nas universidades, o programa é distribuído em um único arquivo, sem necessidade de instalação. Além dos cálculos, o sistema identifica possíveis problemas, como velocidades inadequadas, acúmulo de sujeira, desgaste das estruturas e riscos de transbordamento. Utiliza quatro métodos consagrados de cálculo de escoamento e apresenta alertas acompanhados de justificativas baseadas em normas brasileiras da ABNT. Os resultados podem ser exportados em relatórios prontos para uso.

O software está registrado no Instituto Nacional da Propriedade Industrial (INPI), sob o título Hidro-BR, em nome da UFERSA. O desenvolvimento é de autoria de Bruno da Silva de Souza Oliveira, aluno do curso de Engenharia Civil, e dos professores Osvaldo Nogueira de Sousa Neto e Francisco de Assis Pereira Vasconcelos de Arruda.

A ferramenta tem potencial para apoiar tanto o ensino de Hidrologia quanto o trabalho de engenheiros e equipes de prefeituras em projetos de saneamento, drenagem e irrigação.
