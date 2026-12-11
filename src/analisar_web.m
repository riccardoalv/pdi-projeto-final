function analisar_web(arq, saida)
    % Usada pela pagina web: roda todos os metodos, grava as imagens das etapas em
    % "saida" e imprime uma linha JSON com os resultados.
    pkg load image
    raiz = fullfile(fileparts(mfilename("fullpath")), "..");
    p = parametros();
    info = imfinfo(arq);
    if min(info(1).Width, info(1).Height) < 512
        error("A imagem precisa ter pelo menos 512x512 pixels (esta tem %dx%d).", info(1).Width, info(1).Height);
    end
    G = carregar_cinza(arq, p);
    r = residuo_ruido(G);
    P = espectro_medio(r, p.N, true);
    [M, T, S] = segmentar_picos(P, p);
    [~, v2] = harmonicos(espectro_medio(r, 512, true), p);
    az = media_azimutal(espectro_medio(G, p.N, false));
    lin = detector_linear(G);
    lim = csvread(fullfile(raiz, "modelo", "linear_limiar.csv"));
    sig = @(x) 1 / (1 + exp(-x));
    n01 = @(E) min(max((E - prctile(E(:), 1)) / (prctile(E(:), 99.7) - prctile(E(:), 1) + eps), 0), 1);
    imwrite(G, fullfile(saida, "recorte.png"));
    imwrite(n01(r), fullfile(saida, "residuo.png"));
    imwrite(n01(S), fullfile(saida, "espectro.png"));
    imwrite(n01(T), fullfile(saida, "tophat.png"));
    imwrite(double(imdilate(M, ones(2))), fullfile(saida, "picos.png"));
    printf('{"largura":%d,"altura":%d,"durall":%.4f,"v1":%.4f,"v2":%.4f,"fusao":%.4f,"linear":%.6g,"linear_limiar":%.6g}\n', ...
           info(1).Width, info(1).Height, sig(pontuar("azimutal", az, raiz)), sig(pontuar("picos_v1", descritor_picos(P, p), raiz)), ...
           sig(pontuar("picos", v2, raiz)), sig(pontuar("combinado", [az, v2], raiz)), lin(1), lim(1));
end

function s = pontuar(nome, x, raiz)
    w = csvread(fullfile(raiz, "modelo", [nome ".csv"]));
    s = w(1) + w(2:end) * x';
end
