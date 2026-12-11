"""Figuras do artigo (fundo branco) e dos slides (fundo escuro)."""
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve
V = "resultados/v2/"; r = lambda n: pd.read_csv(V + n + ".csv")
ME = ["Durall (azimutal)", "Picos v1 (com N/2)", "Picos v2 (sem N/2)", "Durall + picos v2"]; RO = ["Durall", "Picos com N/2", "Picos", "Durall + picos"]
def vg(x, n=2): return f"{x:.{n}f}".replace(".", ",")
def tudo(escuro):
    ink, sub, bg, grid = ("#eef2fb", "#9fb0d0", "none", "#26324f") if escuro else ("#191919", "#555555", "white", "#e3e3e3")
    C = ["#338ced", "#7d8597", "#e76624", "#00a888"] if escuro else ["#257de0", "#8a8f99", "#f47230", "#00a37f"]
    ext, dest = ("svg", "apresentacao/fig/") if escuro else ("pdf", "resultados/v2/")
    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "path", "font.size": 12 if escuro else 8, "text.color": ink, "axes.labelcolor": sub, "xtick.color": sub, "ytick.color": sub,
                         "axes.edgecolor": grid, "axes.spines.top": False, "axes.spines.right": False, "axes.facecolor": "none", "figure.facecolor": bg, "axes.grid": True, "grid.color": grid, "grid.linewidth": .6, "axes.axisbelow": True})
    z = 1 if escuro else .62
    def sv(f, n): f.tight_layout(); f.savefig(dest + n + "." + ext, transparent=escuro); plt.close(f)
    # ROC
    Z = np.load(V + "escores.npz"); f, ax = plt.subplots(figsize=(5.4 * z, 4.6 * z))
    for i in (0, 2, 3):
        fp, tp, _ = roc_curve(Z["y"], Z[f"m{i}"]); ax.plot(fp, tp, color=C[i], lw=2.4 if escuro else 1.6, label=RO[i])
    ax.plot([0, 1], [0, 1], ":", color=sub, lw=1); ax.set(xlabel="Falsos positivos", ylabel="Verdadeiros positivos", xlim=(0, 1), ylim=(0, 1.01)); ax.legend(frameon=False, loc="lower right"); sv(f, "roc")
    # troca de base
    d = r("troca_base"); bs = ["real_clic", "real_div2k", "real_raise"]; f, ax = plt.subplots(figsize=(7.6 * z, 4.3 * z))
    for j, i in enumerate((0, 2, 3)):
        m = ME[i]; y = [d[(d.base_fora == b) & (d.metodo == m)].AUC.item() for b in bs]; x = np.arange(3) + (j - 1) * .26; ax.bar(x, y, .24, color=C[i], label=RO[i])
        for xx, yy in zip(x, y): ax.text(xx, yy + .012, vg(yy), ha="center", fontsize=10 if escuro else 5.6, color=ink)
    ax.axhline(.5, color=sub, ls=":", lw=1); ax.set_xticks(range(3), ["CLIC fora", "DIV2K fora", "RAISE fora"]); ax.set(ylim=(0, 1.12), ylabel="AUC"); ax.grid(axis="x", visible=False); ax.legend(frameon=False, ncol=4, loc="upper center", fontsize=10 if escuro else 6.3, columnspacing=1, handlelength=1); sv(f, "troca")
    # JPEG
    d = r("jpeg"); d = d[d.treino == "treino limpo"]; q = ["limpo", "q95", "q90", "q85", "q75", "q50"]; f, ax = plt.subplots(figsize=(5.8 * z, 4.1 * z))
    for i in (0, 2, 3):
        y = [d[(d.condicao == k) & (d.metodo == ME[i])].AUC.item() for k in q]; ax.plot(range(6), y, color=C[i], lw=2.4 if escuro else 1.6, marker="o", ms=7 if escuro else 3.5, label=RO[i])
        ax.text(5.15, y[-1] + (.012 if i == 0 else -.012 if i == 3 else 0), vg(y[-1]), va="center", color=ink, fontsize=11 if escuro else 6.5)
    ax.set_xticks(range(6), ["sem", "95", "90", "85", "75", "50"]); ax.set(xlabel="Qualidade JPEG", ylabel="AUC", ylim=(.5, 1), xlim=(-.2, 5.7)); ax.legend(frameon=False, loc="lower left"); sv(f, "jpeg")
    # por gerador
    d = r("por_gerador"); p = d.pivot(index="gerador", columns="metodo", values="AUC")
    nm = {"sbp_dalle2": "DALL-E 2", "sbp_dalle3": "DALL-E 3", "sbp_firefly": "Firefly", "sbp_flux": "FLUX.1", "sbp_imagen3": "Imagen 3", "sbp_midjourney-v5": "Midjourney v5", "sbp_sd3-medium": "SD 3", "sbp_stable-diffusion-1-3": "SD 1.3", "sbp_stable-diffusion-1-4": "SD 1.4", "sbp_stable-diffusion-2": "SD 2", "sbp_stable-diffusion-xl": "SD-XL"}
    p = p.sort_values(ME[3]); f, ax = plt.subplots(figsize=(6.4 * z, 4.8 * z)); ax.grid(axis="x", visible=True)
    for k, g in enumerate(p.index):
        v = [p.loc[g, ME[i]] for i in (0, 2, 3)]; ax.plot([min(v), max(v)], [k, k], color=grid, lw=3, zorder=1)
        for i, x in zip((0, 2, 3), v): ax.scatter(x, k, s=85 if escuro else 24, color=C[i], zorder=3, label=RO[i] if k == 0 else None, edgecolor="#0B1020" if escuro else "white", lw=1)
    ax.set_yticks(range(len(p)), [nm[g] for g in p.index]); ax.axvline(.5, color=sub, ls=":", lw=1); ax.set(xlabel="AUC", xlim=(.46, 1)); ax.legend(frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(.45, 1), fontsize=11 if escuro else 6.3); sv(f, "geradores")
    # OpenFake
    d = r("openfake"); f, ax = plt.subplots(figsize=(5.8 * z, 4.1 * z)); pr = ["externo, treino limpo", "treinado na OpenFake (VC)"]
    for j, i in enumerate((0, 2, 3)):
        y = [d[(d.protocolo == k) & (d.metodo == ME[i])].AUC.item() for k in pr]; x = np.arange(2) + (j - 1) * .25; ax.bar(x, y, .23, color=C[i], label=RO[i])
        for xx, yy in zip(x, y): ax.text(xx, yy + .015, vg(yy), ha="center", color=ink, fontsize=11 if escuro else 6.5)
    ax.axhline(.5, color=sub, ls=":", lw=1); ax.set_xticks(range(2), ["sem ver a base\nno treino", "treinado\nna própria base"]); ax.set(ylim=(0, 1.12), ylabel="AUC"); ax.grid(axis="x", visible=False); ax.legend(frameon=False, ncol=3, loc="upper center", fontsize=10.5 if escuro else 6.3, columnspacing=1, handlelength=1); sv(f, "openfake")
    if escuro:
        d = r("hipotese_camera"); f, ax = plt.subplots(figsize=(5, 3.6)); 
        for j, (m, i) in enumerate([(ME[1], 1), (ME[2], 2)]):
            w = d[d.metodo == m].iloc[0]; y = [w.FPR_original * 100, w.FPR_redimensionada * 100]; ax.plot([0, 1], y, color=C[i], lw=3, marker="o", ms=10); ax.text(1.06, y[1], f"{RO[i]}: {y[1]:.0f}%", va="center", color=ink, fontsize=13); ax.text(-.06, y[0], f"{y[0]:.0f}%", va="center", ha="right", color=ink, fontsize=13)
        ax.set_xticks([0, 1], ["RAISE original", "RAISE redimensionada"]); ax.set(xlim=(-.3, 1.75), ylim=(0, 90), ylabel="fotos reais acusadas (%)"); ax.grid(axis="x", visible=False); sv(f, "camera")
tudo(True); tudo(False)
