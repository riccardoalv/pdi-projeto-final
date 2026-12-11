function r = analisar_imagem(arq, saida)
    % Ferramenta de visualizacao: analisar_imagem("foto.png")
    % Mostra imagem, residuo, espectro, top-hat e picos segmentados, com o
    % escore do classificador. Salva em PNG. E uma ferramenta de INSPECAO.
    pkg load image
    raiz = fullfile(fileparts(mfilename("fullpath")), "..");
    if nargin < 2
        [~, nome] = fileparts(arq);
        saida = fullfile(raiz, "resultados", ["analise_" nome ".png"]);
    end
    p = parametros();
    G = carregar_cinza(arq, p);
    res = residuo_ruido(G);
    P = espectro_medio(res, p.N, true);
    [M, T, S] = segmentar_picos(P, p);
    if rows(G) < 512
        error("A ferramenta precisa de imagens com pelo menos 512x512.");
    end
    [~, d] = harmonicos(espectro_medio(res, 512, true), p);
    az = media_azimutal(espectro_medio(G, p.N, false));
    sig = @(x) 1 / (1 + exp(-x));
    r.azimutal = sig(pontuar("azimutal", az));
    r.picos = sig(pontuar("picos", d));
    r.combinado = sig(pontuar("combinado", [az, d]));
    [~, r.n_picos] = bwlabel(M, 8);

    if r.combinado > 0.5
        v = "indicios de IA";
    else
        v = "sem indicios de IA";
    end
    printf("%s\n  azimutal %.2f | picos %.2f | combinado %.2f -> %s\n", arq, r.azimutal, r.picos, r.combinado, v);
    printf("  %d picos segmentados\n", r.n_picos);

    n01 = @(E) min(max((E - prctile(E(:), 1)) / (prctile(E(:), 99.8) - prctile(E(:), 1) + eps), 0), 1);
    f = figure("visible", "off", "position", [0 0 1500 340]);
    q = {G, n01(res), n01(S), n01(T), imdilate(M, ones(3))};
    t = {"imagem (cinza)", "residuo (mediana 3x3)", "espectro log", "top-hat branco", "picos segmentados"};
    for i = 1:5
        subplot("position", [0.005 + (i - 1) * 0.2, 0.02, 0.19, 0.78]);
        imshow(q{i});
        title(t{i}, "fontsize", 11);
    end
    axes("position", [0 0.88 1 0.1], "visible", "off");
    text(0.5, 0.5, sprintf("%s  |  escore combinado %.2f  (azimutal %.2f, picos %.2f)", v, r.combinado, r.azimutal, r.picos), ...
         "horizontalalignment", "center", "fontsize", 12);
    print(f, saida, "-dpng", "-r100");
    close(f);
    printf("  figura: %s\n", saida);
end

function s = pontuar(nome, x)
    raiz = fullfile(fileparts(mfilename("fullpath")), "..");
    w = csvread(fullfile(raiz, "modelo", [nome ".csv"]));
    s = w(1) + w(2:end) * x';
end
