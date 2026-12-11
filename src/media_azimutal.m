function v = media_azimutal(P)
    % Baseline (Durall et al., 2020): media do espectro log em aneis de raio
    % rho = 0..N/2-1, normalizada pela primeira componente.
    N = rows(P);
    [U, V] = meshgrid(-N / 2:N / 2 - 1);
    r = round(hypot(U, V));
    L = log(P + 1e-12);
    a = accumarray(r(:) + 1, L(:), [], @mean);
    v = (a(1:N / 2) - a(1))';
end
