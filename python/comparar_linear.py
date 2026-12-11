"""Compara com o detector linear de picos de Mandelli et al. (2025), nas mesmas imagens."""
import numpy as np, pandas as pd, warnings
from scipy.stats import rankdata
from sklearn.metrics import roc_curve
from sklearn.model_selection import GroupKFold
warnings.filterwarnings("ignore")
ler = lambda c: pd.read_csv(f"resultados/v2/linear/{c}.csv", header=None, names=["cl", "id", "L8", "L16", "L8n", "L16n"], dtype={"cl": str, "id": str})
def auc(y, s): r = rankdata(s); n = y.sum(); return (r[y].sum() - n * (n + 1) / 2) / (n * (len(y) - n))
d = ler("limpo"); d["f"] = d.cl.str.startswith(("sbp_", "off_")); BR = ["real_raise", "real_div2k", "real_clic"]
C = d[d.cl.str.startswith("sbp_") | d.cl.isin(BR)].reset_index(drop=True); O = d[d.cl.str.startswith("of")]
V = ["L8", "L16", "L8n", "L16n"]; L, G, lim = [], [], []
def limiar(t, v):
    """Limiar do artigo: 5% de alarmes falsos em fotos reais (cada base com peso igual)."""
    t = t[~t.f]; w = t.cl.map(1 / t.cl.value_counts()).values; o = np.argsort(t[v].values); cw = np.cumsum(w[o]) / w.sum()
    return t[v].values[o][np.searchsorted(cw, .95)]
for v in V:
    y, s = C.f.values, C[v].values; fpr, tpr, _ = roc_curve(y, s); i = np.argmin(abs(1 - tpr - fpr)); p = np.zeros(len(C), bool)
    for tr, te in GroupKFold(5).split(C, groups=C.id): p[te] = s[te] > limiar(C.iloc[tr], v)
    sen, esp = p[y].mean(), (~p[~y]).mean(); pr = sen / (sen + 1 - esp); mcc = (sen + esp - 1) / np.sqrt((sen + 1 - esp) * (1 - sen + esp))
    u, inv = np.unique(C.id, return_inverse=True); pos = [np.where(inv == k)[0] for k in range(len(u))]; r = np.random.default_rng(0); b = []
    for _ in range(300): ix = np.concatenate([pos[k] for k in r.integers(0, len(u), len(u))]); b.append(auc(y[ix], s[ix]))
    e = dict(detector=v, AUC=auc(y, s), IC_inf=np.percentile(b, 2.5), IC_sup=np.percentile(b, 97.5), VP5=np.interp(.05, fpr, tpr), EER=(fpr[i] + 1 - tpr[i]) / 2, acuracia=(sen + esp) / 2, revocacao=sen, especificidade=esp, F1=2 * pr * sen / (pr + sen), MCC=mcc, OpenFake=auc(O.f.values, O[v].values))
    for b_ in BR + ["real_raise_red"]: k = d[(d.cl == b_) | d.cl.str.startswith("sbp_")]; e[b_] = auc(k.f.values, k[v].values)
    q75 = ler("q75"); sub = set(zip(q75.cl, q75.id)); k = d[[x in sub for x in zip(d.cl, d.id)]]; e["limpo_sub"] = auc(k.f.values, k[v].values)
    for q in ["q95", "q90", "q85", "q75", "q50", "d75", "g75", "r75"]: k = ler(q); e[q] = auc(k.cl.str.startswith("sbp_").values, k[v].values)
    L.append(e); lim.append(limiar(C, v))
    for g in sorted(C[C.f].cl.unique()): k = C[~C.f | (C.cl == g)]; G.append(dict(detector=v, gerador=g, AUC=auc(k.f.values, k[v].values)))
np.savetxt("modelo/linear_limiar.csv", np.array(lim)[None], delimiter=",", fmt="%.10g")
T = pd.DataFrame(L); T.to_csv("resultados/v2/comparacao_linear.csv", index=False, float_format="%.4f"); print(T.set_index("detector").T.round(3).to_string())
G = pd.DataFrame(G); G.to_csv("resultados/v2/comparacao_linear_gerador.csv", index=False, float_format="%.4f"); print(G.pivot(index="gerador", columns="detector", values="AUC").round(3).to_string())
