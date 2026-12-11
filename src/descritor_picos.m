function [d, M, T, S] = descritor_picos(P, p)
    % Assinatura morfologica de picos (proposta). Vetor-linha com 50 valores:
    %  1     numero de picos (componentes conexos)
    %  2     energia relativa nos picos
    %  3     numero de picos sobre harmonicos kN/8
    %  4     fracao de picos sobre harmonicos kN/8
    %  5-6   media e maximo do top-hat
    %  7     simetria de espelho horizontal
    %  8-11  histograma radial  |  12-15 histograma angular
    %  16-17 media e maximo do contraste dos harmonicos
    %  18-50 contraste de cada harmonico (33 posicoes nao redundantes)
    N = p.N;
    [M, T, S, valido] = segmentar_picos(P, p);
    [R, n] = bwlabel(M, 8);
    d = zeros(1, 17);
    d(1) = n;
    d(2) = sum(P(M)) / sum(P(valido));
    d(5) = mean(T(valido));
    d(6) = max(T(valido));
    espelho = T(:, [1, N:-1:2]);
    cc = corrcoef(T(valido), espelho(valido));
    d(7) = cc(1, min(2, columns(cc)));
    if n > 0
        c = cat(1, regionprops(R, "Centroid").Centroid);
        u = c(:, 1) - N / 2 - 1;
        v = c(:, 2) - N / 2 - 1;
        g = N / 8;
        perto = abs(u - g * round(u / g)) <= 1.5 & abs(v - g * round(v / g)) <= 1.5;
        d(3) = sum(perto);
        d(4) = mean(perto);
        rho = hypot(u, v) / (N / 2);
        d(8:11) = histc(rho', [0, 0.35, 0.7, 1])(1:4) / n;
        ang = mod(atan2(v, u), pi);
        d(12:15) = histc(ang', (0:4) * pi / 4)(1:4) / n;
    end
    h = [];
    for a = -4:3
        for b = -4:3
            % metade do plano: a outra e conjugada (espectro de sinal real)
            if (a == 0 && b == 0) || ~canonico(a, b)
                continue
            end
            y = mod(b * N / 8 + N / 2 + (-3:3), N) + 1;
            x = mod(a * N / 8 + N / 2 + (-3:3), N) + 1;
            J = S(y, x);
            viz = J;
            viz(3:5, 3:5) = NaN;
            viz = viz(~isnan(viz));
            h(end + 1) = J(4, 4) - median(viz);
        end
    end
    d(16) = mean(h);
    d(17) = max(h);
    d = [d, h];
end

function ok = canonico(a, b)
    a2 = mod(-a + 4, 8) - 4;
    b2 = mod(-b + 4, 8) - 4;
    ok = a > a2 || (a == a2 && b >= b2);
end
