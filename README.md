# Detecção de imagens geradas por IA por uma assinatura morfológica de picos espectrais

Projeto final de Processamento de Imagens, Ciência da Computação, UNIR, 2026.
**Integrante:** Ricardo Alves da Silva

Reproduz a média azimutal do espectro (Durall et al., CVPR 2020) e a compara com um
descritor que **segmenta os picos** do espectro do resíduo de ruído por morfologia.

> É uma ferramenta de inspeção e estudo. **Não use o *score* como prova** de que uma imagem é de IA.

## Instalação
Com Nix: `nix develop path:$PWD`. Sem Nix: GNU Octave 11 + pacote `image`;
Python 3 + `numpy pandas scipy scikit-learn matplotlib pillow pyarrow`.

## Uso rápido
```sh
octave tests/run_tests.m                   # testes
./analisar.sh exemplos/midjourney-v5.png   # figura em resultados/analise_*.png
```
Os arquivos de `exemplos/`, exceto `real_kodak.png`, podem pertencer ao treino do
modelo da ferramenta: servem para demonstrar as etapas, não para medir acerto.

## Página de teste
```sh
./web.sh        # depois abra http://127.0.0.1:8000
```
Roda cinco métodos localmente; a imagem não sai do computador.

## Referência principal
DURALL, R.; KEUPER, M.; KEUPER, J. *Watch Your Up-Convolution*. CVPR 2020. arXiv:2003.01826.

Desenvolvido com auxílio do Claude Code (Anthropic); ver a declaração no artigo.

## Reproduzir
Baixe em `big/` os arquivos `test-*` e `validation-*` de
[synthbuster-plus](https://huggingface.co/datasets/marco-willi/synthbuster-plus), `core/test-00000` e
`core/test-00006` da [OpenFake](https://huggingface.co/datasets/ComplexDataLab/OpenFake) e o zip da DIV2K (treino).
RAISE: `python/baixar_dados.py`. CLIC 2020, DIV2K (validação) e Kodak: recortes 512x512 em `dados/real_*`.
```sh
python3 python/preparar_dados.py   # recortes em dados/
./extrair_v2.sh                    # Octave, ~20 min com 20 núcleos
python3 python/avaliacao.py        # tabelas em resultados/v2
python3 python/figuras.py
```

## Técnicas (`src/`)
| Técnica | Arquivo |
|---|---|
| Filtro de mediana (resíduo) | `residuo_ruido.m` |
| DFT 2D, Hann, espectro de potência | `espectro_medio.m` |
| Média azimutal (Durall) | `media_azimutal.m` |
| Log, *top-hat*, limiarização | `segmentar_picos.m` |
| Picos v1 (componentes conexos, 50 valores) | `descritor_picos.m` |
| **Picos v2 (30 harmônicos sem N/2)** | `harmonicos.m` |
| JPEG e redimensionamento | `condicao.m`, `degradar.m` |
| Detector linear de Mandelli et al. | `detector_linear.m` |
| Ferramenta e página web | `analisar_imagem.m`, `analisar_web.m`, `web/` |

## Resultados (9.761 imagens, AUC)
| Método | Geral | Sem RAISE no treino | JPEG Q75 | OpenFake (JPEG nativo) |
|---|---|---|---|---|
| Durall | 0,846 | 0,454 | 0,837 | 0,661 |
| Picos v2 (proposta) | 0,827 | 0,836 | 0,720 | 0,346 |
| Durall + v2 | **0,906** | 0,698 | **0,857** | 0,404 |
| Mandelli et al. (2025), reproduzido | 0,807 | **0,909** | 0,813 | 0,516 |

Em JPEG nativo o método **não** é confiável: parte das fotos reais da OpenFake exibe picos nas mesmas frequências, e a origem não está confirmada.
A pasta `v1/` guarda os experimentos iniciais (750 imagens).

![Mapas de picos](resultados/v2/mapas.png)
