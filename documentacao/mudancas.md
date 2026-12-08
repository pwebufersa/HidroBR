# Mudanças das versões 2.9.6, 2.9.7 e 2.9.8

## Organização

As pastas `motor_calculo` e `inteligencia` passaram a se chamar `calculo` e `normas`. Os arquivos ganharam nomes curtos e diretos: `janela.py`, `desenho.py`, `painel.py`, `geometria.py`, `pdf.py`, `graficos.py`, `base.py`, `tabelas.py` e `laudo.py`. Todos os imports foram atualizados, e a estrutura passou a ser a mesma descrita no [relatório](relatorio.md).

## Correções

As chamadas da interface passaram a usar argumentos nomeados, e com isso a troca de posição entre parâmetros foi eliminada. O diâmetro `D` passou a ser enviado aos métodos de Bazin, Chézy e Kazemipour. Os quatro métodos passaram a devolver a chave `coef`, e o painel mostra o nome correto do coeficiente de cada um. No laudo, o diâmetro `D` passou a aparecer nas seções fechadas, a ordem dos alertas de velocidade foi corrigida e o nome "Chézy" foi acentuado. A capacidade `Q_max` passou a ser calculada com o tirante e a dimensão corretos, e o `Z_real` das seções fechadas passou a usar `D`. O tooltip deixou de usar `bbox("insert")`, que falhava em alguns casos. A versão 2.9.6 passou a aparecer no menu Sobre e no rodapé.

## Desempenho

O motor de cálculo foi reescrito em ponto flutuante. O `Decimal` de 50 dígitos e a derivada numérica foram substituídos por busca de raiz por bisseção, concentrada em `calculo/numerico.py`. A pasta `calculo/` caiu de 39,4 KB para 23,2 KB. A importação dos módulos caiu de 3,97 s para 1,64 s, depois da remoção do sympy, que era importado em três arquivos e nunca usado, e do carregamento do matplotlib apenas na exportação e no remanso. O redesenho da área do desenho é agrupado a cada 60 ms, e os cinco JSON são lidos uma vez por sessão.

Ainda no desempenho, o laço de redesenho contínuo foi eliminado, a malha do desenho passou a ser uma camada `grade` reaproveitada e as janelas de Manning e de tabelas de referência passaram a ser criadas uma única vez. A carga do `fpdf` foi movida para o momento da exportação, e a importação de `interface/janela.py` caiu de 1,35 s para 0,19 s. A compilação passou a usar `--optimize 1` e a excluir módulos que o programa não carrega. O diálogo de salvamento do relatório propõe o nome `HidrON_relatorio_DD-MM-AAAA_HH-MM-SS.pdf`, com a data e a hora do dia, e o rodapé do PDF registra a hora com segundos.

## Método de cálculo

### Por que o método antigo existia

O código anterior resolvia a incógnita por Newton-Raphson sobre valores `Decimal` com 50 dígitos. Os comentários do próprio código indicam a intenção: evitar erro de arredondamento nas iterações e reduzir o número de passos. A tolerância era 0,00000001 e o chute inicial do tirante era fixo em 1,0 m, em `motor_calculo/manning.py`, linha 70, `motor_calculo/bazin.py`, linha 82, `motor_calculo/chezy.py`, linha 63 e `motor_calculo/kazemipour.py`, linha 66.

A precisão de 50 dígitos não chegava ao resultado. A geometria era chamada com `float(y_atual)` e devolvia `float`, como se vê em `motor_calculo/manning.py`, linha 72, e em `motor_calculo/geometrias.py`, linhas 41 e 47. Depois, o valor voltava a ser convertido em `Decimal`, nas linhas 73 e 74. O limite real de precisão era o ponto flutuante da geometria, com cerca de 16 dígitos, e não os 50 dígitos do `Decimal`.

### Onde estava o erro

