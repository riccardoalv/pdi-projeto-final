function [M, T, S, valido] = segmentar_picos(P, p)
    % Segmenta picos estreitos do espectro: log -> top-hat branco -> limiar.
    N = p.N;
    S = log(1 + P);
    % o espectro da DFT e periodico: borda circular evita picos falsos
    m = 2 * p.raio + 2;
    idx = mod((1 - m:N + m) - 1, N) + 1;
    E = S(idx, idx);
    [a, b] = meshgrid(-p.raio:p.raio);
    disco = strel("arbitrary", hypot(a, b) <= p.raio);
    A = imopen(E, disco);
    T = S - A(m + 1:m + N, m + 1:m + N);
    % a cruz central (bordas da cena) nao e vestigio de geracao: exclui os eixos
    [U, V] = meshgrid(-N / 2:N / 2 - 1);
    valido = abs(U) > p.eixo & abs(V) > p.eixo;
    t = T(valido);
    M = (T > mean(t) + p.k * std(t)) & valido;
end
