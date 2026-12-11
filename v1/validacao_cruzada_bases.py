"""O detector aprende 'IA' ou aprende 'RAISE'? Troca/mistura a base de fotos reais.
Uso: python3 python/validacao_cruzada_bases.py"""
import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings("ignore")
a = np.arange
COLS = {"Azimutal (baseline)": a(0, 128), "Residuo + azimutal": a(128, 256), "Imagem + picos": a(256, 306),
        "Residuo + picos (proposta)": a(306, 356), "Baseline + proposta": np.r_[a(0, 128), a(306, 356)],
        "So harmonicos (35)": a(321, 356),
        # analise exploratoria (posterior): sem os 3 harmonicos de Nyquist, onde aparece o mosaico Bayer
        "Harmonicos sem N/2 (30)": a(323, 356)[[i for i in range(33) if i not in (0, 1, 5)]]}
GER = ["stable-diffusion-1-4", "stable-diffusion-xl", "midjourney-v5", "dalle3"]
ler = lambda c: pd.read_csv(f"resultados/csv/{c}_q0.csv", header=None, index_col=0)
R, D, K = ler("real_raise"), ler("real_div2k").values, ler("real_kodak").values
F = {g: ler(g) for g in GER}; ids = np.array(sorted(R.index)); rng = np.random.default_rng(42)
L = []
for rep in range(5):
    pi = rng.permutation(ids); A, B = pi[:75], pi[75:]; pd_ = rng.permutation(len(D)); DA, DB = D[pd_[:50]], D[pd_[50:]]
    Ft = np.vstack([F[g].loc[A].values for g in GER]); Fe = np.vstack([F[g].loc[B].values for g in GER])
    Rt, Re = R.loc[A].values, R.loc[B].values
    for treino, reais in {"RAISE": Rt, "DIV2K": DA, "RAISE+DIV2K": np.vstack([Rt, DA])}.items():
        X = np.vstack([reais, Ft]); y = np.r_[np.zeros(len(reais)), np.ones(len(Ft))]
        # peso igual a cada base real
        w = np.where(y == 1, .5 / len(Ft), .5 / len(reais))
        if treino == "RAISE+DIV2K": w[:len(Rt)] = .25 / len(Rt); w[len(Rt):len(reais)] = .25 / len(DA)
        w *= len(y)
        for d, c in COLS.items():
            m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000)).fit(X[:, c], y, logisticregression__sample_weight=w)
            sf = m.decision_function(Fe[:, c])
            for teste, Z in {"RAISE": Re, "DIV2K": DB, "Kodak": K}.items():
                s = m.decision_function(Z[:, c])
                L.append(dict(treino=treino, teste=teste, descritor=d, AUC=roc_auc_score(np.r_[np.zeros(len(s)), np.ones(len(sf))], np.r_[s, sf]), FPR=(s > 0).mean(), TPR=(sf > 0).mean()))
T = pd.DataFrame(L).groupby(["treino", "teste", "descritor"]).mean().reset_index()
T.to_csv("resultados/validacao_bases.csv", index=False, float_format="%.4f")
for v in ["AUC", "FPR"]: print(v); print(T.pivot(index="descritor", columns=["treino", "teste"], values=v).round(2).to_string())
# separabilidade entre bases reais
from sklearn.model_selection import cross_val_score
for d, c in COLS.items():
    X = np.vstack([R.values, D])[:, c]; y = np.r_[np.zeros(len(R)), np.ones(len(D))]
    print("RAISE x DIV2K (ambas reais)", d, round(cross_val_score(make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000, class_weight="balanced")), X, y, cv=5, scoring="roc_auc").mean(), 3))
pos = [(p, q) for p in range(-4, 4) for q in range(-4, 4) if not (p == q == 0) and (p > (mp := (-p + 4) % 8 - 4) or (p == mp and q >= (-q + 4) % 8 - 4))]
H = pd.DataFrame({n: np.median(x[:, 323:356], 0) for n, x in {"raise": R.values, "div2k": D, "kodak": K, **{g: F[g].values for g in GER}}.items()}, index=pos)
H["AUC1"] = [roc_auc_score(np.r_[np.zeros(150), np.ones(600)], np.r_[R.values[:, 323 + i], np.vstack([F[g].values for g in GER])[:, 323 + i]]) for i in range(33)]
print(H.round(2).to_string())

