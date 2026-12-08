# HidrON

**Cálculo, verificação e laudo de condutos livres.**

Um programa de computador criado na disciplina de Hidrologia da UFERSA, Campus Angicos, promete simplificar uma etapa decisiva do projeto de obras de canais de irrigação, galerias de águas pluviais e redes de esgoto. A ferramenta recebe informações como o diâmetro do tubo, a queda do terreno e o tipo de revestimento, devolvendo desenhos e gráficos que mostram o comportamento da água e um laudo que antes exigia planilhas, aplicação de fórmulas e conferências demoradas.

Desenvolvido em Python, linguagem de programação muito utilizada nas universidades, o programa é distribuído em um único arquivo, sem necessidade de instalação. Além dos cálculos, o sistema identifica possíveis problemas, como velocidades inadequadas, problemas por acúmulo de sujeira, desgaste das estruturas e riscos de transbordamento. Utiliza métodos consagrados de cálculo de escoamento e apresenta alertas baseados em normas brasileiras da ABNT.

Foi registrado no Instituto Nacional da Propriedade Industrial (INPI), sob o título Hidro-BR, em nome da UFERSA. O desenvolvimento é de autoria de Bruno da Silva de Souza Oliveira, aluno do curso de Engenharia Civil, e dos professores Osvaldo Nogueira de Sousa Neto e Francisco de Assis P. V. de Arruda (Xico).

A ferramenta tem potencial para apoiar tanto o ensino de Hidrologia quanto o trabalho de engenheiros e equipes de prefeituras em projetos de saneamento, drenagem e irrigação.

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
