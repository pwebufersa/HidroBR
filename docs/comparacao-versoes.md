# Comparação de versões

HidrON 2.9.5 e 2.9.6, com as mesmas entradas. As duas versões foram executadas lado a lado para verificar se as mudanças de cálculo alteraram algum resultado. A conferência também localiza a linha exata do erro que existia na versão antiga.

As fórmulas não mudaram. A vazão calculada pelas quatro equações coincidiu até 3,2 × 10⁻¹⁶, uma diferença na décima sexta casa decimal. O que mudou foi o modo de encontrar o tirante: a versão antiga **devolvia o chute inicial de 1,0 m** quando a derivada numérica zerava, e a vazão refeita errava entre 2,3% e 411%.

## Como a conferência foi feita

As duas versões foram carregadas em pacotes separados, fora do repositório, e receberam o mesmo conjunto de entradas. Foram cobertas as oito seções, os quatro métodos e cada incógnita, com a vazão de referência calculada pela própria seção. Ao todo, foram resolvidas 204 soluções em cada versão, e 1.839 grandezas foram comparadas, sem falha de execução.

A conferência foi dividida em dois níveis. No primeiro, a vazão foi calculada pela fórmula de cada método, sem inversão, para verificar se as equações permaneceram iguais. No segundo, cada incógnita foi resolvida numericamente a partir de uma vazão fixa, para verificar se a busca de raiz produzia o mesmo resultado.

> O tirante é a única grandeza que depende do processo iterativo. As demais incógnitas são obtidas por álgebra direta, e por isso funcionam como controle da fórmula. A vazão, a declividade, o coeficiente, a base e o diâmetro coincidiram nas duas versões.

## Onde estava o erro

O caso mais simples de reproduzir usa Manning em uma seção circular com diâmetro de 1 m, rugosidade 0,013, declividade 0,001 e vazão de 0,509377 m³/s. O tirante correto é 0,600 m. A versão 2.9.5 devolve 1,000 m, que corresponde ao tubo cheio.

O defeito está no laço do tirante em `motor_calculo/manning.py`. O chute inicial é fixo em 1,0 m, na linha 70. A derivada é aproximada por diferença finita com passo de 0,00001, nas linhas 84 a 90. Quando a derivada resulta em zero, a linha 91 interrompe o laço, e a linha 94 grava o chute inicial como resposta, sem conferir se a função objetivo chegou perto de zero.

```python
 70:  y_atual = Decimal('1.0')
 ...
 82:  if abs(funcao_obj) < cls.TOLERANCIA: break
 84:  dy = Decimal('1e-5')
 85:  A_dy, P_dy, _ = GeometriaCanal.calcular(forma, float(y_atual + dy), float(dim_base), float(lamb))
 ...
 90:  derivada = (funcao_obj_dy - funcao_obj) / dy
 91:  if derivada == 0: break
 93:  y_atual = max(y_atual - (funcao_obj / derivada), Decimal('0.0001'))
 94:  y = y_atual
```

A causa da derivada nula está na geometria. Em `motor_calculo/geometrias.py`, linhas 24 a 28, o tirante é limitado à geratriz superior do tubo.

```python
 24:  def _tirante_efetivo(cls, y, altura_maxima):
 25:
 26:      if y >= altura_maxima:
 27:          return altura_maxima - cls._epsilon_dimensional(altura_maxima)
 28:      return y
```

Com o diâmetro de 1,0 m e o chute em 1,0 m, o ponto de partida já está no topo. A função calculada em `y` e em `y + 0,00001` recebe o mesmo tirante efetivo, e a diferença finita resulta em zero. O laço para na linha 91 e devolve 1,0 m. No Kazemipour e no ovoide, o chute é empurrado para o limite inferior, e o tirante devolvido fica em 0,001 m.

O mesmo padrão aparece nos outros três arquivos.

**Tabela 1.** Chute inicial e interrupção por derivada nula na versão antiga.

| Arquivo | Chute inicial | Interrupção | Resposta sem conferência |
|---|---:|:---:|---:|
| `motor_calculo/manning.py` | linha 70 | linha 91 | linha 94 |
| `motor_calculo/bazin.py` | linha 82 | linha 109 | linha 114 |
| `motor_calculo/chezy.py` | linha 63 | linha 83 | linha 85 |
| `motor_calculo/kazemipour.py` | linha 66 | linha 91 | linha 94 |

### Os valores testados

