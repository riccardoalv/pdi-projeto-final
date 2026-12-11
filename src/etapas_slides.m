function etapas_slides(arq, saida)
    % Imagens de cada etapa do metodo, sem eixos, para os slides.
    pkg load image
    p = parametros();
    G = carregar_cinza(arq, p);
    r = residuo_ruido(G);
    [M, T, S] = segmentar_picos(espectro_medio(r, p.N, true), p);
    n01 = @(E) min(max((E - prctile(E(:), 1)) / (prctile(E(:), 99.7) - prctile(E(:), 1) + eps), 0), 1);
    imwrite(G, [saida "_1cinza.png"]);
    imwrite(n01(r), [saida "_2residuo.png"]);
    imwrite(imresize(n01(S), 3, "nearest"), [saida "_3espectro.png"]);
    imwrite(imresize(n01(T), 3, "nearest"), [saida "_4tophat.png"]);
    imwrite(imresize(double(imdilate(M, ones(2))), 3, "nearest"), [saida "_5picos.png"]);
end
