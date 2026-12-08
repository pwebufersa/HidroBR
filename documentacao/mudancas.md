# Mudanças das versões 2.9.6, 2.9.7, 2.9.8 e 2.9.9

## Versão 2.9.6

### Organização

As pastas `motor_calculo` e `inteligencia` passaram a se chamar `calculo` e `normas`, e os arquivos ganharam nomes curtos: `janela.py`, `desenho.py`, `painel.py`, `geometria.py`, `pdf.py`, `graficos.py`, `base.py`, `tabelas.py` e `laudo.py`.

### Correções

As chamadas da interface passaram a usar argumentos nomeados. O diâmetro `D` passou a ser enviado aos métodos de Bazin, Chézy e Kazemipour. Os quatro métodos devolvem a chave `coef`. No laudo, o diâmetro passou a aparecer nas seções fechadas, a ordem dos alertas foi corrigida e o nome "Chézy" foi acentuado. A capacidade `Q_max` passou a usar o tirante e a dimensão corretos. O tooltip deixou de usar `bbox("insert")`. A versão passou a aparecer no menu Sobre e no rodapé.

### Cálculo

O motor foi reescrito em ponto flutuante. O `Decimal` de 50 dígitos e a derivada numérica foram substituídos por bisseção com ampliação de intervalo, em `calculo/numerico.py`. O tempo por solução caiu de 0,66 ms para 0,12 ms, e a importação dos módulos caiu de 3,97 s para 1,64 s com a remoção do sympy.

## Versão 2.9.7

A versão 2.9.7 não altera o cálculo.

- A malha do desenho passou de 1.575 retângulos para 80 linhas pontilhadas, e o redesenho completo ficou em 6,8 ms.
- O evento de redimensionamento passou a ser agrupado por 60 ms.
- O painel de entradas passou a ser empacotado ao final da montagem, o que acabou com o ciclo de `<Configure>`.
- A janela passou a ser dimensionada pelo tamanho da tela.
- O nome do executável e a versão exibida foram atualizados.

## Versão 2.9.8

A versão 2.9.8 também não altera o cálculo.

- A carga do `fpdf` foi movida para a exportação, e a importação de `interface/janela.py` caiu de 1,35 s para 0,19 s.
- O laço de redesenho contínuo foi eliminado com uma marca de silêncio durante a limpeza dos campos ocultos.
- A malha do canvas passou a ser a camada `grade`, criada uma vez, e cada tecla substitui apenas a camada `secao`.
- As janelas de Manning e de tabelas de referência são criadas na primeira abertura e reaproveitadas.
- A compilação passou a usar `--optimize 1` e exclusões de módulos não carregados. O `unittest` foi retirado da lista, porque `fpdf/sign.py` importa `unittest.mock`.
- O menu Ajuda ganhou o Resumo do Projeto, com atalhos para o GitHub.
- O diálogo de salvamento propõe `HidroBR_relatorio_DD-MM-AAAA_HH-MM-SS.pdf`, e o rodapé do PDF registra a hora com segundos.

## Versão 2.9.9

A versão 2.9.9 não altera o cálculo. O título da janela passou a exibir a versão, que já aparecia no menu Sobre e no rodapé, e as três referências vêm da mesma constante em `interface/janela.py`. O laudo já apagava `temp_e.png` e `temp_c.png` ao final da geração, e a imagem do remanso permanecia na pasta de trabalho. A exclusão passou a cobrir `temp_remanso.png`, e a referência guardada na janela é limpa junto, para que um segundo laudo não tente ler o arquivo removido. A malha do desenho recebeu um tom mais próximo do fundo, o que devolve a discrição da 2.9.5 sem voltar aos 1.575 retângulos.

A compilação passou a tratar `.build` como cache permanente, a pular a recompilação quando o executável já está atualizado, a usar `--optimize 2` e a excluir módulos de teste e de interface gráfica não usados. A malha do desenho recebeu um tom mais próximo do fundo, o que devolve a discrição da 2.9.5 sem voltar aos 1.575 retângulos.

O programa passou a se chamar HidroBR, e o repositório foi renomeado para `HidroBR`. A nova identificação aparece no título da janela, no menu Ajuda, no rodapé, no nome do executável, nos laudos exportados e na documentação. O título registrado no INPI permanece Hidro-BR, como consta do certificado.

## Método de cálculo

A versão anterior resolvia a incógnita por Newton-Raphson sobre valores `Decimal` de 50 dígitos, com chute inicial fixo em 1,0 m e derivada aproximada por diferença finita. Nas seções fechadas, a geometria trava o tirante no topo do tubo, o chute já começava nesse limite, a derivada resultava em zero e o laço devolvia o chute como resposta. A vazão refeita errava entre 2,3% e 411%.

A `resolver_raiz`, em `calculo/numerico.py`, amplia o intervalo até a mudança de sinal e aplica bisseção, sem derivada e sem chute inicial. Em seção fechada, o pico da vazão é localizado por busca ternária, e a vazão acima da capacidade é recusada com mensagem. A precisão de 15 a 16 dígitos do ponto flutuante é suficiente para medidas de campo, e a conferência em `testes/precisao.py` encontrou erro relativo abaixo de 0,00000001 no tirante.

## Conferência

Os 282 casos do `conferencia.py` e as 799 verificações do `precisao.py` estão aprovados nas três versões. Nenhuma fórmula foi alterada desde a 2.9.6. A versão 2.9.9 é publicada com o arquivo `HidroBR_v2.9.9.exe`.