Na tabela, a vazão pedida é a mesma nas duas versões. O erro é calculado pela vazão refeita a partir do tirante devolvido, dividida pela vazão pedida. Um erro de 49% significa que o tirante encontrado produz menos da metade da vazão solicitada.

**Tabela 2.** Tirante devolvido e vazão refeita em cada versão.

| Método | Seção | Vazão pedida | Tirante 2.9.5 | Erro 2.9.5 | Tirante correto | Erro 2.9.6 |
|---|---|---:|---:|---:|---:|---:|
| Manning | Circular | 0,509377 | 1,000 | 49% | 0,600 | 2,4 × 10⁻⁹ % |
| Manning | Ferradura | 0,422460 | 1,000 | 80% | 0,700 | 1,2 × 10⁻⁸ % |
| Bazin | Circular | 0,547132 | 1,000 | 50% | 0,600 | 6,2 × 10⁻⁹ % |
| Bazin | Ferradura | 0,460011 | 1,000 | 78% | 0,700 | 1,1 × 10⁻⁸ % |
| Chézy | Circular | 0,450918 | 1,000 | 52% | 0,600 | 2,4 × 10⁻⁹ % |
| Chézy | Ferradura | 0,394348 | 1,000 | 73% | 0,700 | 1,1 × 10⁻⁸ % |
| Kazemipour | Circular | 0,511885 | 0,001 | 100% | 0,600 | 1,1 × 10⁻⁹ % |
| Kazemipour | Ferradura | 0,430726 | 0,001 | 100% | 0,700 | 1,3 × 10⁻⁸ % |

### Como repetir o caso

O caso circular de Manning é reproduzido pela chamada a seguir, com os mesmos argumentos usados pelo programa. Na versão 2.9.6, o campo `y` retorna 0,6. Na versão 2.9.5, retorna 1,0.

```python
SolucionadorManning.resolver(
    forma="Circular", calc_var="y", Q=0.509377, y=None,
    b=0.0, n=0.013, I=0.001, lamb=0.0, D=1.0)
```

A conferência completa é repetida por `python testes/conferencia.py` e `python testes/precisao.py`. O primeiro cobre 282 soluções e o segundo reúne 799 verificações, incluindo a comparação do tirante com uma bisseção em `Decimal` de 50 dígitos, a vazão refeita e a geometria das oito seções.

## A correção aplicada

A versão 2.9.6 trocou Newton com derivada numérica por bisseção com ampliação de intervalo, em `calculo/numerico.py`, linhas 41 a 98. A rotina não usa derivada, não depende de chute inicial e só termina quando a função fica abaixo de 0,0000000001 ou o intervalo fica menor que 0,0000000001 em termos relativos. Em seção fechada, o pico da vazão é localizado por busca ternária, e a vazão acima da capacidade é recusada com mensagem, em vez de devolver um tirante impossível.

**Versão antiga**

```python
 70:  y_atual = Decimal('1.0')
 71:  for _ in range(50):
 ...
 82:      if abs(f) < 1e-8: break
 84:      dy = Decimal('1e-5')
 90:      derivada = (f_dy - f) / dy
 91:      if derivada == 0: break
 93:      y_atual = max(y_atual - f / derivada,
 94:                   Decimal('0.0001'))
 94:  y = y_atual
```

**Versão 2.9.6**

```python
 41:  def resolver_raiz(funcao, ..., limite=None):
 42:      ...
 49:      f_minimo = funcao(minimo)
 50:      if f_minimo == 0: return minimo
 53:      for _ in range(40):
 54:          minimo *= 0.1
 ...
 61:      if limite is not None:
 64:          esquerda, direita = minimo, limite
 65:          for _ in range(60):
 66:              terco = (direita - esquerda) / 3.0
 ...
 73:          if funcao(pico) < 0: raise ValueError(...)
 78:      else:
 80:          for _ in range(80):
 81:              if funcao(maximo) >= 0: break
 82:              maximo *= 2
 ...
 89:      for _ in range(max_iter):
 90:          meio = 0.5 * (minimo + maximo)
 92:          if abs(f_meio) < tolerancia: return meio
```

A bisseção perde a convergência quadrática de Newton em problemas bem comportados, e por isso precisa de mais iterações. Neste caso, cada iteração é muito mais barata, porque faz uma única avaliação da geometria em ponto flutuante, e não três avaliações em `Decimal` de 50 dígitos. Na comparação, o tempo por solução caiu de 0,66 ms para 0,12 ms.

**Tabela 3.** Tempo por solução nas 204 soluções de conferência.

