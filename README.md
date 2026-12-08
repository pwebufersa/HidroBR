# HidrON

**Cálculo, verificação e laudo de condutos livres.**

## Perguntas frequentes

**O que é o programa?**

Um programa para Windows, distribuído em um único arquivo, sem instalação. Calcula o escoamento da água em canais, galerias e tubos que trabalham com superfície livre. Devolve desenho, gráficos, alertas e laudo em PDF. Usa Manning, Bazin, Chézy e Kazemipour, atende oito formas de seção e segue a ABNT NBR 9649, a ABNT NBR 10844 e o Manual de Hidráulica de Azevedo Netto.

**Como foi o processo de registro?**

O pedido foi conduzido pelo NIT da UFERSA, em nome da Universidade. A participação da UFERSA foi decisiva, porque o registro no INPI envolve exigências burocráticas que não seriam atendidas sem o apoio institucional. O resultado é o registro BR512026011031-9, sob o título Hidro-BR, com criação em 20/06/2026, publicação em 05/08/2026 e expedição em 24/11/2026. O processo levou cinco meses. O certificado está em [documentacao/registro-inpi-hidro-br.pdf](documentacao/registro-inpi-hidro-br.pdf).

**Quem participou do projeto?**

Bruno da Silva de Souza Oliveira, aluno do curso de Engenharia Civil, é o autor do programa. Os professores Osvaldo Nogueira de Sousa Neto e Francisco de Assis Pereira Vasconcelos de Arruda (Xico) são os orientadores. A titularidade do registro pertence à UFERSA. O desenvolvimento ocorreu no Campus Angicos, na área de Hidrologia.

**Como o projeto pode ser utilizado?**

No ensino de Hidrologia e de Hidráulica, em prefeituras nos projetos de drenagem, saneamento e irrigação, em escritórios de engenharia na conferência de seções e na emissão de laudos, e como base para outros programas, porque o motor de cálculo não depende da interface.

## Baixar o programa

[Executável pronto para uso](https://github.com/pwebufersa/hidron/releases/latest)

## Documentos

- [Relatório completo](documentacao/relatorio.md): descreve os módulos, os conceitos de hidráulica e a compilação.
- [Comparação entre versões](documentacao/comparacao-versoes.md): confronta as 204 soluções da 2.9.5, as da 2.9.6 e as alterações da 2.9.7, e mostra onde estava o erro do tirante.
- [Conceitos de hidráulica](documentacao/conceitos.pdf): apostila ilustrada de condutos livres, em PDF, gerada pelo script em `documentacao/conceitos/`.
- [Laudo de exemplo](documentacao/laudo-exemplo.pdf): laudo produzido pelo programa para um canal trapezoidal de concreto.
- [Mudanças das versões](documentacao/mudancas.md): reúne as correções, as otimizações e os testes da 2.9.6, da 2.9.7 e da 2.9.8.
- [Versão 2.9.5](https://github.com/pwebufersa/hidron/tree/v2.9.5): a branch histórica guarda o código anterior, para comparação.
- [Registro no INPI](documentacao/registro-inpi-hidro-br.pdf): apresenta o certificado do programa, sob o título Hidro-BR.