O defeito está no laço do tirante. Em `motor_calculo/manning.py`, a derivada era aproximada por diferença finita com passo de 0,00001, nas linhas 84 a 90. Quando a derivada dava zero, a linha 91 interrompia o laço com `break`, e a linha 94 gravava `y = y_atual` sem conferir se a função objetivo havia chegado perto de zero. O mesmo padrão aparece em `motor_calculo/bazin.py`, linhas 100 a 114, em `motor_calculo/chezy.py`, linhas 76 a 85, e em `motor_calculo/kazemipour.py`, linhas 82 a 94.

Nas seções fechadas, a geometria trava o tirante na geratriz superior do tubo, em `motor_calculo/geometrias.py`, linhas 24 a 28. Com o chute inicial em 1,0 m e o diâmetro também em 1,0 m, o ponto de partida já estava no topo. A função avaliada em `y` e em `y + 0,00001` passava a ser a mesma, porque as duas eram limitadas ao mesmo teto. A derivada resultava em zero, o laço era interrompido e o chute de 1,0 m era devolvido como resposta. No Kazemipour, o tirante era empurrado para o limite inferior de 0,0011 m.

A vazão refeita a partir desses tirantes errava entre 2,3% e 411%, conforme o tirante verdadeiro. O erro não estava na fórmula de Manning, de Bazin, de Chézy ou de Kazemipour. Estava no processo que deveria encontrar o tirante.

### Por que a bisseção é melhor aqui

A rotina `resolver_raiz`, em `calculo/numerico.py`, linhas 41 a 98, amplia o intervalo até que a função mude de sinal e depois aplica bisseção. Não precisa de derivada, não depende de chute inicial e só termina quando a função fica abaixo de 0,0000000001 ou o intervalo fica menor que 0,0000000001 em termos relativos. Cada iteração faz uma única avaliação da geometria.

Em seção fechada, a vazão cresce até um pico e diminui perto do topo, e o tirante não passa do diâmetro. Nesse caso, o pico é localizado por busca ternária, a raiz é procurada no trecho crescente, e a vazão acima da capacidade é recusada com mensagem. Antes, o intervalo era ampliado sem limite, e um caso sem solução devolvia tirante de 1,2 × 10²⁴ m, valor que a geometria travava no diâmetro.

A bisseção perde a convergência quadrática de Newton em problemas bem comportados, e por isso precisa de mais iterações. Neste caso, cada iteração é muito mais barata que a anterior, que fazia três avaliações de geometria em `Decimal` e uma divisão de números de 50 dígitos. Na comparação entre as duas versões, o tempo por solução caiu de 0,66 ms para 0,12 ms, ganho de 5,7 vezes, considerando as 204 soluções de conferência executadas por inteiro em cada versão.

O ponto flutuante de precisão dupla entrega de 15 a 16 dígitos significativos, muito acima do necessário para medidas de campo. A conferência contra uma bisseção em `Decimal` de 50 dígitos, feita em `testes/precisao.py`, encontrou erro relativo abaixo de 0,00000001 no tirante, e a vazão refeita a partir do tirante novo erra menos de 2 × 10⁻¹⁰ nos casos de seção fechada.

### De onde veio a conclusão

A troca não partiu de preferência por uma biblioteca ou de comparação externa. A conclusão veio de quatro passos registrados nesta versão.

1. A comparação em seção circular de 1,0 m mostrou tirante de 1,0 m devolvido para qualquer vazão pedida.
2. A leitura do código antigo localizou a interrupção do laço por derivada nula, sem conferência de convergência.
3. A medição de tempo mostrou que o método antigo era 5,7 vezes mais lento por solução.
4. A conferência contra referência em `Decimal` e os 282 casos dos quatro métodos confirmaram que o resultado novo reproduz a vazão de entrada.

## Comparação com a versão anterior

A versão 2.9.5 foi preservada na branch `v2.9.5`, e as duas versões foram executadas em pastas de trabalho separadas, fora do repositório. Cada uma resolveu as mesmas 204 soluções, com os quatro métodos, as oito seções e cada incógnita, e 1.839 grandezas foram comparadas.

