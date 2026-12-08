# Comparação entre versões

As versões 2.9.5, 2.9.6, 2.9.7, 2.9.8 e 2.9.9 foram comparadas com as mesmas entradas. A 2.9.5 e a 2.9.6 foram executadas lado a lado, com 204 soluções em cada uma e 1.839 grandezas confrontadas. A 2.9.7, a 2.9.8 e a 2.9.9 foram comparadas por diferença de código entre as tags e pela mesma bateria de testes.

## O erro da 2.9.5

O caso mais simples usa Manning em uma seção circular com diâmetro de 1 m, rugosidade 0,013, declividade 0,001 e vazão de 0,509377 m³/s. O tirante correto é 0,600 m, e a 2.9.5 devolve 1,000 m, o tubo cheio.

O laço do tirante partia de um chute fixo de 1,0 m e aproximava a derivada por diferença finita. Nas seções fechadas, a geometria trava o tirante no topo do tubo, o chute já começava nesse limite e a derivada resultava em zero. O laço era interrompido e o chute era gravado como resposta, sem conferência da função objetivo.

**Tabela 1.** Tirante devolvido e vazão refeita.

| Método | Seção | Vazão pedida | Tirante 2.9.5 | Erro 2.9.5 | Tirante correto |
|---|---|---:|---:|---:|---:|
| Manning | Circular | 0,509377 | 1,000 | 49% | 0,600 |
| Manning | Ferradura | 0,422460 | 1,000 | 80% | 0,700 |
| Bazin | Circular | 0,547132 | 1,000 | 50% | 0,600 |
| Bazin | Ferradura | 0,460011 | 1,000 | 78% | 0,700 |
| Chézy | Circular | 0,450918 | 1,000 | 52% | 0,600 |
| Chézy | Ferradura | 0,394348 | 1,000 | 73% | 0,700 |
| Kazemipour | Circular | 0,511885 | 0,001 | 100% | 0,600 |
| Kazemipour | Ferradura | 0,430726 | 0,001 | 100% | 0,700 |

## A correção

A 2.9.6 trocou Newton por bisseção com ampliação de intervalo, em `calculo/numerico.py`. A rotina não usa derivada e não depende de chute inicial. Em seção fechada, o pico da vazão é localizado por busca ternária, e a vazão acima da capacidade é recusada com mensagem.

**Tabela 2.** Divergência entre as versões.

| Grandeza ou medida | 2.9.5 ↔ 2.9.6 | 2.9.6 ↔ 2.9.7 | 2.9.7 ↔ 2.9.8 | 2.9.8 ↔ 2.9.9 |
|---|---:|---:|---:|---:|
| Vazão, 204 casos | 3,2 × 10⁻¹⁶ | 0 | 0 | 0 |
| Tirante em seção aberta | 2,3 × 10⁻⁷ | 0 | 0 | 0 |
| Tirante em seção fechada | erro de 49% a 100% na 2.9.5 | 0 | 0 | 0 |
| Tempo por solução | 0,66 ms para 0,12 ms | 0,12 ms | 0,12 ms | 0,12 ms |

O caso circular de Manning é reproduzido pela chamada a seguir, e a 2.9.6 devolve 0,6.

```python
SolucionadorManning.resolver(
    forma="Circular", calc_var="y", Q=0.509377, y=None,
    b=0.0, n=0.013, I=0.001, lamb=0.0, D=1.0)
```

A conferência completa é repetida por `python testes/conferencia.py`, com 282 soluções, e por `python testes/precisao.py`, com 799 verificações, incluindo a comparação com uma bisseção em `Decimal` de 50 dígitos.

## Mudanças sem efeito no cálculo

| Versão | Alteração | Módulos de cálculo |
|---|---|---|
| 2.9.6 | Bisseção no lugar de Newton, correções de interface e de laudo | alterados |
| 2.9.7 | Malha com 80 linhas, redimensionamento agrupado, painel empacotado | sem diferença |
| 2.9.8 | Carga tardia do fpdf, camada `grade`, janelas reaproveitadas, ajuda nova, compilação enxuta | sem diferença |
| 2.9.9 | Exclusão de `temp_remanso.png` ao final da geração do laudo | sem diferença |

## Conclusão

A troca do `Decimal` pela bisseção eliminou uma falha que já existia: o tirante das seções fechadas deixava de ser encontrado pela 2.9.5. Nas seções abertas, o tirante coincidiu nas duas versões. Nas fechadas, a versão nova é a única que devolve resultado compatível com a vazão de entrada, com erro inferior a 2 × 10⁻¹⁰.

As versões 2.9.7, 2.9.8 e 2.9.9 preservam o motor da 2.9.6, e nenhum número do laudo foi alterado. A versão 2.9.9 corresponde à tag `v2.9.9` e à `main`.