# separacao dentro da RAISE, com validacao cruzada por cena, sem N/2
from sklearn.model_selection import StratifiedGroupKFold
X = np.vstack([R.loc[ids].values] + [F[g].loc[ids].values for g in GER]); y = np.r_[np.zeros(150), np.ones(600)]; g = np.tile(ids, 5); cl = np.repeat(["r"] + GER, 150)
for d in ["So harmonicos (35)", "Harmonicos sem N/2 (30)"]:
    s = np.zeros(750)
    for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=42).split(X, y, g):
        s[te] = make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000, class_weight="balanced")).fit(X[tr][:, COLS[d]], y[tr]).decision_function(X[te][:, COLS[d]])
    print(d, "AUC RAISE: todos", round(roc_auc_score(y, s), 3), {q: round(roc_auc_score(y[(cl == "r") | (cl == q)], s[(cl == "r") | (cl == q)]), 3) for q in GER})
# modelo da ferramenta: reais de RAISE + DIV2K com peso igual
X = np.vstack([R.values, D] + [F[q].values for q in GER]); y = np.r_[np.zeros(250), np.ones(600)]
w = np.r_[np.full(150, .25/150), np.full(100, .25/100), np.full(600, .5/600)] * 850
for n, d in [("azimutal", "Azimutal (baseline)"), ("picos", "Residuo + picos (proposta)"), ("combinado", "Baseline + proposta")]:
    m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000)).fit(X[:, COLS[d]], y, logisticregression__sample_weight=w)
    cw = m[-1].coef_[0] / m[0].scale_; b = m[-1].intercept_[0] - (cw * m[0].mean_).sum()
    np.savetxt(f"modelo/{n}.csv", np.r_[b, cw][None], delimiter=",", fmt="%.10g")
# figura
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
f, ax = plt.subplots(1, 2, figsize=(7, 2.6))
ds = ["Azimutal (baseline)", "Residuo + picos (proposta)", "Baseline + proposta"]; co = ["#6b7280", "#2563eb", "#059669"]; ro = ["Azimutal", "Picos", "Combinação"]
q = lambda tr, te, d: T[(T.treino == tr) & (T.teste == te) & (T.descritor == d)].AUC.item()
cen = [("RAISE", "RAISE"), ("RAISE", "DIV2K"), ("RAISE", "Kodak"), ("RAISE+DIV2K", "Kodak")]
for j, d in enumerate(ds): ax[0].bar(np.arange(4) + (j - 1) * .26, [q(*c, d) for c in cen], .24, color=co[j], label=ro[j])
ax[0].axhline(.5, color="k", ls=":", lw=.8); ax[0].set_xticks(range(4), ["RAISE\n→RAISE", "RAISE\n→DIV2K", "RAISE\n→Kodak", "RAISE+DIV2K\n→Kodak"], fontsize=7.5); ax[0].set(ylim=(.3, 1.12), ylabel="AUC", title="(a) Reais: treino → teste"); ax[0].legend(fontsize=7, frameon=False, ncol=3, loc="upper right")
lab = ["RAISE\n(real)", "DIV2K\n(real)", "Kodak\n(real)", "SD 1.4", "SD-XL", "MJ v5", "DALL-E 3"]; cs = ["#d97706"] * 3 + ["#2563eb"] * 4
ax[1].bar(range(7), [H.iloc[0][c] for c in ["raise", "div2k", "kodak"] + GER], color=cs); ax[1].set_xticks(range(7), lab, fontsize=6.5); ax[1].set(ylabel="Contraste mediano (log)", title="(b) Pico em (N/2, N/2)")
f.tight_layout(); f.savefig("resultados/vies_bases.png", dpi=220)
