function r = residuo_ruido(G)
    % r = I - mediana 3x3(I): suprime a cena e preserva o ruido fino.
    r = G - medfilt2(G, [3 3], "symmetric");
end
