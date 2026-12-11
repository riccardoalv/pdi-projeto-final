"""Tenta separar a grade do JPEG da grade da IA. Uso: separar_jpeg.py <dir com csv de calibrar_jpeg.m> [final]
VARIANTE PRINCIPAL (fixada antes de qualquer resultado): 'cal A t' = top-hat original - referencia A.
Desenvolvimento so na base controlada; 'final' roda o teste externo (OpenFake)."""
import sys, glob, warnings, numpy as np, pandas as pd
from scipy.stats import rankdata, spearmanr
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")
W = sys.argv[1]
def ler(c):
    d = pd.concat([pd.read_csv(f, header=None) for f in sorted(glob.glob(f"{W}/o/{c}.*.csv"))]); return np.array(d[0].tolist()), np.array([str(x) for x in d[1]]), np.nan_to_num(d.iloc[:, 2:].values.astype(float))
CS = ["limpo", "q95", "q85", "q75", "q50"]; Q = {c: ler(c) for c in CS}; cl, gid, _ = Q["limpo"]
for c in CS: assert (Q[c][0] == cl).all() and (Q[c][1] == gid).all(), c
fake = np.char.startswith(cl, "sbp_"); u = np.unique(gid); r = np.random.default_rng(42); fd = dict(zip(r.permutation(u), np.arange(len(u)) % 5)); fold = np.array([fd[i] for i in gid])
a = np.arange; AZ = a(128); tO, cO, tA, cA, tB, cB = [a(128 + 30 * k, 158 + 30 * k) for k in range(6)]
pos = [(x, y) for x in range(-4, 4) for y in range(-4, 4) for x2, y2 in [((-x + 4) % 8 - 4, (-y + 4) % 8 - 4)] if (x > x2 or (x == x2 and y >= y2)) and not (x % 4 == 0 and y % 4 == 0)]
assert len(pos) == 30
P4 = np.array([x % 2 == 0 and y % 2 == 0 for x, y in pos]); EX = np.array([x == 0 or y == 0 for x, y in pos]); NY = np.array([x == -4 or y == -4 for x, y in pos])
def grupos(V):
    m = lambda k: V[:, k].mean(1); return np.c_[m(P4) - m(~P4), m(EX) - m(~EX), m(NY) - m(~NY), m(EX & P4) - m(EX & ~P4), np.sort(V, 1)[:, -5:].mean(1) - np.median(V, 1)]
norm = lambda V: (V - V.mean(1, keepdims=True)) / (V.std(1, keepdims=True) + 1e-6)
class Var:
    def __init__(s, f, ajuste=None): s.f, s.ajuste = f, ajuste
def proj(k, dest):   # subespaco do JPEG estimado SO com fotos reais do treino (qX - limpo)
    def aj(tr):
        m = tr & ~fake; D = np.vstack([Q[q][2][m][:, dest] - Q["limpo"][2][m][:, dest] for q in CS[1:]])
        return np.linalg.svd(D, full_matrices=False)[2][:k]
    return aj
tira = lambda V, B: V - V @ B.T @ B
VAR = {"Durall": Var(lambda X, b: X[:, AZ]), "picos v2": Var(lambda X, b: X[:, tO]), "Durall + v2": Var(lambda X, b: np.c_[X[:, AZ], X[:, tO]]),
       "1a padrao normalizado": Var(lambda X, b: norm(X[:, tO])), "1b razoes de grupos": Var(lambda X, b: grupos(X[:, tO])),
       **{f"1c projecao k={k}": Var(lambda X, b: tira(X[:, tO], b), proj(k, tO)) for k in (1, 2, 4, 8)},
       "* 2 cal A t (PRINCIPAL)": Var(lambda X, b: X[:, tO] - X[:, tA]), "2 cal A t+c": Var(lambda X, b: np.c_[X[:, tO] - X[:, tA], X[:, cO] - X[:, cA]]),
       "2 cal B t": Var(lambda X, b: X[:, tO] - X[:, tB]), "2 original e ref A": Var(lambda X, b: np.c_[X[:, tO], X[:, tA]]),
       "2 cal A + projecao k=4": Var(lambda X, b: tira(X[:, tO] - X[:, tA], b), proj(4, tO)), "Durall + cal A t": Var(lambda X, b: np.c_[X[:, AZ], X[:, tO] - X[:, tA]])}
def pesos(c, f):
    w = np.zeros(len(c))
    for l in (True, False):
        k = np.unique(c[f == l])
        for q in k: m = c == q; w[m] = .5 / len(k) / m.sum()
    return w * len(c)
def treina(v, tr, conds):
    b = v.ajuste(tr) if v.ajuste else None; X = np.vstack([v.f(Q[q][2][tr], b) for q in conds]); f = np.tile(fake[tr], len(conds)); c = np.tile(cl[tr], len(conds))
    m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)).fit(X, f, logisticregression__sample_weight=pesos(c, f)); return lambda Z: m.decision_function(v.f(Z, b))
