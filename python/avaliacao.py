"""Avaliacao completa (bases ampliadas). Entrada: resultados/csv2/*.csv. Saida: resultados/v2/*.csv
Protocolo: desenvolvimento na base CONTROLADA; a OpenFake (JPEG nativo) so e usada como teste externo."""
import json, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import rankdata
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, matthews_corrcoef, roc_curve
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
warnings.filterwarnings("ignore")
OUT = Path("resultados/v2"); OUT.mkdir(exist_ok=True, parents=True)
a = np.arange
def N_(j): return a(356 + 60 * j, 356 + 60 * j + 30), a(386 + 60 * j, 386 + 60 * j + 30)   # contraste, top-hat
CAND = {f"{n} N={k}": v for j, k in enumerate((128, 256, 512)) for n, v in
        {"contraste": N_(j)[0], "top-hat": N_(j)[1], "contraste+top-hat": np.r_[N_(j)]}.items()}
def ler(c):
    d = pd.read_csv(f"resultados/csv2/{c}.csv", header=None); d[0] = d[0].astype(str); d[1] = d[1].astype(str)
    assert d.shape[1] == 538, d.shape; return d[0].values, d[1].values, np.nan_to_num(d.iloc[:, 2:].values.astype(float))
cl, gid, X = ler("limpo"); fake = np.array([c.startswith(("sbp_", "off_")) for c in cl])
ctrl = np.array([c.startswith("sbp_") or c in ("real_raise", "real_div2k", "real_clic") for c in cl])
opf = np.array([c.startswith("of") for c in cl]); GER = sorted({c for c in cl if c.startswith("sbp_")}); BR = ["real_raise", "real_div2k", "real_clic"]

def pesos(c, f):
    """Reais e falsas pesam metade cada; dentro de cada lado, cada base/gerador pesa igual."""
    w = np.zeros(len(c))
    for lado in (True, False):
        k = np.unique(c[f == lado])
        for q in k: m = c == q; w[m] = .5 / len(k) / m.sum()
    return w * len(c)
def treina(Xt, c, f, cols, mk="lr"):
    w = pesos(c, f)
    clf = {"lr": LogisticRegression(max_iter=3000), "svm": SVC(C=1.), "rf": RandomForestClassifier(300, min_samples_leaf=3, n_jobs=16, random_state=0)}[mk]
    m = make_pipeline(StandardScaler(), clf); m.fit(Xt[:, cols], f.astype(int), **{clf.__class__.__name__.lower() + "__sample_weight": w})
    return (lambda Z: m.predict_proba(Z[:, cols])[:, 1] - .5) if mk == "rf" else (lambda Z: m.decision_function(Z[:, cols]))
