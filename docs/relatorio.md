# HidrON

**Sistema especialista em condutos livres: cálculo, verificação e laudo.**

## Resumo

Programa de mesa em Python, sem servidor e sem banco de dados. A seção do canal é escolhida, as grandezas conhecidas são informadas, e o programa resolve a incógnita, desenha a seção, compara o resultado com limites normativos e exporta o laudo em PDF. Toda a inteligência está em módulos puros de cálculo, testáveis sem abrir a janela.

## Arquitetura

![Diagrama de módulos do HidrON](arquitetura.svg)

As setas indicam o fluxo de dados, da entrada ao laudo. A interface conhece o motor, e o motor não conhece a interface. Nenhum módulo de cálculo importa tkinter ou matplotlib.

## Módulos

| Caminho | Papel |
|---|---|
| `main.py` | Cria a janela Tk e entrega o controle a `interface/janela.py`. |
| `interface/` | `janela.py` orquestra entradas, cálculo e exportação. `desenho.py` desenha a seção, `painel.py` mostra os resultados e `remanso.py` trata as condições de contorno do EGV. |
| `calculo/` | `geometria.py` é a única fonte de área molhada, perímetro e largura do topo. Os quatro solvers (`manning`, `bazin`, `chezy`, `kazemipour`) resolvem a incógnita em `Decimal`, e `remanso.py` traça o perfil pelo passo padrão. |
| `normas/` | `tabelas.py` lê os JSON uma vez por execução. `base.py` reúne os limites da ABNT e de Azevedo Netto, e `laudo.py` converte resultados em alertas com cor. |
| `exportacao/` | `pdf.py` monta o laudo com fpdf2 e `graficos.py` gera as figuras com matplotlib, sob demanda. |
| `dados/` | Cinco tabelas em JSON: Manning, taludes, velocidades, borda livre e coeficientes hidrológicos. |

## Fluxo de um cálculo

1. `interface/janela.py` converte as entradas para o sistema internacional e identifica os campos vazios.
2. A variável faltante define qual solver é chamado, em `executar_calculo`.
3. O dicionário de resultados alimenta o painel, o canvas e o laudo.
4. O histórico guarda o estado, o que sustenta desfazer e refazer.

## Conceitos-chave

**Conduto livre.** Escoamento em que a água tem superfície livre, em contato com o ar, e não trabalha sob pressão. Canais, calhas, sarjetas e galerias parcialmente cheias entram nessa classe.

**Seção transversal.** Corte do canal perpendicular ao fluxo. O programa reconhece oito formas: retangular, trapezoidal, triangular, circular, sarjeta, parabólica, ferradura e ovoide. Cada forma tem equações próprias de área e perímetro.

**Tirante.** Altura da lâmina de água medida do fundo do canal. É a variável mais consultada, porque define a área disponível para o escoamento.

**Área molhada, perímetro molhado e raio hidráulico.** A área molhada é a parte da seção ocupada pela água. O perímetro molhado é o trecho de parede em contato com ela. O raio hidráulico é a razão entre os dois e mede a eficiência da forma: quanto maior, menos atrito por unidade de volume.

**Declividade.** Queda de fundo por metro de canal. Aparece como fração, porcentagem ou metro por metro, e é convertida para fração antes do cálculo.

**Rugosidade.** Resistência oferecida pelas paredes ao escoamento. O programa traz quinze materiais cadastrados, do PVC ao canal de terra com vegetação, e preenche o coeficiente a partir da escolha do material.

**Quatro formulações de resistência.** Manning usa o coeficiente de rugosidade e é o método clássico de canais. Bazin usa o coeficiente de paredes. Chézy usa o coeficiente de resistência. Kazemipour é aplicado a seções fechadas, com correção de tensão na parede. A escolha do método muda o coeficiente exigido, não a lógica do cálculo.

**Capacidade e borda livre.** A capacidade é a vazão máxima que a seção conduz nas condições dadas. A borda livre é a folga entre o nível da água e o topo da parede, e funciona como margem de segurança contra oscilações e entupimentos.

**Regime de escoamento.** O número de Froude compara a velocidade da água com a velocidade das ondas na superfície. Abaixo de 0,95, o regime é subcrítico e estável. Entre 0,95 e 1,05, é crítico e instável. Acima de 1,05, é supercrítico e rápido, com risco de ressalto.

**Energia específica e curva chave.** A energia específica soma o tirante à parcela cinética da velocidade. A curva chave relaciona vazão e tirante para uma mesma seção, e é usada para ler o comportamento do canal em outras vazões.

**Remanso.** Também chamado de escoamento gradualmente variado. Descreve como o nível da água muda ao longo do comprimento do canal, por influência de uma barragem, de um estreitamento ou de uma condição de jusante. O perfil é obtido pelo método do passo padrão, em cem seções.

**Tensão trativa.** Força que o escoamento exerce sobre o fundo do canal. Serve para prever erosão e para escolher revestimento.

