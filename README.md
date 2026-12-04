# EspectraPigmentos

[![Testes](https://github.com/espectrapigmentos/espectrapigmentos.github.io/actions/workflows/testes.yml/badge.svg)](https://github.com/espectrapigmentos/espectrapigmentos.github.io/actions/workflows/testes.yml)

Aplicativo para processar leituras de espectrorradiômetro (arquivos `.SSM` do SpectraWiz/StellarNet) e estimar pigmentos foliares — antocianina, clorofila e carotenoides — a partir do espectro. Roda direto no navegador, não precisa de instalação e não envia nenhum arquivo para a internet.

**Acesse:** https://espectrapigmentos.github.io/

Versão 1.0. Uma versão anterior, só com a parte de processamento, foi publicada em novembro de 2026 com o nome Spekta.

## O que ele faz

**1. Processar os espectros**

- Divide cada leitura pela placa branca de referência (refletância).
- Recorta a faixa espectral escolhida.
- Faz as médias que o experimento pede: plantas por parcela, leituras por repetição, folhas por planta…
- Gera uma tabela única pronta para R/Excel e um relatório de conferência.

Funciona para qualquer cultura e delineamento (DBC, DIC, fatorial, avaliações no tempo, pontos de amostragem). O usuário descreve como nomeou os arquivos, por exemplo `P{planta} {tratamento} B{bloco}`, e o aplicativo organiza o resto.

**2. Pigmentos**

- **Índices:** calcula 24 índices espectrais publicados para antocianina, clorofila e carotenoides (ARI, mARI, NDAI, CRI550, mCRI550, CARI, CIred-edge, MTCI, NDRE, REP, MCARI/OSAVI e outros), sem precisar de laboratório.
- **Calibração:** com uma planilha de laboratório (.xlsx ou .csv), correlaciona cada índice com cada pigmento e ajusta um modelo PLSR. A transformação do espectro e o número de componentes são escolhidos pela validação cruzada, e o acerto é medido em grupos que o modelo nunca viu (por exemplo, genótipos novos).
- **Confiança:** cada pigmento recebe uma classe pelo RPD (Chang et al., 2001): não confiável, separa alto e baixo, quantificação aproximada ou boa quantificação. O aplicativo também avisa sobre problemas nos dados de laboratório (repetições discrepantes, absorbância alta, baixa repetibilidade entre blocos).
- **Previsão:** o modelo é salvo em .json e pode ser usado em novas leituras, sem laboratório, com ranking dos tratamentos em classes alto, médio e baixo.

## Verificação do cálculo

- **Processamento:** comparado com o Spectroscopy Pro-Tools (v1.2.16.1) em 348 espectros e 117 médias reais — resultados idênticos, caractere por caractere.
- **Índices:** conferidos com uma implementação independente das fórmulas originais (diferença < 10⁻⁹).
- **Estatística e PLSR:** correlações iguais às do SciPy e PLSR igual ao `PLSRegression(scale=True)` e ao `GroupKFold` do scikit-learn (diferença < 10⁻⁹).

22 testes automáticos rodam a cada alteração do código. Detalhes e scripts em [validacao](validacao/README.md).

## Como usar

Veja a aba **Como usar** no próprio aplicativo. A aba **Pigmentos** tem um exemplo com dados fictícios para experimentar.

## Autoria

Gabriel Rodrigues Silva e Ana Carolina Silva Siquieroli.

O código foi desenvolvido com auxílio de inteligência artificial (Claude, da Anthropic), sob direção e validação dos autores.

Contato: gabriel.rodrigues@ufu.br
