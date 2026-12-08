# HidrON

**Cálculo, verificação e laudo de condutos livres.**

## O que é o programa

O HidrON é um programa para Windows, distribuído em um único arquivo, sem instalação. Ele calcula o escoamento da água em canais, galerias e tubos que trabalham com superfície livre. A seção é escolhida, as medidas conhecidas são informadas, e o programa devolve a grandeza que faltava, com desenho, gráficos, alertas e laudo em PDF.

Quatro métodos de cálculo são usados: Manning, Bazin, Chézy e Kazemipour. Oito formas de seção são atendidas: retangular, trapezoidal, triangular, circular, sarjeta, parabólica, ferradura e ovoide. Os alertas seguem a ABNT NBR 9649, a ABNT NBR 10844 e o Manual de Hidráulica de Azevedo Netto.

## Registro no INPI

O programa está registrado no Instituto Nacional da Propriedade Industrial, sob o título Hidro-BR, em nome da UFERSA.

| Campo | Valor |
|---|---|
| Processo | BR512026011031-9 |
| Título | Hidro-BR |
| Titular | Universidade Federal Rural do Semi-Árido, UFERSA |
| Criação | 20/06/2026 |
| Publicação | 05/08/2026 |
| Expedição | 24/11/2026 |
| Vigência | 50 anos a partir de 1º de janeiro de 2027 |
| Linguagem | Python |

O pedido foi conduzido em nome da Universidade, e o certificado acompanha o repositório em [docs/registro-inpi-hidro-br.pdf](docs/registro-inpi-hidro-br.pdf). Entre a criação e a expedição do certificado passaram-se cinco meses.

## Autoria

- Bruno da Silva de Souza Oliveira, aluno do curso de Engenharia Civil, autor do programa.
- Osvaldo Nogueira de Sousa Neto, professor orientador.
- Francisco de Assis Pereira Vasconcelos de Arruda (Xico), professor orientador.

O desenvolvimento foi feito na UFERSA, Campus Angicos, na área de Hidrologia. A titularidade do registro pertence à Universidade.

## Como o projeto pode ser utilizado

- No ensino de Hidrologia e de Hidráulica, em sala de aula e em trabalhos de dimensionamento.
- Em prefeituras, no apoio a projetos de drenagem, saneamento e irrigação.
- Em escritórios de engenharia, na conferência de seções e na emissão de laudos.
- Como base para outros programas, porque o motor de cálculo não depende da interface.

## Baixar o programa

[Executável pronto para uso](https://github.com/pwebufersa/hidron/releases/latest)

## Documentos

- [Relatório completo](docs/relatorio.md): descreve os módulos, os conceitos de hidráulica e a compilação.
- [Comparação entre versões](docs/comparacao-versoes.md): confronta as 204 soluções da 2.9.5, as da 2.9.6 e as alterações da 2.9.7, e mostra onde estava o erro do tirante.
- [Conceitos de hidráulica](docs/conceitos.pdf): apostila ilustrada de condutos livres, em PDF, gerada pelo script em `docs/conceitos/`.
- [Laudo de exemplo](docs/laudo-exemplo.pdf): laudo produzido pelo programa para um canal trapezoidal de concreto.
- [Mudanças das versões](docs/mudancas.md): reúne as correções, as otimizações e os testes da 2.9.6 e da 2.9.7.
- [Versão 2.9.5](https://github.com/pwebufersa/hidron/tree/v2.9.5): a branch histórica guarda o código anterior, para comparação.
- [Registro no INPI](docs/registro-inpi-hidro-br.pdf): apresenta o certificado do programa, sob o título Hidro-BR.
