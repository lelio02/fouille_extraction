from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

DOSSIER = Path(__file__).resolve().parent
DONNEES = DOSSIER.parent / "donnees_extraites"
(DOSSIER / "figures").mkdir(exist_ok=True)

table = pd.read_parquet(DONNEES / "table_modeles.parquet")
table = table.dropna(subset=["params_actifs"])
print(len(table), "modèles utilisés")

rangs_params = table["params_actifs"].rank()
rangs_kwh = table["kwh_1000_tokens"].rank()
rho = np.corrcoef(rangs_params, rangs_kwh)[0, 1]

rng = np.random.default_rng(0)
melanges = [np.corrcoef(rangs_params, rng.permutation(rangs_kwh))[0, 1] for _ in range(10000)]
p = (np.sum(np.abs(melanges) >= abs(rho)) + 1) / 10001
print(f"rho = {rho:.2f}, p = {p:.4f} (p ne peut pas descendre sous 0,0001)")

plt.figure(figsize=(7, 5))
plt.scatter(table["params_actifs"], table["kwh_1000_tokens"])
plt.xscale("log")
plt.yscale("log")
plt.title(f"H1 : Spearman ρ = {rho:.2f}, p = {p:.4f}")
plt.xlabel("Paramètres actifs (milliards, échelle log)")
plt.ylabel("kWh médian pour 1000 tokens (échelle log)")
plt.savefig(DOSSIER / "figures" / "H1_params_vs_kwh.png", bbox_inches="tight")
plt.close()

tailles = pd.cut(table["params_actifs"], [0, 10, 50, np.inf], labels=["< 10 Md", "10 à 50 Md", "> 50 Md"])
groupes = [table.loc[tailles == t, "kwh_1000_tokens"] for t in tailles.cat.categories]
plt.figure(figsize=(7, 5))
plt.boxplot(groupes, tick_labels=[f"{t}\n({len(g)} modèles)" for t, g in zip(tailles.cat.categories, groupes)])
plt.yscale("log")
plt.title("H1 : la consommation par token augmente avec la taille du modèle")
plt.xlabel("Paramètres actifs")
plt.ylabel("kWh médian pour 1000 tokens (échelle log)")
plt.savefig(DOSSIER / "figures" / "H1_kwh_par_taille.png", bbox_inches="tight")
plt.close()
