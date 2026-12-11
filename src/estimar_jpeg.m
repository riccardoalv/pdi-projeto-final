function [Q, nota] = estimar_jpeg(G)
    % Qualidade JPEG estimada pela quantizacao dos coeficientes DCT 8x8
    % (tabela de luminancia padrao, grade alinhada a origem). Q = 100: sem sinal.
    L = [16 11 10 16 24 40 51 61; 12 12 14 19 26 58 60 55; 14 13 16 24 40 57 69 56; 14 17 22 29 51 87 80 62
         18 22 37 56 68 109 103 77; 24 35 55 64 81 104 113 92; 49 64 78 87 103 121 120 101; 72 92 95 98 112 100 103 99];
    n = floor(rows(G) / 8) * 8;
    D = sqrt(2 / 8) * cos(pi * (0:7)' * (2 * (0:7) + 1) / 16);
    D(1, :) /= sqrt(2);
    X = reshape(permute(reshape(G(1:n, 1:n) * 255 - 128, 8, n / 8, 8, n / 8), [1 3 2 4]), 8, 8, []);
    Y = reshape(D * reshape(X, 8, []), 8, 8, []);
    Y = permute(reshape(D * reshape(permute(Y, [2 1 3]), 8, []), 8, 8, []), [2 1 3]);
    Q = 100;
    nota = 0;
    pos = [1 2; 2 1; 2 2; 1 3; 3 1; 2 3; 3 2; 1 4; 4 1; 3 3];
    for q = 40:98
        if q < 50
            s = 5000 / q;
        else
            s = 200 - 2 * q;
        end
        v = [];
        for k = 1:rows(pos)
            p = max(1, floor((L(pos(k, 1), pos(k, 2)) * s + 50) / 100));
            c = squeeze(Y(pos(k, 1), pos(k, 2), :));
            c = c(abs(c) > p / 2);                  % ignora os que iriam a zero
            if p >= 2 && numel(c) > 50
                v(end + 1) = mean(cos(2 * pi * c / p));
            end
        end
        if numel(v) >= 4 && mean(v) > max(nota, 0.15)
            nota = mean(v);
            Q = q;
        end
    end
end
