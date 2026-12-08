# Mudanças da versão 2.9.6

## Organização

As pastas `motor_calculo` e `inteligencia` passaram a se chamar `calculo` e `normas`. Os arquivos ganharam nomes curtos e diretos: `janela.py`, `desenho.py`, `painel.py`, `geometria.py`, `pdf.py`, `graficos.py`, `base.py`, `tabelas.py` e `laudo.py`. Todos os imports foram atualizados, e a estrutura passou a ser a mesma descrita no [relatório](docs/relatorio.md).

## Correções

As chamadas da interface passaram a usar argumentos nomeados, e com isso a troca de posição entre parâmetros foi eliminada. O diâmetro `D` passou a ser enviado aos métodos de Bazin, Chézy e Kazemipour. Os quatro métodos passaram a devolver a chave `coef`, e o painel mostra o nome correto do coeficiente de cada um. No laudo, o diâmetro `D` passou a aparecer nas seções fechadas, a ordem dos alertas de velocidade foi corrigida e o nome "Chézy" foi acentuado. A capacidade `Q_max` passou a ser calculada com o tirante e a dimensão corretos, e o `Z_real` das seções fechadas passou a usar `D`. O tooltip deixou de usar `bbox("insert")`, que falhava em alguns casos. A versão 2.9.6 passou a aparecer no menu Sobre e no rodapé.

## Desempenho

O motor de cálculo foi reescrito em ponto flutuante. O `Decimal` de 50 dígitos e a derivada numérica foram substituídos por busca de raiz por bisseção, concentrada em `calculo/numerico.py`. A pasta `calculo/` caiu de 39,4 KB para 23,2 KB. A importação dos módulos caiu de 3,97 s para 1,64 s, depois da remoção do sympy, que era importado em três arquivos e nunca usado, e do carregamento do matplotlib apenas na exportação e no remanso. O redesenho da área do desenho é agrupado a cada 60 ms, e os cinco JSON são lidos uma vez por sessão.

## Testes

As mudanças de cálculo são conferidas por três scripts versionados em `testes/`.

O `conferencia.py` cobre 171 soluções, com os quatro métodos, as oito seções e cada incógnita, incluindo vazão, tirante, base, diâmetro, largura do topo, coeficiente, declividade e velocidade. Cada solução é comparada com o valor de referência, e a divergência relativa precisa ficar abaixo de 0,000001.

O `precisao.py` reúne 513 verificações. O tirante de Manning é comparado com uma bisseção em `Decimal` de 50 dígitos, os quatro métodos são confrontados entre si quando os coeficientes os tornam equivalentes, a geometria das oito seções é conferida contra fórmulas fechadas, e área, perímetro, raio hidráulico, velocidade e Froude são verificados em cada resultado. O script também confere a vazão refeita a partir do tirante encontrado, os limites de vazão pequena e grande e a monotonia dos canais abertos.

O `interface.py` abre a janela, repete 11 cenários e compara 165 valores com a chamada direta ao motor, sem divergência. A altura real, a capacidade e o regime também são verificados.

O `pyflakes` não aponta avisos no código. A compilação no GitHub Actions executa o `conferencia.py` e o `precisao.py` antes do PyInstaller, e uma falha interrompe a compilação.

## Compilação e publicação

O `compilar.py` passou a gerar o nome versionado `HidrON_v2.9.6.exe` e a guardar o ambiente e os arquivos temporários em `.build`, na raiz do projeto. A compilação local exige Python 3.12, porque em 3.15 o executável encerra com violação de acesso. O GitHub Actions passou a usar as ações em Node 24, com `checkout` v7, `setup-python` v7, `upload-artifact` v7 e `action-gh-release` v3. A compilação roda a cada envio, e o executável é anexado à versão publicada quando uma tag `v*` é enviada. A versão 2.9.6 está publicada com o arquivo `HidrON_v2.9.6.exe`, de 41,3 MB. O repositório passou a ser público.

## Documentação

O relatório foi enxugado, com a explicação das pastas `calculo` e `normas` mais detalhada, o diagrama de módulos atualizado com o `numerico.py` e o inventário refeito, com 39 arquivos e 565,9 KB. O README agora abre com a seção "O que esse programa faz", traz o link direto para o executável e reúne os documentos em tópicos. A seção de divulgação saiu do relatório e ficou apenas no README.
