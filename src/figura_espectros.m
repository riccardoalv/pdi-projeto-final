function figura_espectros(dados, saida)
    % Espectro medio (log) dos residuos por classe, 150 imagens cada.
    p = parametros();
    cl = {"real_raise", "real_div2k", "stable-diffusion-1-4", "stable-diffusion-xl", "midjourney-v5", "dalle3"};
    tira = [];
    for c = 1:numel(cl)
        a = dir(fullfile(dados, cl{c}, "*.png"));
        A = zeros(p.N);
        for i = 1:numel(a)
            G = carregar_cinza(fullfile(dados, cl{c}, a(i).name), p);
            A += log(1 + espectro_medio(residuo_ruido(G), p.N, true));
        end
        E = A / numel(a);
        E = (E - prctile(E(:), 1)) / (prctile(E(:), 99.9) - prctile(E(:), 1));
        tira = [tira, min(max(E, 0), 1), ones(p.N, 6)];
    end
    imwrite(tira(:, 1:end - 6), saida);
end