Nenhuma grandeza passou da tolerância de 0,000001. A vazão coincidiu até 3,2 × 10⁻¹⁶, uma diferença na décima sexta casa decimal, e a maior diferença relativa ficou em 5,8 × 10⁻⁷, no número de Froude.

| Grandeza | Comparações | Acima de 0,000001 | Maior diferença |
|---|---|---|---|
| Vazão | 204 | 0 | 3,2 × 10⁻¹⁶ |
| Tirante | 204 | 0 | 2,3 × 10⁻⁷ |
| Base menor | 84 | 0 | 7,2 × 10⁻¹⁰ |
| Diâmetro | 72 | 0 | 1,1 × 10⁻⁹ |
| Largura do topo | 51 | 0 | 1,9 × 10⁻⁷ |
| Declividade | 204 | 0 | 6,5 × 10⁻¹⁶ |
| Velocidade | 204 | 0 | 4,6 × 10⁻⁷ |
| Área molhada | 204 | 0 | 4,6 × 10⁻⁷ |
| Perímetro molhado | 204 | 0 | 2,3 × 10⁻⁷ |
| Raio hidráulico | 204 | 0 | 2,3 × 10⁻⁷ |
| Número de Froude | 204 | 0 | 5,8 × 10⁻⁷ |

A única diferença de campo está no diâmetro devolvido pelo Bazin em seção aberta. A versão antiga copiava a base para o campo `D`, e a nova deixa zero. Esse valor não entra em nenhuma conta, e a diferença não altera o resultado.

O defeito do tirante continua reproduzível na versão antiga. Em seção circular com diâmetro de 1,0 m, o chute inicial coincide com o topo, e a versão antiga devolve 1,0 m para qualquer vazão pedida. A vazão refeita a partir desse tirante erra entre 2,3% e 411%. A versão nova devolve o tirante correto, e a vazão refeita coincide com a pedida.

| Tirante pedido | Tirante antigo | Tirante novo | Erro antigo | Erro novo |
|---|---|---|---|---|
| 0,30 m | 1,00 m | 0,30 m | 411% | 4,0 × 10⁻⁸ % |
| 0,50 m | 1,00 m | 0,50 m | 100% | 1,6 × 10⁻⁸ % |
| 0,60 m | 1,00 m | 0,60 m | 49% | 2,4 × 10⁻⁹ % |

A comparação completa, com os valores testados de cada caso, está em [Comparação entre versões](comparacao-versoes.md).

## Testes

As mudanças de cálculo são conferidas por dois scripts versionados em `testes/`, sem abrir a interface gráfica.

O `conferencia.py` cobre 282 soluções, com os quatro métodos, as oito seções e cada incógnita, incluindo vazão, tirante, base, diâmetro, largura do topo, coeficiente, declividade e velocidade. Cada solução é comparada com o valor de referência, e a divergência relativa precisa ficar abaixo de 0,000001.

O `precisao.py` reúne 799 verificações. O tirante de Manning é comparado com uma bisseção em `Decimal` de 50 dígitos, os quatro métodos são confrontados entre si quando os coeficientes os tornam equivalentes, a geometria das oito seções é conferida contra fórmulas fechadas, e área, perímetro, raio hidráulico, velocidade e Froude são verificados em cada resultado. O script também confere a vazão refeita a partir do tirante encontrado, os limites de vazão pequena e grande e a monotonia dos canais abertos.

O `pyflakes` não aponta avisos no código. A compilação no GitHub Actions executa o `conferencia.py` e o `precisao.py` antes do PyInstaller, e uma falha interrompe a compilação. Nenhum dos dois abre a interface, e por isso o resultado não depende de sessão gráfica.

## Compilação e publicação

O `compilar.py` passou a gerar o nome versionado `HidrON_v2.9.6.exe` e a guardar o ambiente e os arquivos temporários em `.build`, na raiz do projeto. A compilação local exige Python 3.12, porque em 3.15 o executável encerra com violação de acesso. O GitHub Actions passou a usar as ações em Node 24, com `checkout` v7, `setup-python` v7, `upload-artifact` v7 e `action-gh-release` v3. A compilação roda a cada envio, e o executável é anexado à versão publicada quando uma tag `v*` é enviada. A versão 2.9.6 está publicada com o arquivo `HidrON_v2.9.6.exe`, de 41,3 MB. O repositório passou a ser público.