**Referências normativas.** A ABNT NBR 9649 orienta redes de esgoto, com velocidade mínima de autolimpeza e limite de ocupação. A ABNT NBR 10844 orienta águas pluviais. O Manual de Hidráulica de Azevedo Netto completa os limites de velocidade e de material. O laudo automático compara cada resultado com esses valores.

**Aritmética decimal.** Os solvers trabalham com 50 dígitos de precisão, em vez do ponto flutuante comum. A escolha evita erros de arredondamento em iteradores como o de Newton, que ajusta o tirante até a vazão calculada coincidir com a informada.

## Compilar

O código roda direto com `python main.py`, desde que numpy, matplotlib e fpdf2 estejam instalados. Para gerar o executável, o comando é `python compilar.py`, sem argumentos.

- O ambiente Python 3.12 e o cache de análise do PyInstaller ficam em `%TEMP%\opencode\hidron_cache`. A pasta do projeto não recebe arquivos intermediários.
- A primeira compilação cria o ambiente e leva cerca de 117 s. As seguintes reaproveitam o cache e caem para 7,5 s quando nada mudou.
- O resultado é `dist\HidrON.exe`, arquivo único de 41,3 MB, com a pasta `dados` embutida.
- A compilação deve ser feita com Python 3.12. Em Python 3.15 o executável abre e encerra com violação de acesso.

O executável também é gerado no GitHub Actions. O fluxo `.github/workflows/compilar.yml` roda a cada push na `main`, guarda `HidrON.exe` como artefato e anexa o arquivo à release quando uma tag `v*` é enviada.

## Desempenho

| Frente | Ganho |
|---|---|
| Abertura | Importação dos módulos de 3,97 s para 1,64 s em Python 3.15. No 3.12 usado na compilação, fica em 2,13 s. O sympy era importado em três módulos e nunca usado, e o matplotlib passou a ser carregado só na exportação e na janela de remanso. |
| Redesenho | As alterações digitadas são agrupadas por 60 ms antes de repintar o canvas, em vez de um redesenho por tecla. |
| Tabelas | Leitura única dos JSON, com o conteúdo mantido em memória durante toda a sessão. |

## Inventário e procedência

O projeto veio de `H:\Meu Drive\UFERSA\TCCs\TCC_Bruno`, uma pasta que continha apenas um atalho do Google Drive. O atalho apontava para `software_HidrON_v2.9.5`, dentro de `.shortcut-targets-by-id`. A cópia foi feita para `C:\repos_github_2026`, e depois o projeto foi renomeado para `HidrON`.

Dos 22 arquivos de código e dados, todos estão no repositório. O restante da pasta de origem não foi trazido de propósito, com filtros de cópia aplicados no momento da transferência.

| Item de origem | Arquivos | Tamanho | Decisão |
|---|---|---|---|
| `.history/` | 1.586 | 50,8 MB | Descartado |
| `venv/` | 8.485 | 204,7 MB | Descartado |
| `.git/` | 1 | 352 B | Descartado |
| `.agents/` | 1 | 352 B | Movido para o temporário |
| `__pycache__/` | 4 na raiz, mais uma por pacote | 68,8 KB | Descartado |
| `desktop.ini` | 18, espalhados pelas pastas | 352 B cada | Descartado |
| `dados/` | 6 | 8,6 KB | 5 JSON mantidos |
| `exportacao/` | 6 | 30,2 KB | 2 `.py` mantidos |
| `inteligencia/` | 8 | 22 KB | 3 `.py` mantidos |
| `interface/` | 11 | 288,2 KB | 4 `.py` mantidos |
| `motor_calculo/` | 17 | 96,2 KB | 7 `.py` mantidos |
| `main.py` | 1 | 1 KB | Mantido |

### Renomeações

As pastas receberam nomes que descrevem a função, e os arquivos perderam prefixos repetidos.

| Antes | Agora |
|---|---|
| `motor_calculo/` | `calculo/` |
| `motor_calculo/geometrias.py` | `calculo/geometria.py` |
| `inteligencia/` | `normas/` |
| `inteligencia/base_dados.py` | `normas/base.py` |
| `inteligencia/laudos_dinamicos.py` | `normas/laudo.py` |
| `inteligencia/gerenciador_tabelas.py` | `normas/tabelas.py` |
| `interface/interface.py` | `interface/janela.py` |
| `interface/desenhos_canvas.py` | `interface/desenho.py` |
| `interface/painel_direito.py` | `interface/painel.py` |
| `interface/janela_remanso.py` | `interface/remanso.py` |
| `exportacao/gerador_pdf.py` | `exportacao/pdf.py` |
| `exportacao/gerador_graficos.py` | `exportacao/graficos.py` |

### Por que as pastas sumiram

Nenhuma pasta de código foi perdida. O que desapareceu do repositório é material que não pertence a um projeto versionado:

