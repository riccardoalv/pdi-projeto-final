"""Confirmacao em dados ineditos: reais CLIC 2020 e geradores Firefly, SD 1.3 e SD 2 (cenas novas).
Nada foi ajustado com estes dados."""
import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")
a = np.arange
pic = a(323, 356)[[i for i in range(33) if i not in (0, 1, 5)]]; az = a(0, 128)
M = {"Azimutal (Durall)": [az], "Picos sem N/2": [pic]}
TR, NV = ["stable-diffusion-1-4", "stable-diffusion-xl", "midjourney-v5", "dalle3"], ["conf_firefly", "conf_stable-diffusion-1-3", "conf_stable-diffusion-2"]
def ler(c, q=0):
    return pd.read_csv(f"resultados/csv/{c}_q{q}.csv", header=None, index_col=0).values
F = np.vstack([ler(g) for g in TR]); R, D = ler("real_raise"), ler("real_div2k"); L = []
def ajusta(Rs, gr):
    X = np.vstack(Rs + [F]); y = np.r_[np.zeros(len(X) - len(F)), np.ones(len(F))]
    w = np.r_[np.concatenate([np.full(len(r), .5 / len(Rs) / len(r)) for r in Rs]), np.full(len(F), .5 / len(F))] * len(y); ms = []
    for c in gr:
        m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000)).fit(X[:, c], y, logisticregression__sample_weight=w); ms.append((m, c, m.decision_function(X[:, c]).std()))
    return lambda Z: np.mean([m.decision_function(Z[:, c]) / s for m, c, s in ms], 0)
auc = lambda s, f: roc_auc_score(np.r_[s * 0, f * 0 + 1], np.r_[s, f])
for t, Rs in {"RAISE": [R], "RAISE+DIV2K": [R, D]}.items():
    fs = {n: ajusta(Rs, g) for n, g in M.items()}
    for q in (0, 75):
        Z = ler("conf_real_clic", q); gs = [ler(g, q) for g in NV]; sc = {n: (f(Z), [f(x) for x in gs]) for n, f in fs.items()}
        r = np.random.default_rng(0); B = {n: [] for n in M}
        for _ in range(500):
            i = r.integers(0, len(Z), len(Z)); j = [r.integers(0, len(x), len(x)) for x in gs]
            for n, (s, f) in sc.items(): B[n].append(auc(s[i], np.concatenate([x[k] for x, k in zip(f, j)])))
        B = {n: np.array(v) for n, v in B.items()}
        for n, (s, f) in sc.items():
            c = np.percentile(B[n], [2.5, 97.5]); d = np.percentile(B["Picos sem N/2"] - B["Azimutal (Durall)"], [2.5, 97.5])
            L.append(dict(treino=t, jpeg=q, metodo=n, AUC=auc(s, np.concatenate(f)), IC_inf=c[0], IC_sup=c[1], **{g[5:]: auc(s, x) for g, x in zip(NV, f)}, FPR=(s > 0).mean(), TPR=(np.concatenate(f) > 0).mean(), dif_picos_durall_inf=d[0], dif_picos_durall_sup=d[1]))
T = pd.DataFrame(L); T.to_csv("resultados/confirmacao.csv", index=False, float_format="%.4f"); print(T.round(3).to_string())
