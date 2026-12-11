# Detecção de imagens geradas por IA por uma assinatura morfológica de picos espectrais

Projeto final de Processamento de Imagens, Ciência da Computação, UNIR, 2026.
**Integrante:** Ricardo Alves da Silva

Reproduz a média azimutal do espectro (Durall et al., CVPR 2020) e a compara com um
descritor que **segmenta os picos** do espectro do resíduo de ruído por morfologia.

> É uma ferramenta de inspeção e estudo. **Não use o escore como prova** de que uma imagem é de IA.

## Instalação
Com Nix: `nix develop path:$PWD`. Sem Nix: GNU Octave 11 + pacote `image`;
Python 3 + `numpy pandas scikit-learn matplotlib pillow`.

## Uso rápido
```sh
octave tests/run_tests.m                   # testes
./analisar.sh exemplos/midjourney-v5.png   # figura em resultados/analise_*.png
```
Os arquivos de `exemplos/`, exceto `real_kodak.png`, pertencem às bases usadas no treino do
modelo da ferramenta: servem para demonstrar as etapas, não para medir acerto.

## Reproduzir os experimentos
```sh
python3 python/baixar_dados.py dados 150      # RAISE-1k + Synthbuster (recortes 512x512)
# DIV2K (validação HR) e Kodak: recortes em dados/real_div2k e dados/real_kodak
./extrair_tudo.sh dados                       # Octave -> resultados/csv (4 min, 20 núcleos)
python3 python/experimentos.py                # tabelas, JPEG, parâmetros
python3 python/validacao_cruzada_bases.py     # viés de base e modelo da ferramenta
```

## Técnicas (`src/`)
| Técnica | Arquivo |
|---|---|
| Filtro de mediana (resíduo) | `residuo_ruido.m` |
| DFT 2D, janela de Hann, espectro de potência | `espectro_medio.m` |
| Média azimutal (baseline) | `media_azimutal.m` |
| Log, *top-hat*, limiarização | `segmentar_picos.m` |
| Componentes conexos e descritor (50 valores) | `descritor_picos.m` |
| Compressão JPEG (robustez) | `degradar.m` |
| Ferramenta de visualização | `analisar_imagem.m` |

## Resultados (AUC)
| Descritor | RAISE→RAISE* | RAISE→DIV2K | RAISE→Kodak |
|---|---|---|---|
| Azimutal (Durall) | 0,96 | 0,74 | 0,83 |
| Picos (proposta) | 0,94 | 0,57 | 0,52 |
| Combinação | **0,99** | 0,74 | 0,74 |
| Harmônicos sem N/2 (exploratório) | 0,81 | **0,79** | **0,76** |

\* base de fotos reais no treino → no teste. O desempenho em uma única base é inflado por
um vestígio compatível com a câmera (pico em N/2). Detalhes em `artigo/artigo.pdf`.

![Ferramenta](resultados/analise_stable-diffusion-xl.png)

## Referência principal
DURALL, R.; KEUPER, M.; KEUPER, J. *Watch Your Up-Convolution*. CVPR 2020. arXiv:2003.01826.

Desenvolvido com auxílio do Claude Code (Anthropic); ver a declaração no artigo.
