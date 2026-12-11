function calibrar_jpeg(lista, saida, cond)
    % Separacao JPEG x IA. Para cada imagem: azimutal (128), harmonicos N=512 da
    % original (t,c), da referencia A (amplia 3%, quebrando a grade, e recomprime
    % na qualidade estimada) e da referencia B (desloca 4 px e recomprime), Q, nota.
    p = parametros();
    f = fopen(saida, "w");
    a = strsplit(strtrim(fileread(lista)), "\n");
    for i = 1:numel(a)
        G = condicao(carregar_cinza(a{i}, p), cond);
        [Q, nota] = estimar_jpeg(G);
        A = imresize(G, 1.03, "bilinear")(1:512, 1:512);
        A = min(max(A, 0), 1);
        B = circshift(G, [4 4]);
        x = [media_azimutal(espectro_medio(G, 256, false)), h(G, p), h(recomprime(A, Q), p), h(recomprime(B, Q), p), Q, nota];
        q = strsplit(a{i}, "/");
        fprintf(f, "%s,%s", q{end - 1}, q{end});
        fprintf(f, ",%.5g", x);
        fprintf(f, "\n");
    end
    fclose(f);
end

function G = recomprime(G, Q)
    if Q < 100
        G = degradar(G, Q);
    end
end

function v = h(G, p)
    [c, t] = harmonicos(espectro_medio(residuo_ruido(G), 512, true), p);
    v = [t, c];
end
