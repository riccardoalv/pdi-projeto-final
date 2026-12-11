"""Treina e avalia os classificadores a partir dos CSV extraidos no Octave.
Uso: python3 python/experimentos.py   (executar na raiz do projeto)"""
import json, warnings
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score, roc_curve)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
warnings.filterwarnings("ignore")
CSV, OUT = Path("resultados/csv"), Path("resultados"); SEED = 42
GER = {"stable-diffusion-1-4": "SD 1.4", "stable-diffusion-xl": "SD-XL",
       "midjourney-v5": "Midjourney v5", "dalle3": "DALL-E 3"}
REAL = "real_raise"
a = np.arange
COLS = {"Azimutal (baseline)": a(0, 128), "Residuo + azimutal": a(128, 256),
        "Imagem + picos": a(256, 306), "Residuo + picos (proposta)": a(306, 356),
        "Baseline + proposta": np.r_[a(0, 128), a(306, 356)]}
SUB = {"So segmentacao (15)": a(306, 321), "So harmonicos (35)": a(321, 356)}
BASE, PROP, COMB = "Azimutal (baseline)", "Residuo + picos (proposta)", "Baseline + proposta"

def ler(c, s="q0"):
    return pd.read_csv(CSV / f"{c}_{s}.csv", header=None, index_col=0)
def lr(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000, class_weight="balanced"))
def svm(): return make_pipeline(StandardScaler(), SVC(class_weight="balanced"))

ids = sorted(set.intersection(*[set(ler(c).index) for c in [REAL, *GER]]))
print("cenas pareadas:", len(ids))
def junta(gers, s="q0"):
    X = [ler(REAL, s).loc[ids].values] + [ler(g, s).loc[ids].values for g in gers]
    return (np.vstack(X), np.r_[np.zeros(len(ids)), np.ones(len(ids) * len(gers))].astype(int),
            np.tile(ids, 1 + len(gers)), np.r_[[REAL] * len(ids), np.repeat(gers, len(ids))])
def folds(X, y, g): return list(StratifiedGroupKFold(5, shuffle=True, random_state=SEED).split(X, y, g))
def oof(X, y, g, cols, mk=lr, Xt=None):
    """Escores fora da amostra; treina em X, testa em Xt (mesmas cenas, outra condicao)."""
    Xt = X if Xt is None else Xt; s = np.zeros(len(y))
    for tr, te in folds(X, y, g):
        m = mk().fit(X[tr][:, cols], y[tr]); s[te] = m.decision_function(Xt[te][:, cols])
    return s
def boot(y, g, f, n=1000):
    """IC 95% por bootstrap das cenas (nao das imagens)."""
    r = np.random.default_rng(SEED); pos = {i: np.where(g == i)[0] for i in ids}; v = []
    for _ in range(n):
        ix = np.concatenate([pos[i] for i in r.choice(ids, len(ids))]); v.append(f(ix))
    return np.percentile(v, [2.5, 97.5])
def met(y, s):
    p = (s > 0).astype(int); tn, fp, fn, tp = confusion_matrix(y, p).ravel()
    return dict(AUC=roc_auc_score(y, s), acuracia=accuracy_score(y, p), precisao=precision_score(y, p, zero_division=0),
                revocacao=recall_score(y, p), F1=f1_score(y, p), acur_balanceada=(tp/(tp+fn)+tn/(tn+fp))/2, TN=tn, FP=fp, FN=fn, TP=tp)

# 1. por gerador + todos
L = []; todos = {}
for nome, gs in [*((GER[g], [g]) for g in GER), ("Todos", list(GER))]:
    X, y, g, _ = junta(gs); sc = {}
    for cl, mk in [("RegLog", lr), ("SVM-RBF", svm)]:
        for d, c in {**COLS, **SUB}.items():
            s = oof(X, y, g, c, mk); lo, hi = boot(y, g, lambda ix: roc_auc_score(y[ix], s[ix]))
            L.append(dict(gerador=nome, classificador=cl, descritor=d, IC_inf=lo, IC_sup=hi, **met(y, s)))
            if cl == "RegLog": sc[d] = s
    for d in [PROP, COMB]:
        df = lambda ix, d=d: roc_auc_score(y[ix], sc[d][ix]) - roc_auc_score(y[ix], sc[BASE][ix])
        lo, hi = boot(y, g, df); L.append(dict(gerador=nome, classificador="RegLog", descritor=f"DIF {d} - baseline", AUC=df(np.arange(len(y))), IC_inf=lo, IC_sup=hi))
    if nome == "Todos": todos = (y, sc)
T = pd.DataFrame(L); T.to_csv(OUT / "tabela_principal.csv", index=False, float_format="%.4f")

# 2. generalizacao: deixa um gerador de fora (cenas de teste tambem nao vistas)
L = []
X, y, g, cl = junta(list(GER))
for fora in GER:
    for d, c in COLS.items():
        s = np.full(len(y), np.nan)
        for tr, te in folds(X, y, g):
            tr = tr[cl[tr] != fora]; te = te[(cl[te] == fora) | (cl[te] == REAL)]
            s[te] = lr().fit(X[tr][:, c], y[tr]).decision_function(X[te][:, c])
        k = ~np.isnan(s); L.append(dict(fora=GER[fora], descritor=d, **met(y[k], s[k])))