| Versão | Tempo por solução | Ganho |
|---|---:|---:|
| 2.9.5, Newton com `Decimal` | 0,66 ms | Referência |
| 2.9.6, bisseção em ponto flutuante | 0,12 ms | 5,7 vezes |

## Resultado numérico

As fórmulas diretas produziram a mesma vazão nas duas versões. A maior diferença foi de 3,2 × 10⁻¹⁶, valor compatível com o arredondamento de ponto flutuante. As incógnitas obtidas por álgebra direta também coincidiram. Nenhuma grandeza passou da tolerância de 0,000001.

**Tabela 4.** Divergência entre as versões, por grandeza.

| Grandeza | Comparações | Acima de 0,000001 | Maior diferença | Situação |
|---|---:|---:|---:|---|
| Vazão | 204 | 0 | 3,2 × 10⁻¹⁶ | Idêntica |
| Tirante | 204 | 0 | 2,3 × 10⁻⁷ | Equivalente |
| Base menor | 84 | 0 | 7,2 × 10⁻¹⁰ | Equivalente |
| Diâmetro | 72 | 0 | 1,1 × 10⁻⁹ | Equivalente |
| Largura do topo | 51 | 0 | 1,9 × 10⁻⁷ | Equivalente |
| Declividade | 204 | 0 | 6,5 × 10⁻¹⁶ | Idêntica |
| Velocidade | 204 | 0 | 4,6 × 10⁻⁷ | Equivalente |
| Área molhada | 204 | 0 | 4,6 × 10⁻⁷ | Equivalente |
| Perímetro molhado | 204 | 0 | 2,3 × 10⁻⁷ | Equivalente |
| Raio hidráulico | 204 | 0 | 2,3 × 10⁻⁷ | Equivalente |
| Froude | 204 | 0 | 5,8 × 10⁻⁷ | Equivalente |

A única diferença de campo ocorre no diâmetro devolvido pelo Bazin em seção aberta. A versão antiga copiava a base para o campo `D`, e a nova deixa zero. O valor não entra em nenhuma conta.

## Mudanças entre as versões

**Tabela 5.** Alterações aplicadas na versão 2.9.6.

| Aspecto | Versão 2.9.5 | Versão 2.9.6 |
|---|---|---|
| Estrutura de pastas | `motor_calculo` e `inteligencia` | `calculo` e `normas` |
| Aritmética do motor | `Decimal` com 50 dígitos, Newton com derivada numérica | Ponto flutuante de precisão dupla, bisseção em `numerico.py` |
| Diâmetro nas seções fechadas | Não repassado a Bazin, Chézy e Kazemipour | Repassado aos três métodos |
| Retorno dos métodos | Chaves diferentes, como `n`, `gamma_bazin` e `C_chezy` | Chave `coef` nos quatro métodos, com o nome correto no painel |
| Capacidade | `Q_max` com dimensão e tirante trocados | `Q_max` com a geometria correta, e vazão acima da capacidade recusada com mensagem |
| Laudo | Diâmetro ausente nas seções fechadas, alertas de velocidade fora de ordem, nome sem acento | Diâmetro incluído, ordem corrigida, nome acentuado |
| Interface | Tooltip com `bbox("insert")`, versão antiga no menu | Tooltip corrigido, versão 2.9.6 no menu Sobre e no rodapé |
| Desempenho | Importação de 3,97 s e pasta `calculo/` com 39,4 KB | Importação de 1,64 s e pasta com 24,7 KB |
| Testes | Sem testes versionados | 282 soluções, 3 alertas e 799 verificações de precisão |
| Compilação | `HidrON.exe`, ações em Node 20 | `HidrON_v2.9.6.exe`, cache em `.build`, ações em Node 24 |

## Conclusão

As mudanças de cálculo não introduziram erro. As fórmulas permaneceram iguais, como mostram as 204 comparações de vazão, e as incógnitas resolvidas por álgebra direta coincidiram até o limite de arredondamento. A troca do `Decimal` pela bisseção eliminou uma falha que já existia: o tirante das seções fechadas deixava de ser encontrado pela versão anterior.

Nas seções abertas, o tirante coincidiu nas duas versões. Nas seções fechadas, a versão nova é a única que devolve um resultado compatível com a vazão de entrada, com erro inferior a 2 × 10⁻¹⁰ nos casos de seção fechada.

---

Conferência executada fora do repositório, com as duas versões carregadas em pacotes separados. A versão anterior corresponde à branch `v2.9.5`, preservada no repositório, e a versão nova corresponde à `main`. Relatório do projeto HidrON, UFERSA, Campus Angicos.
