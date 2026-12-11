# Roteiro técnico: 17 slides, 12 a 14 minutos

O que está *(em itálico, entre parênteses)* é para fazer, não para falar.

## 1. Capa (20 s)
"Bom dia, sou Ricardo. Meu trabalho investiga a detecção de imagens geradas por IA no domínio da frequência, a partir de uma assinatura morfológica de picos espectrais."

## 2. Problema (1 min)
"Apenas uma destas quatro imagens é uma fotografia. Qual?" *(Espere a votação.)*

"É a C. A inspeção visual já não basta, o que é crítico em desinformação, fraude e falsificação de evidências. Redes profundas detectam bem, mas são pouco interpretáveis. Meu objetivo é investigar uma abordagem clássica, leve e explicável."

## 3. Evidência espectral (45 s)
"Estes mapas mostram os picos do espectro médio do resíduo, com 250 imagens por classe. O centro é a frequência zero, e cada ponto indica um padrão que se repete. A fotografia não apresenta grade; os três geradores, sim. A média reforça o sinal: em uma imagem isolada, a relação sinal-ruído é bem menor."

## 4. Origem dos picos (1 min)
*(Siga o fluxo da esquerda para a direita.)*

"Na difusão latente, o modelo remove ruído em um espaço compacto, e o decodificador amplia o resultado, tipicamente oito vezes. Essa ampliação deixa uma periodicidade de 8 pixels. Um sinal de período T concentra energia nos múltiplos de N sobre T, aqui em kN/8. A posição é previsível, então sei onde procurar."

## 5. Método de referência (1 min)
"O artigo base é o *Watch Your Up-Convolution*, de Durall et al., CVPR 2020. Eles calculam a DFT, tiram a média azimutal, um valor por anel, e classificam o vetor resultante. O anel preserva a frequência radial, mas descarta a posição, e um pico isolado se dilui. Minha hipótese é que medir os picos diretamente recupera essa informação."

## 6. Trabalhos relacionados (45 s)
"A presença desses picos já é conhecida. Corvi et al. os observaram em modelos de difusão, e o Synthbuster classifica imagens a partir do Fourier do resíduo. Grommelt et al. alertam para o viés de JPEG nas bases, e Mandelli et al. mostram que muitos detectores não dependem dos picos. Minha contribuição é medi-los com *top-hat*, excluir o N/2 e fundi-los com a média azimutal."

## 7. Metodologia (1 min 30 s)
*(Aponte primeiro o ramo azul, depois o laranja.)*

"A solução tem dois ramos. O azul é o método de Durall, com 128 medidas. O laranja é a minha proposta.

Primeiro, obtenho o resíduo: a imagem menos a mediana 3 por 3, que suprime a cena. Depois, aplico a janela de Hann, para reduzir o vazamento espectral, e a DFT. Sobre o logaritmo do espectro, o *top-hat* branco, que é S menos a abertura de S por um disco de raio 3, remove o fundo e isola picos estreitos. Por fim, meço a resposta em 30 harmônicos.

As 158 medidas alimentam uma regressão logística. O processamento é em GNU Octave e a classificação, em Python com scikit-learn."

## 8. Protocolo experimental (45 s)
"São 9.761 imagens e 21 geradores. De cada imagem uso o recorte central de 512 pixels, sem reamostrar, para não criar novos artefatos. A validação cruzada tem 5 *folds* agrupados por cena, o que evita vazamento de dados. A OpenFake, só com JPEG, ficou reservada para teste externo."

## 9. Resultado principal (1 min)
"A AUC do *baseline* é 0,846 e a dos picos, 0,827: isoladamente, a proposta não o supera. A fusão alcança 0,906, com intervalo de confiança de 95% entre 0,898 e 0,915, e MCC de 0,64. O perfil radial e os harmônicos trazem, portanto, informações complementares."

## 10. Desempenho por gerador (30 s)
"O resultado depende da arquitetura. Os picos superam Durall em SD 3 e Imagen 3. Em SD 1.3 e 1.4, Durall é melhor. No DALL-E 2, os picos ficam em 0,49, equivalente ao acaso."

## 11. Viés de aquisição (1 min 15 s) ⭐
*(Ponto forte: fale devagar.)*

"Nos testes iniciais, com uma única base real, a fusão chegou a 0,99. Investiguei e encontrei um fator de confusão: as fotos RAISE têm picos em N/2, compatíveis com a interpolação do mosaico de Bayer.

