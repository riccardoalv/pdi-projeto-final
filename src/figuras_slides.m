function figuras_slides(classe, saida, n)
    % Espectro medio da classe e mapa de picos (espectro menos fundo mediano).
    pkg load image
    p = parametros();
    a = dir(fullfile("dados", classe, "*.png"));
    n = min(n, numel(a));
    A = zeros(p.N);
    for i = 1:n
        G = carregar_cinza(fullfile("dados", classe, a(i).name), p);
        A += log(1 + espectro_medio(residuo_ruido(G), p.N, true));
    end
    A /= n;
    m = 8;
    idx = mod((1 - m:p.N + m) - 1, p.N) + 1;
    B = medfilt2(A(idx, idx), [9 9])(m + 1:m + p.N, m + 1:m + p.N);
    csvwrite([saida "_espectro.csv"], A);
    csvwrite([saida "_picos.csv"], A - B);
end
