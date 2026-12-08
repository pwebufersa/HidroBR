# HidrON

**Cálculo, verificação e laudo de condutos livres.**

![compilar](https://github.com/pwebufersa/hidron/actions/workflows/compilar.yml/badge.svg)

## O que esse programa faz

Um programa de computador criado na disciplina de Hidrologia da UFERSA, Campus Angicos, promete simplificar uma etapa decisiva do projeto de obras como canais de irrigação, galerias de águas pluviais e redes de esgoto. A ferramenta recebe informações como o diâmetro do tubo, a queda do terreno e o tipo de revestimento e devolve, em poucos segundos, cálculos que antes exigiam planilhas, aplicação de fórmulas e conferências demoradas. Também apresenta desenhos e gráficos que mostram o comportamento da água ao longo do percurso.

Desenvolvido em Python, linguagem gratuita e amplamente utilizada nas universidades, o programa é distribuído em um único arquivo, sem necessidade de instalação. Além dos cálculos, o sistema identifica possíveis problemas, como velocidades inadequadas, acúmulo de sujeira, desgaste das estruturas e riscos de transbordamento. Utiliza quatro métodos consagrados de cálculo de escoamento e apresenta alertas acompanhados de justificativas baseadas em normas brasileiras da ABNT. Os resultados podem ser exportados em relatórios prontos para uso.

O software está registrado no Instituto Nacional da Propriedade Industrial (INPI), sob o título Hidro-BR, em nome da UFERSA. O desenvolvimento é de autoria de Bruno da Silva de Souza Oliveira, aluno do curso de Engenharia Civil, e dos professores Osvaldo Nogueira de Sousa Neto e Francisco de Assis Pereira Vasconcelos de Arruda.

A ferramenta tem potencial para apoiar tanto o ensino de Hidrologia quanto o trabalho de engenheiros e equipes de prefeituras em projetos de saneamento, drenagem e irrigação.

## Baixar o programa

[Executável pronto para uso](https://github.com/pwebufersa/hidron/releases/latest)

O arquivo `HidrON_v2.9.6.exe` da versão 2.9.6 é encontrado na seção de anexos da versão mais recente, sob o rótulo `Assets`. Nada precisa ser instalado no computador, e o Python não é necessário.

## Para quem vai mexer no código

- `main.py` inicia a interface
- `interface/`, `calculo/`, `normas/`, `exportacao/` e `dados/`
- Compilação local por `python compilar.py`, com saída em `dist\HidrON_v2.9.6.exe`
- O GitHub Actions compila a cada alteração enviada e anexa o executável à versão publicada quando um marcador `v*` é enviado
- Requisitos em `requirements.txt`, sobre Python 3.12
- `python testes/conferencia.py` confere os 171 casos dos quatro métodos, `python testes/precisao.py` compara com uma referência em Decimal de 50 dígitos e `python testes/interface.py` repete a resolução pela janela

## Documentos

- [Relatório completo](docs/relatorio.md): descreve os módulos, os conceitos de hidráulica e a compilação.
- [Mudanças da 2.9.6](mudancas.md): reúne as correções, as otimizações e os testes desta versão.
- [Registro no INPI](docs/registro-inpi-hidro-br.pdf): apresenta o certificado do programa, sob o título Hidro-BR.
