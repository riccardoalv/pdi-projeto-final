# Roteiro (cerca de 12 min)
1. **Capa.** "Geradores de IA deixam pontos no espectro da imagem. Meu trabalho é achar esses pontos."
2. **Qual é a foto?** Deixe a turma votar. Resposta: **C**.
3. **Espectro.** "O olho erra, mas olhem as médias: foto não tem ponto, IA tem." Avise que é média de 250 imagens.
4. **Por quê.** O gerador cria pequeno e amplia 8 vezes. O que se repete no espaço vira ponto no Fourier.
5. **Durall.** Artigo base. Ele tira a média em anéis e o ponto se dilui. Eu meço o ponto.
6. **Método.** Cinza, mediana, Fourier, top-hat, picos.
7. **Dados.** 9.761 imagens, 21 geradores. A validação separa por cena.
8. **Resultado.** Os picos sozinhos não ganham; juntos sobem de 0,85 para 0,91.
9. **Geradores.** Picos vencem em SD 3 e Imagen 3. Falham no DALL-E 2.
10. **Câmera.** "O método antigo acusava 12% das fotos RAISE. Só de redimensionar, 76%. Ele reconhecia a câmera." Por isso tirei o N/2.
11. **Outra origem.** Sem RAISE no treino: Durall 0,45, meus picos 0,84.
12. **JPEG.** Foto JPEG tem blocos 8x8, a mesma grade.
13. **Internet.** Aqui falha: 0,35. "Prefiro mostrar onde não funciona."
14. **Demonstração.** Sete acertos e um erro (SD-XL da torre). As cenas não estavam no treino.
15. **Conclusão.**

# Perguntas prováveis
- **O que é AUC?** A chance de uma imagem de IA sorteada ter escore maior que uma real. 0,5 é acaso.
- **F1, MCC, EER?** F1 junta precisão e revocação. MCC vai de -1 a 1 e usa os quatro erros e acertos. EER é o ponto em que os dois tipos de erro se igualam: menor é melhor.
- **Por que abaixo de 0,5?** A resposta inverte: no JPEG, as fotos reais têm mais grade que as de IA.
- **Por que baixou de 0,99 para 0,91?** O 0,99 era com uma base só, e parte era a câmera. Com três bases, o número é mais realista.
- **Por que mediana?** Preserva bordas; ao subtrair, sobra o ruído fino.
- **O que é top-hat?** A imagem menos a sua abertura: sobram detalhes claros menores que o disco.
- **Por que Hann?** Reduz o vazamento espectral causado pelo corte do bloco.
- **Por que N/8?** Período de 8 pixels. No bloco de 512, um ponto a cada 64 posições.
- **E o N/2?** Período de 2 pixels, compatível com o filtro Bayer da câmera. Redimensionar apaga.
- **Funciona com foto do WhatsApp?** Não de forma confiável.
- **É estado da arte?** Não. Hoje são redes profundas. O meu é leve e explicável.
- **Usou IA?** Sim, e está declarado no artigo.
