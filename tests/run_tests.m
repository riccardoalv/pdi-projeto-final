% octave tests/run_tests.m
pkg load image
aqui = fileparts(mfilename("fullpath"));
addpath(fullfile(aqui, "..", "src"));
p = parametros();
rand("seed", 1); randn("seed", 1);

% azimutal: espectro constante -> vetor nulo de N/2 componentes
v = media_azimutal(7 * ones(256));
assert(size(v), [1 128]); assert(v, zeros(1, 128), 1e-9);

% residuo: imagem constante -> zero
assert(residuo_ruido(0.5 * ones(64)), zeros(64), 1e-12);

% espectro: cosseno de periodo 8 em x -> pico em u = N/8
[X, Y] = meshgrid(0:255);
P = espectro_medio(cos(2 * pi * X / 8), 256, true);
[~, i] = max(P(:)); [y, x] = ind2sub([256 256], i);
assert(y, 129); assert(abs(x - 129), 32);

% padrao 8x8 periodico e detectado sobre harmonicos; ruido puro nao
R = randn(512);
[X, Y] = meshgrid(0:511);
Z = R + 0.5 * cos(2 * pi * X / 8) .* cos(2 * pi * Y / 8);
d0 = descritor_picos(espectro_medio(R, 256, true), p);
d1 = descritor_picos(espectro_medio(Z, 256, true), p);
assert(numel(d0), 50);
assert(d1(3) >= 4); assert(d1(17) > d0(17) + 1);

assert(numel(extrair(rand(512), p)), 128 * 2 + 50 * 2);
assert(degradar(rand(64), 0) <= 1);
disp("todos os testes passaram");