G = pd.DataFrame(L); G.to_csv(OUT / "generalizacao.csv", index=False, float_format="%.4f")

# 3. JPEG
L = []
for q in [0, 95, 85, 75, 50]:
    Xq = junta(list(GER), f"q{q}")[0]
    for d, c in COLS.items():
        for prot, s in [("treino sem JPEG", oof(X, y, g, c, Xt=Xq)), ("treino com mesmo JPEG", oof(Xq, y, g, c))]:
            L.append(dict(Q=q or 100, protocolo=prot, descritor=d, **met(y, s), FPR=((s > 0) & (y == 0)).sum() / (y == 0).sum()))
    # assimetrico: so as REAIS comprimidas (cenario comum na internet), treino sem JPEG
    Xm = np.where((y == 0)[:, None], Xq, X)
    for d, c in COLS.items():
        s = oof(X, y, g, c, Xt=Xm); L.append(dict(Q=q or 100, protocolo="so reais com JPEG", descritor=d, **met(y, s), FPR=((s > 0) & (y == 0)).mean() / (y == 0).mean()))
J = pd.DataFrame(L); J.to_csv(OUT / "robustez_jpeg.csv", index=False, float_format="%.4f")

# 4. reais de outras bases: falsos positivos
L = []
for b in ["real_kodak", "real_div2k"]:
    for qq in ["q0", "q75"]:
        if not (CSV / f"{b}_{qq}.csv").exists(): continue
        Z = ler(b, qq).values
        for d, c in COLS.items():
            s = lr().fit(X[:, c], y).decision_function(Z[:, c]); L.append(dict(base=b, jpeg=qq, n=len(Z), descritor=d, taxa_falso_positivo=(s > 0).mean()))
E_ = pd.DataFrame(L); E_.to_csv(OUT / "reais_externas.csv", index=False, float_format="%.4f")

# 5. sensibilidade aos parametros (so descritores da segmentacao, que dependem deles)
L = []
for s_, nome in [("q0", "k=3, raio=3 (padrao)"), *[(f"k{k}", f"k={k}, raio=3") for k in (2, 4, 5)], *[(f"r{r}", f"k=3, raio={r}") for r in (1, 2, 5)]]:
    Xs = junta(list(GER), s_)[0]
    L.append(dict(config=nome, AUC_segmentacao=roc_auc_score(y, oof(Xs, y, g, SUB["So segmentacao (15)"])), AUC_proposta=roc_auc_score(y, oof(Xs, y, g, COLS[PROP])),
                  picos_real=np.median(Xs[y == 0, 306]), picos_IA=np.median(Xs[y == 1, 306]), harm_real=Xs[y == 0, 308].mean(), harm_IA=Xs[y == 1, 308].mean()))
P_ = pd.DataFrame(L); P_.to_csv(OUT / "sensibilidade.csv", index=False, float_format="%.4f")

# figuras
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
cores = {BASE: "#6b7280", "Residuo + azimutal": "#9ca3af", "Imagem + picos": "#d97706", PROP: "#2563eb", COMB: "#059669"}
rot = {BASE: "Azimutal (Durall)", PROP: "Picos (proposta)", COMB: "Combinação"}
f, ax = plt.subplots(1, 2, figsize=(7, 2.7))
yy, sc = todos
for d in rot:
    fp, tp, _ = roc_curve(yy, sc[d]); ax[0].plot(fp, tp, color=cores[d], label=f"{rot[d]}: {roc_auc_score(yy, sc[d]):.3f}")
ax[0].plot([0, 1], [0, 1], "k:", lw=.8); ax[0].set(xlabel="Falsos positivos", ylabel="Verdadeiros positivos", title="(a) ROC, todos os geradores"); ax[0].legend(fontsize=7, frameon=False, loc="lower right")
for d in rot:
    for prot, ls in [("treino sem JPEG", "-"), ("treino com mesmo JPEG", "--")]:
        t = J[(J.descritor == d) & (J.protocolo == prot)]; ax[1].plot(range(len(t)), t.AUC, ls, color=cores[d], marker="o", ms=3)
ax[1].axhline(.5, color="k", ls=":", lw=.8); ax[1].set_xticks(range(5), ["sem", "95", "85", "75", "50"]); ax[1].set(xlabel="Qualidade JPEG", ylabel="AUC", title="(b) JPEG: — treino sem, - - treino com")
f.tight_layout(); f.savefig(OUT / "roc_jpeg.png", dpi=220)

pd.set_option("display.width", 220, "display.max_columns", 30, "display.max_rows", 200)
print(T[T.classificador == "RegLog"].round(3).to_string()); print(T[T.classificador == "SVM-RBF"][["gerador", "descritor", "AUC"]].pivot(index="descritor", columns="gerador", values="AUC").round(3))
print(G.pivot(index="descritor", columns="fora", values="AUC").round(3))
print(J.pivot_table(index=["protocolo", "descritor"], columns="Q", values="AUC").round(3)); print(J.pivot_table(index=["protocolo", "descritor"], columns="Q", values="FPR").round(3))
print(E_.pivot_table(index="descritor", columns=["base", "jpeg"], values="taxa_falso_positivo").round(3)); print(P_.round(3))
