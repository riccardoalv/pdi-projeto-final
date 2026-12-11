function G = condicao(G, nome)
    % Degradacoes: "limpo", "q75" (JPEG), "d75" (JPEG duplo 90+75),
    % "g75" (JPEG com grade deslocada), "r75" (reduz a 75% e recomprime em 85).
    q = str2double(nome(2:end));
    switch nome(1)
        case "q"
            G = degradar(G, q);
        case "d"
            G = degradar(degradar(G, 90), q);
        case "g"
            B = degradar(G(4:end, 6:end), q);
            G(4:end, 6:end) = B;
        case "r"
            n = floor(rows(G) * q / 100 / 8) * 8;
            R = degradar(min(max(imresize(G, [n n], "bilinear"), 0), 1), 85);
            % completa 512 por espelhamento seria artificial: usa o maior bloco de 256
            G = R(1:floor(n / 256) * 256, 1:floor(n / 256) * 256);
    end
end
