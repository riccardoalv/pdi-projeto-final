function extrair_diretorio(entrada, saida, q, varargin)
    % extrair_diretorio("dados/real", "real.csv", 0)  q: qualidade JPEG (0 = sem)
    % Opcionais: "k", 4, "raio", 2 ...
    p = parametros();
    for i = 1:2:numel(varargin)
        p.(varargin{i}) = varargin{i + 1};
    end
    arqs = dir(fullfile(entrada, "*.png"));
    f = fopen(saida, "w");
    for i = 1:numel(arqs)
        G = carregar_cinza(fullfile(entrada, arqs(i).name), p);
        x = extrair(degradar(G, q), p);
        [~, id] = fileparts(arqs(i).name);
        fprintf(f, "%s", id);
        fprintf(f, ",%.6g", x);
        fprintf(f, "\n");
    end
    fclose(f);
end