Testei fotos RAISE redimensionadas, o que atenua essa marca. Na versão inicial, os falsos positivos foram de 12% para 76%: o detector usava a marca da câmera como sinal de foto real. Excluindo o N/2, a taxa fica estável, de 23% para 22%."

## 12. Generalização (45 s)
"Aqui, cada base real fica fora do treino uma vez. Sem a RAISE, Durall cai para 0,45, abaixo do acaso, e os picos sem N/2 mantêm 0,84. Entre os métodos treinados, é o mais estável nesse cenário."

## 13. Limitação: JPEG (45 s)
"O JPEG aplica a DCT em blocos de 8 por 8 e quantiza os coeficientes. Isso pode introduzir picos nas mesmas frequências que analiso. O mapa mostra fotos reais da OpenFake com essa grade, mas a origem exata ainda não foi confirmada. Com qualidade 50, a AUC dos picos cai de 0,83 para 0,66, e a da fusão, de 0,91 para 0,82."

## 14. Validação externa (45 s)
"Na OpenFake, a AUC dos picos é 0,35. Abaixo de 0,5, a ordenação se inverte: as fotos reais respondem mais forte nos harmônicos e são acusadas de IA. Testei se era só o JPEG, mas recomprimir as imagens quase não recriou a grade, então a causa segue em aberto. Treinando na própria base, a fusão chega a 0,88, mas pode estar aprendendo a qualidade da compressão."

## 15. Comparação com Beyond Spectral Peaks (1 min)
"Comparei com o detector de Mandelli et al., de 2025, que usa só a média dos picos na grade N/8, sem treino. Reproduzi o método a partir do artigo e testei nas mesmas imagens.

No resultado geral, a fusão é melhor: 0,91 contra 0,81. Já na base RAISE, o detector deles chega a 0,91, contra 0,84 dos meus picos. Como ele não é treinado, não aprende o viés da câmera. Com JPEG, ele também resiste melhor que os meus picos isolados."

## 16. Demonstração (45 s)
"Estes são *scores* da fusão em cenas fora do treino, com limiar de 50%. São sete acertos e um falso negativo: a imagem do SD-XL, com 18%, passou por real. Os exemplos são ilustrativos; a avaliação estatística é a dos slides anteriores."

*(Se pedirem para ver rodando, na pasta `projeto_final`: `./analisar.sh exemplos/midjourney-v5.png`)*

## 17. Conclusão (45 s)
"A hipótese se confirma em parte: os picos complementam a média azimutal, mas não a substituem. A análise também mostrou que avaliar em uma única base real superestima o desempenho. A principal limitação são as imagens JPEG, e o próximo passo é investigar a grade que aparece nelas. Obrigado, fico à disposição."

---

# Perguntas prováveis
- **Seu método é melhor que o Beyond Spectral Peaks?** "Depende. A fusão vence no geral, mas ele é melhor na base RAISE e em JPEG da internet. E uma versão dele que normalizei chega a 0,84 no geral, acima dos meus picos isolados."
- **Ele foi o código original?** "Não. Reproduzi pela fórmula do artigo, com recortes menores."
- **A ideia é original?** "Os picos já são conhecidos, inclusive no Synthbuster. Minha contribuição é a medida por *top-hat*, a análise do viés em N/2 e a fusão."
- **É estado da arte?** "Não. O estado da arte usa redes profundas. Priorizei interpretabilidade e baixo custo."
- **Por que mediana?** "É um filtro não linear que preserva bordas. Na subtração, resta principalmente o ruído fino."
- **Por que *top-hat*, e não um limiar?** "O fundo do espectro varia com a frequência. O *top-hat* remove esse fundo antes da medida."
- **Por que regressão logística?** "É linear e interpretável. SVM e *random forest* deram resultado parecido."
- **Por que o resultado caiu de 0,99 para 0,91?** "O primeiro usava uma única base real e era inflado pelo viés da câmera."
- **Por que não usar Otsu, previsto no pré-projeto?** "Otsu supõe duas classes no histograma, e os picos são raros demais para formar uma."
- **Por que não separou o JPEG?** "Tentei. Descontar a compressão não funcionou. Analisar o desenho da grade, em vez da força, elevou a AUC na OpenFake de 0,41 para 0,78, mas reduziu de 0,83 para 0,67 nas imagens sem JPEG. É promissor, porém preliminar."
- **O Bayer foi provado?** "Não. O redimensionamento apoia a hipótese, mas a origem é inferida."
- **Funciona com foto do WhatsApp?** "Não de forma confiável, por causa do JPEG e do redimensionamento."
- **Usou IA no trabalho?** "Sim, e está declarado no artigo."
