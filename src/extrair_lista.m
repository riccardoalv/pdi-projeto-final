function extrair_lista(lista, saida, cond)
    % Extrai descritores dos PNG listados (um por linha). 536 valores por imagem:
    % [extrair (356)] + [harmonicos c,t para N = 128, 256, 512 (6 x 30)].
    p = parametros();
    f = fopen(saida, "w");
    arqs = strsplit(strtrim(fileread(lista)), "\n");
    for i = 1:numel(arqs)
        G = condicao(carregar_cinza(arqs{i}, p), cond);
        r = residuo_ruido(G);
        x = extrair(G, p);
        for N = [128 256 512]
            [c, t] = harmonicos(espectro_medio(r, min(N, rows(r)), true), p);
            x = [x, c, t];
        end
        [d, id] = fileparts(arqs{i});
        [~, classe] = fileparts(d);
        fprintf(f, "%s,%s", classe, id);
        fprintf(f, ",%.5g", x);
        fprintf(f, "\n");
    end
    fclose(f);
end
