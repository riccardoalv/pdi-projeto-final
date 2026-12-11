function p = parametros()
    % Parametros padrao do pipeline (fixados antes dos experimentos).
    p.N = 256;      % lado do bloco da DFT
    p.lado = 512;   % recorte central maximo (4 blocos de 256)
    p.raio = 3;     % raio do disco do top-hat
    p.k = 3;        % limiar = media + k * desvio
    p.eixo = 3;     % semi-largura da faixa excluida em torno dos eixos
end
