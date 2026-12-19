# Validação do EspectraPigmentos

A parte de processamento (seções 1 a 3) foi validada na versão anterior, publicada com o nome Spekta (v1.0); o cálculo não mudou. A seção 5 cobre o módulo de pigmentos.

## 1. Comparação com o Spectroscopy Pro-Tools (dados reais)

Experimento de alface biofortificada (F2) em DBC: 39 tratamentos, 3 blocos, 3 plantas por parcela.
Os arquivos brutos (.SSM) foram processados pelo Spekta v1.0 e pelo Pro-Tools v1.2.16.1.

| Comparação | Resultado |
|---|---|
| Espectros por planta | 348 de 348 idênticos, caractere por caractere |
| Médias por parcela | 117 de 117 idênticas |
| Maior diferença numérica | 0 |

## 2. Implementação independente (Python/NumPy)

`referencia_independente.py` refaz o cálculo a partir da descrição do método, sem usar o código do Spekta,
em precisão dupla e sem arredondamento. Resultado nos mesmos 348 espectros e 117 médias:

| Comparação | Maior diferença |
|---|---|
| Comprimentos de onda (Spekta e Pro-Tools x referência) | 0 nm |
| Espectros por planta: referência x Spekta | 5,0 × 10⁻⁸ (relativa) |
| Espectros por planta: referência x Pro-Tools | 5,0 × 10⁻⁸ (relativa) |
| Médias: referência x Spekta | 9,3 × 10⁻⁵ (relativa) |
| Médias: referência x Pro-Tools | 9,3 × 10⁻⁵ (relativa) |

A diferença de 5 × 10⁻⁸ é o arredondamento para 8 algarismos significativos usado na gravação dos CSV.
A de 9,3 × 10⁻⁵ nas médias vem do procedimento do Pro-Tools, que calcula a média a partir dos valores já
arredondados e reamostrados; o Spekta reproduz esse procedimento de propósito, para dar o mesmo resultado.

Observação: o Pro-Tools (e o Spekta, por compatibilidade) reamostra cada espectro numa grade uniforme antes
da divisão. Em relação à divisão direta nos comprimentos de onda originais, isso muda a refletância em 0,1%
na mediana e em até 0,7% em 99% dos pontos; as maiores diferenças (até 2,5%) ficam na banda de absorção do
oxigênio, perto de 760 nm.

Como rodar:

```
node gera_spekta.js ../index.html <pasta .SSM> spekta_out <pairs.json>
python3 referencia_independente.py <pasta .SSM> <pairs.json> <pasta Pro-Tools> spekta_out
```

## 3. Conferência em R

`spekta_conferencia.R` recalcula a refletância em R básico (sem pacotes) e compara com os CSV do Spekta
(ou do Pro-Tools). Basta ajustar as duas pastas no início do script e rodar no RStudio.

## 4. Testes automáticos

A pasta `tests/` tem 23 testes que rodam sozinhos no GitHub a cada alteração (aba Actions): arredondamento
conferido com um oráculo decimal, grade e interpolação, leitura dos arquivos, refletância comparada com uma
implementação independente em dados sintéticos realistas, formato do CSV, médias, leitura dos nomes,
ausência de envio de dados pela internet, conferência de que as bibliotecas embutidas
(JSZip 3.10.1 e SheetJS 0.18.5) são idênticas às oficiais e, no módulo de pigmentos, índices, correlações e PLSR (seção 5).

Para rodar no computador: `node --test` na pasta do repositório.


## 5. Módulo de pigmentos

`referencia_pigmentos.py` gera valores de referência com bibliotecas independentes, e o teste
`tests/pigmentos.test.mjs` compara o código publicado com eles:

| O que | Referência | Maior diferença |
|---|---|---|
| 24 índices espectrais | fórmulas dos artigos originais, em NumPy | < 10⁻⁹ (relativa) |
| Correlação de Pearson, valor-p e Spearman | SciPy `pearsonr`, `spearmanr` | < 10⁻¹² (valor-p < 10⁻⁶) |
| PLSR (ajuste) | scikit-learn `PLSRegression(scale=True)` | < 10⁻⁹ |
| Validação por grupos | scikit-learn `GroupKFold` + `PLSRegression` | < 10⁻⁹ |

Os índices e suas referências:

| Pigmento | Índices |
|---|---|
| Antocianina | ARI (Gitelson et al., 2001), mARI (Gitelson et al., 2006), ACI (van den Berg & Perkins, 2005), NARI (Bayle et al., 2019), NDAI (Kim & van Iersel, 2023) |
| Carotenoides | CRI550 e CRI700 (Gitelson et al., 2002), mCRI550 (Gitelson et al., 2006), CARI (Zhou et al., 2017), PSNDc (Blackburn, 1998), PSRI (Merzlyak et al., 1999), SIPI (Peñuelas et al., 1995) |
| Clorofila | CIred-edge e CIgreen (Gitelson et al., 2003), mND705 (Sims & Gamon, 2002), MTCI (Dash & Curran, 2004), NDRE (Gitelson & Merzlyak, 1994), REP (Guyot & Baret, 1988), MCARI/OSAVI (Daughtry et al., 2000), TCARI/OSAVI (Haboudane et al., 2002), CIant550 e CIant705 (Huang et al., 2014) |
| Outros | PRI (Gamon et al., 1992), NDVI (Rouse et al., 1974) |

A classe de confiança segue o RPD (desvio-padrão ÷ erro de previsão; Chang et al., 2001): abaixo de 1,4
não confiável; 1,4–2 separa alto e baixo; 2–2,5 quantificação aproximada; acima de 2,5 boa quantificação.
