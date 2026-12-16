# Exploration visuelle des données nettoyées
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # on enregistre les images pas de pop up normalement
from matplotlib import pyplot as plt

# Chemins calculés à partir du dossier du script : il marche d'où qu'on le lance
DOSSIER = Path(__file__).resolve().parent
DONNEES = DOSSIER.parent / "donnees_extraites"
FIGURES = DOSSIER / "figures"
FIGURES.mkdir(exist_ok=True)

conversations = pd.read_parquet(DONNEES / "conversations_propres.parquet")
votes = pd.read_parquet(DONNEES / "votes_propres.parquet")

# Une ligne par réponse : on empile les colonnes du modèle A et du modèle B
reponses = pd.concat([
    pd.DataFrame({"modele": conversations[f"model_{c}_name"],
                  "kwh": conversations[f"total_conv_{c}_kwh"],
                  "tokens": conversations[f"total_conv_{c}_output_tokens"],
                  "params_actifs": conversations[f"model_{c}_active_params"]})
    for c in ["a", "b"]
])

# 1. Énergie par réponse (échelle log, qui ne peut pas afficher 0)
mediane = reponses["kwh"].median()
kwh = reponses.loc[reponses["kwh"] > 0, "kwh"]
plt.figure(figsize=(8, 4))
plt.hist(kwh, bins=np.logspace(np.log10(kwh.min()), np.log10(kwh.max()), 60))
plt.axvline(mediane, color="red", label=f"médiane = {mediane:.5f} kWh")
plt.xscale("log")
plt.title("La moitié des réponses consomment moins de 0,0004 kWh")
plt.xlabel("Énergie par réponse (kWh, échelle log)")
plt.ylabel("Nombre de réponses")
plt.legend()
plt.savefig(FIGURES / "1_kwh_par_reponse.png", bbox_inches="tight")
plt.close()

# 2. Votes par modèle : un modèle compte dès qu'il apparaît en A ou en B (égalités comprises)
votes_par_modele = pd.concat([votes["model_a_name"], votes["model_b_name"]]).value_counts().sort_values()
plt.figure(figsize=(8, 22))
plt.barh(votes_par_modele.index, votes_par_modele.values)
plt.title("Les modèles ne sont pas tous autant votés")
plt.xlabel("Nombre de duels votés (en A ou en B)")
plt.ylabel("Modèle")
plt.savefig(FIGURES / "2_votes_par_modele.png", bbox_inches="tight")
plt.close()

# 3. Conversations par mois
par_mois = conversations["timestamp"].dt.to_period("M").value_counts().sort_index()
plt.figure(figsize=(8, 4))
plt.plot(par_mois.index.astype(str), par_mois.values, marker="o")
plt.title("Évolution du nombre de conversations par mois")
plt.xlabel("Mois")
plt.ylabel("Nombre de conversations")
plt.xticks(rotation=90)
plt.savefig(FIGURES / "3_conversations_par_mois.png", bbox_inches="tight")
plt.close()

# 4. Paramètres actifs vs kWh médian pour 1000 tokens, un point par modèle
reponses["kwh_1000_tokens"] = reponses["kwh"] / reponses["tokens"] * 1000
par_modele = reponses.groupby("modele").agg(params_actifs=("params_actifs", "first"),
                                             kwh_1000_tokens=("kwh_1000_tokens", "median"))
print(par_modele["params_actifs"].isna().sum(), "modèles ignorés car sans paramètres actifs")
par_modele = par_modele.dropna()
plt.figure(figsize=(7, 5))
plt.scatter(par_modele["params_actifs"], par_modele["kwh_1000_tokens"])
plt.xscale("log")
plt.yscale("log")
plt.title("Plus un modèle a de paramètres actifs, plus il consomme par token")
plt.xlabel("Paramètres actifs (milliards, échelle log)")
plt.ylabel("kWh médian pour 1000 tokens (échelle log)")
plt.savefig(FIGURES / "4_parametres_vs_kwh.png", bbox_inches="tight")
plt.close()
