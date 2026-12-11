function P = espectro_medio(X, N, janela)
    % Media do espectro de potencia (centralizado) dos blocos NxN de X.
    % Com janela = true: normaliza cada bloco e aplica Hann periodica.
    w = 0.5 - 0.5 * cos(2 * pi * (0:N - 1)' / N);
    P = zeros(N);
    n = 0;
    for y = 0:N:rows(X) - N
        for x = 0:N:columns(X) - N
            B = X(y + 1:y + N, x + 1:x + N);
            if janela
                B = (B - mean(B(:))) / (std(B(:)) + eps) .* (w * w');
            end
            P += abs(fftshift(fft2(B))).^2;
            n++;
        end
    end
    P /= n;
end