## Versão 2.9.7

A versão 2.9.7 não altera o cálculo. O desenho da seção ficou mais leve e o redimensionamento da janela deixou de repintar a área gráfica a cada evento.

### Redesenho da seção

A malha de papel milimetrado era composta por 1.575 retângulos de um pixel, em um canvas de 900 x 700 pontos. Passou a ser desenhada por 80 linhas pontilhadas, uma por coluna e uma por linha. A contagem de itens do canvas caiu de cerca de 1.660 para 139, e o tempo gasto apenas na malha caiu de 19,4 ms para 1,2 ms. Um redesenho completo ficou em 6,8 ms.

### Redimensionamento

O evento `<Configure>` chamava o desenho diretamente, uma vez por evento. Agora o evento é agrupado pelo mesmo atraso de 60 ms usado na digitação, e tamanhos repetidos são ignorados. A janela pode ser arrastada sem dezenas de repinturas por segundo.

### Painel de entradas

Os campos do painel esquerdo eram criados sem empacotamento e apareciam apenas depois do primeiro redesenho. Como o painel era reempacotado a cada desenho, a largura oscilava, um novo evento `<Configure>` era disparado e o ciclo se repetia, deixando a janela sem os campos.

A montagem passou a empacotar o painel ao final da construção da interface, e o reempacotamento só ocorre quando o conjunto de campos visíveis muda. A janela também passou a ser dimensionada pelo tamanho da tela, com margem e centralização. A correção foi aplicada depois da publicação do binário 2.9.7 e está presente na branch `main`.

### Conferência

Os 282 casos do `conferencia.py` e as 799 verificações do `precisao.py` continuam aprovados. Nenhuma rotina de cálculo foi alterada. A versão 2.9.7 é publicada com o arquivo `HidrON_v2.9.7.exe`.

## Versão 2.9.8

A versão 2.9.8 também não altera o cálculo. O ganho está na abertura do programa, no tamanho do executável e no acesso à documentação.

### Abertura

A importação do `fpdf` foi movida da carga da janela para o momento da exportação. A importação de `interface/janela.py` caiu de 1,35 s para 0,19 s, e cerca de 1,2 s deixaram de ser pagos em cada abertura, porque o `fpdf` carrega junto o `fontTools` e o Pillow.

### Desenho sem laço contínuo

A limpeza dos campos ocultos acionava o `trace` das variáveis e agendava um novo desenho a cada 60 ms, mesmo com a janela parada. Uma marca de silêncio durante a limpeza interrompeu o ciclo. A malha e as divisórias do canvas passaram a formar a camada `grade`, criada uma vez por forma e tamanho, e cada tecla substitui apenas a camada `secao`. As janelas de Manning e de tabelas de referência são criadas na primeira abertura e reaproveitadas.

### Compilação

A compilação passou a usar `--optimize 1` e a excluir os módulos que o programa não carrega. O `unittest` foi retirado da lista, porque `fpdf/sign.py` importa `unittest.mock` e a exclusão fazia a geração do relatório falhar. O executável ficou menor e a análise do PyInstaller, mais curta.

### Relatório

O diálogo de salvamento propõe o nome `HidrON_relatorio_DD-MM-AAAA_HH-MM-SS.pdf`, com a data e a hora do dia, e o rodapé do PDF registra a hora com segundos.

### Ajuda

O menu Ajuda passou a ter o item Resumo do Projeto, com um resumo do README e três atalhos para o GitHub: página do projeto, README e download do executável.

### Conferência

Os 282 casos do `conferencia.py` e as 799 verificações do `precisao.py` continuam aprovados. A versão 2.9.8 é publicada com o arquivo `HidrON_v2.9.8.exe`.
