# Table par modèle : énergie (conversations) et préférence (votes)
from pathlib import Path
import pandas as pd

# Chemins calculés à partir du dossier du script : il marche d'où qu'on le lance
DOSSIER = Path(__file__).resolve().parent
DONNEES = DOSSIER.parent / "donnees_extraites"

conversations = pd.read_parquet(DONNEES / "conversations_propres.parquet")
votes = pd.read_parquet(DONNEES / "votes_propres.parquet")

# Énergie : une ligne par réponse (A et B empilées)
reponses = pd.concat([
    pd.DataFrame({"modele": conversations[f"model_{c}_name"],
                  "kwh": conversations[f"total_conv_{c}_kwh"],
                  "kwh_1000_tokens": conversations[f"total_conv_{c}_kwh"] / conversations[f"total_conv_{c}_output_tokens"] * 1000,
                  "params_actifs": conversations[f"model_{c}_active_params"]})
    for c in ["a", "b"]
])
energie = reponses.groupby("modele").agg(kwh_median=("kwh", "median"),
                                          kwh_1000_tokens=("kwh_1000_tokens", "median"),
                                          params_actifs=("params_actifs", "first"),
                                          n_reponses=("kwh", "size"))

# Préférence : une ligne par (vote, modèle présent dans le duel)
duels = pd.concat([
    pd.DataFrame({"modele": votes[f"model_{c}_name"],
                  "egalite": votes["both_equal"],
                  "victoire": ~votes["both_equal"] & (votes["chosen_model_name"] == votes[f"model_{c}_name"])})
    for c in ["a", "b"]
])
preference = duels.groupby("modele").agg(n_duels_votes=("egalite", "size"),
                                          n_egalites=("egalite", "sum"),
                                          victoires=("victoire", "sum"))
preference["n_votes_gagnant"] = preference["n_duels_votes"] - preference["n_egalites"]
preference["taux_victoire"] = preference["victoires"] / preference["n_votes_gagnant"]

# Jointure : seuls les modèles qui ont à la fois des kWh et des votes
table = energie.join(preference, how="inner")
print(len(preference) - len(table), "modèles votés sans kWh (absents de la jointure)")

# Au moins 200 votes avec un gagnant pour un taux de victoire fiable
print((table["n_votes_gagnant"] < 200).sum(), "modèles écartés (moins de 200 votes avec gagnant)")
table = table[table["n_votes_gagnant"] >= 200].sort_values("taux_victoire", ascending=False)
print(len(table), "modèles retenus")

table.to_parquet(DONNEES / "table_modeles.parquet")
table.to_csv(DONNEES / "table_modeles_apercu.csv")