- `venv/` guardava o ambiente virtual da máquina de origem, com 204,7 MB e caminhos absolutos. Ele não funciona em outro computador e é recriado por `compilar.py`.
- `.history/` guardava 1.586 cópias datadas de arquivos, criadas pelo histórico local do editor. A versão atual de cada módulo é mais nova que todas elas.
- `__pycache__/` e os arquivos `.pyc` são bytecode gerado pelo interpretador.
- `.git/` tinha um único `desktop.ini`, sem objetos, sem histórico e sem remoto. O repositório de verdade foi criado depois, já em `main`.
- Os 18 `desktop.ini` são configurações de exibição de pasta do Windows e do Google Drive.

### A pasta `.agents`

A pasta foi analisada e retirada do repositório, porque não faz parte do programa. Uma cópia foi guardada em `%TEMP%\opencode\procedencia\agents`, fora do controle de versão. O conteúdo completo era este:

| Item | Tipo | Tamanho | Papel |
|---|---|---|---|
| `agents\` | pasta | um único arquivo | criada pelo Google Drive durante a sincronização |
| `agents\desktop.ini` | arquivo oculto de sistema | 352 bytes | configuração de ícone e de exibição da pasta |

Transcrição integral do `desktop.ini`:

```ini
[.ShellClassInfo]
ConfirmFileOp=0
IconResource=C:\Program Files\Google\Drive File Stream\134.0.1.0\GoogleDriveFS.exe,27
[ViewState]
Mode=
Vid=
FolderType=Generic
Logo=
```

Cada chave tem uma função de interface, nenhuma de software:

- `[.ShellClassInfo]` abre o bloco que o Windows Explorer lê para desenhar a pasta.
- `ConfirmFileOp=0` dispensa a confirmação ao mover ou excluir a pasta.
- `IconResource` aponta para o 28º ícone embutido no `GoogleDriveFS.exe`, o que explica o desenho do Drive sobre a pasta.
- `[ViewState]` guarda o modo de exibição. Todos os campos estão vazios ou no valor genérico.

A pasta existe desde 17/08/2026, e o `desktop.ini` foi criado em 08/12/2026 às 11:02, no mesmo dia da cópia, sinal de que o arquivo nasceu da sincronização, não do projeto. Nenhuma instrução, nenhum código e nenhuma configuração do HidrON passaram por ali. A pasta não é lida por módulo algum, não entra no executável e é recriada pelo Drive quando necessário.

## Organização do repositório

O que participa da compilação fica na raiz e nos quatro pacotes. O que serve de apoio fica separado em `docs` e `.github`.

```text
HidrON/
├── main.py
├── compilar.py
├── requirements.txt
├── README.md
├── .github/workflows/compilar.yml
├── calculo/
├── interface/
├── normas/
├── exportacao/
├── dados/
└── docs/
    ├── relatorio.md
    └── arquitetura.svg
```

| Caminho | Conteúdo | Entra no executável |
|---|---|---|
| `main.py` | ponto de entrada da aplicação | Sim |
| `calculo/`, `interface/`, `normas/`, `exportacao/` | código do programa | Sim |
| `dados/` | tabelas JSON de consulta | Sim, embutido |
| `compilar.py` | build local com cache | Não |
| `requirements.txt` | dependências do build e da execução | Não |
| `.github/workflows/compilar.yml` | build automático no GitHub Actions | Não |
| `docs/` | relatório e diagrama | Não |
| `README.md` | apresentação do repositório | Não |


## Divulgação

Um programa de computador criado na disciplina de Hidrologia da UFERSA promete simplificar uma etapa decisiva do projeto de obras que conduzem água, como canais de irrigação, galerias de água da chuva e redes de esgoto. A ferramenta recebe medidas básicas do canal e da água e devolve, em poucos segundos, o resultado dos cálculos que antes exigiam planilhas, fórmulas repetidas à mão e conferências demoradas. O programa também desenha a seção estudada e mostra, em gráficos, como a água se comporta ao longo do percurso. Escrito em Python, ele é distribuído como um arquivo executável único, que dispensa instalação e funciona em qualquer computador com Windows.

Além dos números, o sistema aponta riscos comuns em projetos mal ajustados, como velocidade baixa que favorece o acúmulo de sujeira, velocidade alta que desgasta as paredes do canal e risco de transbordamento. Os resultados vêm de quatro métodos consagrados de cálculo de escoamento, cada um mais indicado para um tipo de canal ou de revestimento, e o nível da água é simulado trecho por trecho ao longo do percurso. Cada alerta é acompanhado de uma justificativa baseada em normas brasileiras, o que ajuda estudantes, engenheiros e equipes de prefeituras a entender o motivo de cada recomendação. O resultado final pode ser exportado em um relatório pronto para anexar a um projeto, e a expectativa é de que a ferramenta seja usada tanto em sala de aula quanto em serviços de saneamento e drenagem.