def auc(y, s): k = rankdata(s); n = y.sum(); return (k[y].sum() - n * (n + 1) / 2) / (n * (len(y) - n))
def oof(v, conds, tira_base=None):
    o = {q: np.full(len(cl), np.nan) for q in CS}
    for k in range(5):
        f = treina(v, (fold != k) & (cl != tira_base), conds)
        for q in CS: o[q][fold == k] = f(Q[q][2][fold == k])
    return o
if "final" not in sys.argv:
    L = []
    for n, v in VAR.items():
        o = oof(v, CS); y = fake; mx = lambda qr, qi: np.where(y, o[qi], o[qr]); d = dict(variante=n, limpo=auc(y, o["limpo"]), q95=auc(y, o["q95"]), q75=auc(y, o["q75"]), q50=auc(y, o["q50"]), real75_IAlimpa=auc(y, mx("q75", "limpo")), reallimpo_IA75=auc(y, mx("limpo", "q75")), real95_IA75=auc(y, mx("q95", "q75")), real75_IA95=auc(y, mx("q75", "q95")))
        for b in ("real_raise", "real_div2k", "real_clic"):
            ob = oof(v, CS, b); m = fake | (cl == b); d["sem_" + b[5:]] = auc(y[m], ob["q75"][m])
        d["MEDIA_DEV"] = np.mean([x for k, x in d.items() if k != "variante"]); L.append(d)
    T = pd.DataFrame(L); T.to_csv("resultados/v2/separar_jpeg_controlada.csv", index=False, float_format="%.4f"); print(T.round(3).to_string())
    for q in CS: e = Q[q][2][:, -2]; print(q, "Q estimado p10/50/90:", np.percentile(e, [10, 50, 90]), "detectado real/IA", (e[~fake] < 100).mean().round(2), (e[fake] < 100).mean().round(2))
    z = lambda q, k, f: Q[q][2][fake == f][:, k].mean().round(3)
    for q in CS: print(q, "media t: original real/IA", z(q, tO, False), z(q, tO, True), "| refA", z(q, tA, False), z(q, tA, True), "| refB", z(q, tB, False), z(q, tB, True))
else:
    co, go, X = ler("openfake"); y = np.char.startswith(co, "off_"); e = X[:, -2]; L, sc = [], {}; todo = np.ones(len(cl), bool); g = np.random.default_rng(0)
    BI = [g.integers(0, len(y), len(y)) for _ in range(500)]
    for conds, t in ((CS, "com JPEG"), (["limpo"], "limpo")):
        for n, v in VAR.items():
            s = treina(v, todo, conds)(X); sc[n, t] = s; b = [auc(y[i], s[i]) for i in BI]; di = np.percentile([x - auc(y[i], sc["picos v2", t][i]) for x, i in zip(b, BI)], [2.5, 97.5]) if n not in ("Durall",) else [np.nan] * 2
            est = [(k, auc(y[k], s[k]), k.sum()) for lo, hi in ((40, 80), (80, 90), (90, 95), (95, 99), (99, 101)) for k in [(e >= lo) & (e < hi)] if y[k].sum() > 30 and (~y[k]).sum() > 30]
            L.append(dict(treino=t, variante=n, AUC=auc(y, s), lo=np.percentile(b, 2.5), hi=np.percentile(b, 97.5), dif_v2_lo=di[0], dif_v2_hi=di[1], especif=(s[~y] <= 0).mean(), revoc=(s[y] > 0).mean(), docci=auc(y[y | (co == "ofr_docci")], s[y | (co == "ofr_docci")]), imagenet=auc(y[y | (co == "ofr_imagenet")], s[y | (co == "ofr_imagenet")]), corr_Q=spearmanr(s, e)[0], AUC_mesmaQ=np.average([x for _, x, _ in est], weights=[m for *_, m in est]) if est else np.nan))
    T = pd.DataFrame(L); T.to_csv("resultados/v2/separar_jpeg_openfake.csv", index=False, float_format="%.4f"); print(T.round(3).to_string())
    print("AUC so da qualidade estimada (Q alto = IA):", auc(y, e).round(3)); print(pd.DataFrame(dict(c=co, e=e)).groupby("c").e.describe(percentiles=[.1, .5, .9]).round(0).to_string())
    pd.DataFrame([dict(gerador=c, **{n: auc(y[k], sc[n, "com JPEG"][k]) for n in VAR}) for c in np.unique(co[y]) for k in [~y | (co == c)]]).round(3).to_csv("resultados/v2/separar_jpeg_gerador.csv", index=False)
    for c in ("ofr_docci", "ofr_imagenet"): print(c, "t original", X[co == c][:, tO].mean().round(3), "refA", X[co == c][:, tA].mean().round(3), "refB", X[co == c][:, tB].mean().round(3))
    print("IA t original", X[y][:, tO].mean().round(3), "refA", X[y][:, tA].mean().round(3))
