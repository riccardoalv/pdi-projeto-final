function [c, t] = harmonicos(P, p)
    % Assinatura v2: 30 harmonicos kN/8, SEM os tres em N/2 (vestigio de camera).
    %  c: contraste do log-espectro contra a mediana da vizinhanca 7x7
    %  t: resposta do top-hat branco (morfologia) na mesma posicao
    N = rows(P);
    p.N = N;
    [~, T, S] = segmentar_picos(P, p);
    c = [];
    t = [];
    for a = -4:3
        for b = -4:3
            a2 = mod(-a + 4, 8) - 4;
            b2 = mod(-b + 4, 8) - 4;
            if ~(a > a2 || (a == a2 && b >= b2)) || (mod(a, 4) == 0 && mod(b, 4) == 0)
                continue
            end
            y = mod(b * N / 8 + N / 2 + (-3:3), N) + 1;
            x = mod(a * N / 8 + N / 2 + (-3:3), N) + 1;
            J = S(y, x);
            V = J;
            V(3:5, 3:5) = NaN;
            c(end + 1) = J(4, 4) - median(V(~isnan(V)));
            t(end + 1) = T(y(4), x(4)) - median(T(y, x)(:));
        end
    end
end
