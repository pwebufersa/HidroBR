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
| `calculo/` | `geometria.py` é a única fonte de área, perímetro e largura do topo. Quatro rotinas de cálculo resolvem a incógnita em `Decimal`, e `remanso.py` traça o perfil. |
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
| Decimal | As rotinas de cálculo usam 50 dígitos de precisão, o que evita erro de arredondamento nas iterações. |

## Compilar

- `python compilar.py` gera `dist\HidrON.exe`, arquivo único de 41,3 MB com a pasta `dados` embutida.
- O ambiente e a pasta de trabalho do PyInstaller ficam em `%TEMP%\opencode\hidron_cache`. A primeira compilação leva cerca de 117 s, e as seguintes caem para 7,5 s quando nada mudou.
- A compilação exige Python 3.12. Em Python 3.15 o executável abre e encerra com violação de acesso.
- O GitHub Actions executa a mesma compilação a cada alteração enviada, guarda o executável entre os artefatos da execução e o anexa à versão publicada quando um marcador `v*` é enviado.

## Desempenho

A importação dos módulos caiu de 3,97 s para 1,64 s. O sympy era importado em três arquivos e nunca usado, e o matplotlib passou a ser carregado só na exportação e no remanso. O redesenho da área do desenho é agrupado por 60 ms, e os JSON são lidos uma única vez por sessão.

## Procedência

O projeto veio de um atalho do Google Drive em `H:\Meu Drive\UFERSA\TCCs\TCC_Bruno`, pasta que herdou o nome de um trabalho anterior e não corresponde ao programa. O atalho apontava para `software_HidrON_v2.9.5`. Os 22 arquivos de código e dados foram copiados, e o restante ficou de fora de propósito.

| Item de origem | Arquivos | Tamanho | Situação |
|---|---|---|---|
| `.history/` | 1.586 | 50,8 MB | Fora: cópias datadas do editor. |
| `venv/` | 8.485 | 204,7 MB | Fora: ambiente da máquina de origem, recriado por `compilar.py`. |
| `.git/` | 1 | 352 B | Fora: só um `desktop.ini`, sem histórico nem remoto. |
| `__pycache__/` | 4 na raiz, mais uma por pacote | 68,8 KB | Fora: bytecode. |
| `desktop.ini` | 18 | 352 B cada | Fora: configuração de pasta do Windows e do Drive. |
| `.agents/` | 1 | 352 B | Fora: metadado do Drive, detalhado a seguir. |
| `dados/` | 6 | 8,6 KB | 5 JSON mantidos. |
| `exportacao/` | 6 | 30,2 KB | 2 `.py` mantidos. |
| `inteligencia/` | 8 | 22 KB | 3 `.py` mantidos, pasta renomeada para `normas/`. |
| `interface/` | 11 | 288,2 KB | 4 `.py` mantidos. |
| `motor_calculo/` | 17 | 96,2 KB | 7 `.py` mantidos, pasta renomeada para `calculo/`. |
| `main.py` | 1 | 1 KB | Mantido. |

Os nomes dos arquivos também perderam a repetição: `geometrias.py` virou `geometria.py`, `laudos_dinamicos.py` virou `laudo.py`, `gerenciador_tabelas.py` virou `tabelas.py`, `interface.py` virou `janela.py` e `gerador_pdf.py` virou `pdf.py`. A documentação ficou em `docs/`, a automação em `.github/`, e a compilação em `compilar.py` com `requirements.txt`.

### A pasta `.agents`

A pasta foi retirada do repositório e guardada em `%TEMP%\opencode\procedencia\agents`. Continha um único arquivo, `desktop.ini`, de 352 bytes, com duas seções: `[.ShellClassInfo]`, que define o ícone da pasta apontando para o 28º ícone do `GoogleDriveFS.exe`, e `[ViewState]`, com o modo de exibição vazio e o tipo genérico. O arquivo nasceu da sincronização do Drive em 08/12/2026, às 11:02, no mesmo dia da cópia. Não havia instrução, código ou configuração do HidrON ali, e nenhum módulo lê esse arquivo.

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

Um programa de computador criado na disciplina de Hidrologia da UFERSA promete simplificar uma etapa decisiva do projeto de obras que conduzem água, como canais de irrigação, galerias de água da chuva e redes de esgoto. A ferramenta recebe medidas básicas do canal e da água e devolve, em poucos segundos, o resultado dos cálculos que antes exigiam planilhas, fórmulas repetidas à mão e conferências demoradas. O programa também desenha a seção estudada e mostra, em gráficos, como a água se comporta ao longo do percurso. Escrito em Python, ele é distribuído como um arquivo executável único, que dispensa instalação e funciona em qualquer computador com Windows.

Além dos números, o sistema aponta riscos comuns em projetos mal ajustados, como velocidade baixa que favorece o acúmulo de sujeira, velocidade alta que desgasta as paredes do canal e risco de transbordamento. Os resultados vêm de quatro métodos consagrados de cálculo de escoamento, cada um mais indicado para um tipo de canal ou de revestimento, e o nível da água é simulado trecho por trecho ao longo do percurso. Cada alerta é acompanhado de uma justificativa baseada em normas brasileiras, o que ajuda estudantes, engenheiros e equipes de prefeituras a entender o motivo de cada recomendação. O resultado final pode ser exportado em um relatório pronto para anexar a um projeto, e a expectativa é de que a ferramenta seja usada tanto em sala de aula quanto em serviços de saneamento e drenagem.
