function x = extrair(G, p)
    % Quatro vetores concatenados (ablacao entrada x descritor):
    % [imagem+azimutal (128) | residuo+azimutal (128) | imagem+picos | residuo+picos]
    r = residuo_ruido(G);
    Pi = espectro_medio(G, p.N, false);        % como no artigo: sem janela
    Pw = espectro_medio(G, p.N, true);
    Pr = espectro_medio(r, p.N, true);
    x = [media_azimutal(Pi), media_azimutal(Pr), descritor_picos(Pw, p), descritor_picos(Pr, p)];
end
