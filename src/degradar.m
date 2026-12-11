function G = degradar(G, q)
    % Compressao JPEG com qualidade q (q = 0: sem compressao).
    if q == 0
        return
    end
    arq = [tempname() ".jpg"];
    imwrite(uint8(round(G * 255)), arq, "Quality", q);
    G = double(imread(arq)) / 255;
    delete(arq);
end