def auc(y, s):
    r = rankdata(s); n1 = y.sum(); n0 = len(y) - n1
    return (r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
def metricas(y, s):
    y = np.asarray(y, bool); p = s > 0; tp, fp, fn, tn = (p & y).sum(), (p & ~y).sum(), (~p & y).sum(), (~p & ~y).sum()
    fpr, tpr, _ = roc_curve(y, s); i = np.argmin(abs(1 - tpr - fpr)); sen, esp = tp / (tp + fn), tn / (tn + fp)
    w = np.where(y, .5 / y.sum(), .5 / (~y).sum()); prec = sen / (sen + 1 - esp) if sen + 1 - esp > 0 else 0   # prevalencia 50%
    return dict(AUC=auc(y, s), AP=average_precision_score(y, s, sample_weight=w), acuracia=(sen + esp) / 2, precisao=prec, revocacao=sen, especificidade=esp,
                F1=2 * prec * sen / (prec + sen) if prec + sen else 0, MCC=matthews_corrcoef(y, p, sample_weight=w), EER=(fpr[i] + 1 - tpr[i]) / 2,
                TPR_FPR5=np.interp(.05, fpr, tpr), TPR_FPR1=np.interp(.01, fpr, tpr), Brier=brier_score_loss(y, 1 / (1 + np.exp(-np.clip(s, -30, 30))), sample_weight=w),
                n_real=(~y).sum(), n_IA=y.sum(), VN=tn, FP=fp, FN=fn, VP=tp)
def grupos_boot(g, n=300, seed=0):
    u, inv = np.unique(g, return_inverse=True); pos = [np.where(inv == k)[0] for k in range(len(u))]; r = np.random.default_rng(seed)
    for _ in range(n): yield np.concatenate([pos[k] for k in r.integers(0, len(u), len(u))])
rng = np.random.default_rng(42)
u = np.unique(gid); fold_de = dict(zip(rng.permutation(u), np.arange(len(u)) % 5)); fold = np.array([fold_de[i] for i in gid])   # por cena
def oof(mask, cols, mk="lr", treino_extra=None):
    s = np.full(len(X), np.nan)
    for k in range(5):
        tr = mask & (fold != k); te = mask & (fold == k); s[te] = treina(X[tr], cl[tr], fake[tr], cols, mk)(X[te])
    return s
salva = lambda L, n: (pd.DataFrame(L).to_csv(OUT / f"{n}.csv", index=False, float_format="%.4f"), pd.DataFrame(L))[1]

# 0. escolha da assinatura v2 (so na base controlada): troca de base real
def troca(cols):
    L = []
    for b in BR:
        s = np.full(len(X), np.nan)
        for k in range(5):
            tr = ctrl & (cl != b) & (fold != k); te = ctrl & ((cl == b) | fake) & (fold == k); s[te] = treina(X[tr], cl[tr], fake[tr], cols)(X[te])
        m = ~np.isnan(s); L.append(metricas(fake[m], s[m]))
    return L
sel = salva([dict(assinatura=n, AUC_fora=np.mean([x["AUC"] for x in troca(c)])) for n, c in CAND.items()], "selecao_assinatura"); print(sel.round(3).to_string())
melhor = sel.loc[sel.AUC_fora.idxmax(), "assinatura"]; V2 = CAND[melhor]; print("v2 =", melhor)
M = {"Durall (azimutal)": a(0, 128), "Picos v1 (com N/2)": a(306, 356), "Picos v2 (sem N/2)": V2, "Durall + picos v2": np.r_[a(0, 128), V2]}
EXTRA = {"Residuo + azimutal": a(128, 256), "Imagem + picos v1": a(256, 306), "So segmentacao (15)": a(306, 321), "Durall + picos v1": np.r_[a(0, 128), a(306, 356)]}

# 1. base controlada, validacao cruzada por cena
L, sc = [], {}
for n, c in {**M, **EXTRA}.items(): sc[n] = oof(ctrl, c)
for n, s in sc.items():
    b = [auc(fake[ctrl][i], s[ctrl][i]) for i in grupos_boot(gid[ctrl])] if n in M or n in EXTRA else [0]
    L.append(dict(metodo=n, IC_inf=np.percentile(b, 2.5), IC_sup=np.percentile(b, 97.5), **metricas(fake[ctrl], s[ctrl])))
E1 = salva(L, "principal"); print(E1.round(3).to_string())
np.savez(OUT / "escores.npz", y=fake[ctrl], cl=cl[ctrl], **{f"m{i}": sc[n][ctrl] for i, n in enumerate(M)})
E1g = salva([dict(gerador=g, metodo=n, **metricas(fake[m], s[m])) for n, s in sc.items() if n in M for g in GER for m in [ctrl & (~fake | (cl == g))]], "por_gerador"); print(E1g.pivot(index="gerador", columns="metodo", values="AUC").round(3))
# 2. troca de base real
R = np.array([c == "real_raise_red" for c in cl]); L = []
for n, c in M.items():
    for b, x in zip(BR, troca(c)): L.append(dict(base_fora=b, metodo=n, **x))
    s = np.full(len(X), np.nan)
    for k in range(5):
        tr = ctrl & (fold != k); te = (R | (ctrl & fake)) & (fold == k); s[te] = treina(X[tr], cl[tr], fake[tr], c)(X[te])
    m = ~np.isnan(s); L.append(dict(base_fora="real_raise_red", metodo=n, **metricas(fake[m], s[m])))
E2 = salva(L, "troca_base"); print(E2.pivot(index="metodo", columns="base_fora", values="AUC").round(3), "\nespecificidade\n", E2.pivot(index="metodo", columns="base_fora", values="especificidade").round(3))
# 2b. teste direto da hipotese da camera: so RAISE no treino -> RAISE original x RAISE redimensionada
L = []
for n, c in M.items():
    s = np.full(len(X), np.nan)
    for k in range(5):
        tr = (fake & ctrl | (cl == "real_raise")) & (fold != k); te = (fold == k) & (R | (cl == "real_raise")); s[te] = treina(X[tr], cl[tr], fake[tr], c)(X[te])
    L.append(dict(metodo=n, FPR_original=(s[cl == "real_raise"] > 0).mean(), FPR_redimensionada=(s[R] > 0).mean()))
print(salva(L, "hipotese_camera").round(3).to_string()); ny = [323, 324, 328]
print(salva([dict(base=b, **{f"pico{i}": np.median(X[cl == b][:, i]) for i in ny}) for b in BR + ["real_raise_red", "real_kodak"] + GER], "contraste_nyquist").round(2).to_string())
# 3. gerador nunca visto
L = []
for g in GER:
    for n, c in M.items():
        s = np.full(len(X), np.nan)
        for k in range(5):
            tr = ctrl & (cl != g) & (fold != k); te = ctrl & (~fake | (cl == g)) & (fold == k); s[te] = treina(X[tr], cl[tr], fake[tr], c)(X[te])
        m = ~np.isnan(s); L.append(dict(gerador_fora=g, metodo=n, **metricas(fake[m], s[m])))
E3 = salva(L, "gerador_fora"); print(E3.groupby("metodo").AUC.agg(["mean", "min"]).round(3))
# 4. JPEG: treino limpo x treino com aumento (q95, q85, q75, q50)
Q = {q: ler(q) for q in ["q95", "q90", "q85", "q75", "q50", "d75", "g75", "r75"]}
sub = {(c, i) for c, i in zip(*Q["q75"][:2])}; ms = np.array([(c, i) in sub for c, i in zip(cl, gid)]); Q = {"limpo": (cl[ms], gid[ms], X[ms]), **Q}
AUG = ["q95", "q85", "q75", "q50"]; L = []; modelos = {}
XA = np.vstack([X[ctrl]] + [Q[q][2] for q in AUG]); cA = np.r_[cl[ctrl], np.concatenate([Q[q][0] for q in AUG])]; gA = np.r_[gid[ctrl], np.concatenate([Q[q][1] for q in AUG])]
fA = np.array([x.startswith("sbp_") for x in cA]); foA = np.array([fold_de[i] for i in gA])
for n, c in M.items():
    for tn, (xt, ct, ft, fo) in {"treino limpo": (X[ctrl], cl[ctrl], fake[ctrl], fold[ctrl]), "treino com JPEG": (XA, cA, fA, foA)}.items():
        mods = [treina(xt[fo != k], ct[fo != k], ft[fo != k], c) for k in range(5)]; modelos[n, tn] = treina(xt, ct, ft, c)
        for q, (cq, gq, xq) in Q.items():
            fq = np.array([fold_de[i] for i in gq]); s = np.zeros(len(cq))
            for k in range(5):
                if (fq == k).any(): s[fq == k] = mods[k](xq[fq == k])
            L.append(dict(treino=tn, condicao=q, metodo=n, **metricas(np.array([x.startswith("sbp_") for x in cq]), s)))
E4 = salva(L, "jpeg"); print(E4.pivot(index=["treino", "metodo"], columns="condicao", values="AUC").round(3).to_string()); print(E4.pivot(index=["treino", "metodo"], columns="condicao", values="especificidade").round(3).to_string())
# 5. teste externo: OpenFake (JPEG nativo)
L, Lg = [], []
for n, c in M.items():
    for tn in ("treino limpo", "treino com JPEG"):
        s = modelos[n, tn](X[opf]); y = fake[opf]; b = [auc(y[i], s[i]) for i in grupos_boot(np.arange(len(y)))]
        L.append(dict(protocolo="externo, " + tn, metodo=n, IC_inf=np.percentile(b, 2.5), IC_sup=np.percentile(b, 97.5), **metricas(y, s)))
        for g in sorted(set(cl[opf & fake])):
            m = (~y) | (cl[opf] == g); Lg.append(dict(protocolo=tn, gerador=g, metodo=n, n=(cl[opf] == g).sum(), AUC=auc(y[m], s[m])))
    s = oof(opf, c)[opf]; y = fake[opf]; b = [auc(y[i], s[i]) for i in grupos_boot(np.arange(len(y)))]
    L.append(dict(protocolo="treinado na OpenFake (VC)", metodo=n, IC_inf=np.percentile(b, 2.5), IC_sup=np.percentile(b, 97.5), **metricas(y, s)))
E5 = salva(L, "openfake"); E5g = salva(Lg, "openfake_gerador"); print(E5.round(3).to_string()); print(E5g.pivot(index=["protocolo", "gerador"], columns="metodo", values="AUC").round(2).to_string())
# 6. classificadores
L = []
for mk in ("lr", "svm", "rf"):
    for n, c in M.items():
        s = oof(ctrl, c, mk); m = ctrl; L.append(dict(classificador=mk, metodo=n, **metricas(fake[m], s[m])))
E6 = salva(L, "classificadores"); print(E6.pivot(index="metodo", columns="classificador", values="AUC").round(3))
# 7. curva de aprendizado (cenas no treino)
L = []
for frac in (.05, .1, .25, .5, 1):
    for rep in range(3):
        r = np.random.default_rng(rep); k0 = rep; tr_ids = u[[fold_de[i] != k0 for i in u]]; keep = set(r.choice(tr_ids, int(len(tr_ids) * frac), replace=False))
        tr = ctrl & (fold != k0) & np.array([i in keep for i in gid]); te = ctrl & (fold == k0)
        for n, c in M.items(): s = treina(X[tr], cl[tr], fake[tr], c)(X[te]); L.append(dict(frac=frac, n_treino=tr.sum(), metodo=n, AUC=auc(fake[te], s)))
E7 = salva(L, "curva_aprendizado"); print(E7.groupby(["metodo", "frac"]).AUC.mean().unstack().round(3))
# 8. modelos para a ferramenta (treino com JPEG)
for n, c in [("azimutal", M["Durall (azimutal)"]), ("picos", CAND["top-hat N=512"]), ("combinado", np.r_[a(0, 128), CAND["top-hat N=512"]])]:
    w = pesos(cl[ctrl], fake[ctrl]); m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)).fit(X[ctrl][:, c], fake[ctrl].astype(int), logisticregression__sample_weight=w)
    cw = m[-1].coef_[0] / m[0].scale_; np.savetxt(f"modelo/{n}.csv", np.r_[m[-1].intercept_[0] - (cw * m[0].mean_).sum(), cw][None], delimiter=",", fmt="%.10g")
