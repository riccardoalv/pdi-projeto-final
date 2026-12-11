function extrair_linear(lista, saida, cond)
    p = parametros();
    f = fopen(saida, "w");
    arqs = strsplit(strtrim(fileread(lista)), "\n");
    for i = 1:numel(arqs)
        s = detector_linear(condicao(carregar_cinza(arqs{i}, p), cond));
        [d, id] = fileparts(arqs{i});
        [~, classe] = fileparts(d);
        fprintf(f, "%s,%s", classe, id);
        fprintf(f, ",%.6g", s);
        fprintf(f, "\n");
    end
    fclose(f);
end
