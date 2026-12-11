function s = detector_linear(G)
    % Detector linear de picos de Mandelli et al. (2025), "Beyond Spectral Peaks":
    % residuo por Laplaciano da Gaussiana (sigma 0,7; 11x11), magnitude da DFT e
    % media das frequencias na grade PxP (sem DC). Nao tem treino.
    % s = [grade 8, grade 16, grade 8 normalizada, grade 16 normalizada]
    % As versoes normalizadas (pela media do espectro) sao adaptacao nossa.
    [x, y] = meshgrid(-5:5);
    v = 0.7^2;
    q = (x.^2 + y.^2) / (2 * v);
    H = -1 / (pi * v^2) * (1 - q) .* exp(-q);
    R = conv2(G * 255, H, "same");
    N = rows(R);
    R([1:5, N - 4:N], :) = 0;
    R(:, [1:5, N - 4:N]) = 0;
    A = abs(fft2(R));
    A(1, 1) = 0;
    s = zeros(1, 4);
    k = 0;
    for P = [8 16]
        i = 1:N / P:N;
        B = A(i, i);
        k++;
        s(k) = sum(B(:)) / (numel(B) - 1);
        s(k + 2) = s(k) / (mean(A(:)) + eps);
    end
end
