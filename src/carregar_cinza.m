function G = carregar_cinza(arq, p)
    % Le a imagem, converte para cinza [0,1] e recorta o centro SEM reamostrar,
    % com deslocamento multiplo de 8 (mantem a grade do decodificador).
    [I, mapa] = imread(arq);
    if ~isempty(mapa)
        I = ind2rgb(I, mapa);
    end
    if isinteger(I)
        I = double(I) / double(intmax(class(I)));
    else
        I = double(I);
    end
    if size(I, 3) >= 3
        I = 0.299 * I(:, :, 1) + 0.587 * I(:, :, 2) + 0.114 * I(:, :, 3);
    else
        I = I(:, :, 1);
    end
    [h, w] = size(I);
    L = min(p.lado, floor(min(h, w) / p.N) * p.N);
    if L < p.N
        error("Imagem %dx%d pequena: minimo %dx%d.", w, h, p.N, p.N);
    end
    y = floor((h - L) / 2 / 8) * 8;
    x = floor((w - L) / 2 / 8) * 8;
    G = I(y + 1:y + L, x + 1:x + L);
end
