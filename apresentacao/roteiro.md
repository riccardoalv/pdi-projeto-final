# Roteiro (cerca de 10 min)
1. **Capa.** "Meu projeto investiga se dá para detectar imagem de IA com processamento de imagens clássico."
2. **Problema.** O gerador amplia a imagem por dentro. Ampliar deixa padrão repetido, e repetição vira ponto brilhante no Fourier.
3. **Durall.** Ele tira a média do espectro em anéis. Funciona, mas um ponto isolado some no meio do anel.
4. **Proposta.** Mediana tira a cena; Fourier; top-hat tira o fundo suave; limiar acha os picos; conto e meço.
5. **Experimento.** A foto e as quatro imagens de IA são da mesma cena. A validação separa por cena.
6. **Demo.** No terminal: `./analisar.sh exemplos/midjourney-v5.png`, depois `exemplos/real_kodak.png`. Diga que a do Midjourney estava no treino; a Kodak não.
7. **Resultado.** Sozinha minha proposta não ganhou. Juntas chegam a 0,993: uma vê o raio, a outra a posição.
8. **Viés.** O resultado estava bom demais. Testei fotos reais de outra base: 87% acusadas de IA. Causa provável: a RAISE guarda a marca do sensor.
9. **Sem N/2.** Cai para 0,81, mas não despenca ao trocar de base. Fiz isso depois de ver o problema, então é exploratório.
10. **Limitações.** 11. **Conclusão.**

# Perguntas prováveis
- **O que é AUC?** A chance de uma imagem de IA sorteada receber escore maior que uma real. 0,5 é acaso.
- **Por que mediana?** Preserva bordas melhor que a média; ao subtrair, sobra o ruído fino.
- **Por que Hann?** O bloco cortado cria descontinuidade, que espalha energia no espectro (vazamento).
- **Por que log?** O centro do espectro é milhares de vezes maior; sem log não se vê o resto.
- **O que é top-hat?** Original menos abertura: sobram só os detalhes claros menores que o disco de raio 3.
- **Por que excluir os eixos?** A cruz central vem de bordas da cena e do enquadramento, não do gerador.
- **Por que não Otsu, como no pré-projeto?** Otsu supõe duas classes no histograma; os picos são raríssimos.
- **Por que N/8?** A difusão latente amplia 8 vezes. Período 8 em bloco de 256 dá pico a cada 32.
- **O que é o pico N/2?** Padrão que se repete a cada 2 pixels, como o filtro de cores Bayer do sensor.
- **A proposta fracassou?** Não: complementa o baseline e, por ser interpretável, revelou o viés.
- **E a simetria prevista?** A simetria central é automática em sinal real; usei a de espelho, que informa algo.
- **Funciona com foto do WhatsApp?** Não de forma confiável: JPEG e redimensionamento destroem os picos.
- **Usou IA?** Sim, e está declarado no artigo.
