# Nettoyage des données extraites (à lancer après extraction.py)
import pandas as pd

conversations = pd.read_parquet("donnees_extraites/conversations_utiles.parquet")
votes = pd.read_parquet("donnees_extraites/votes_utiles.parquet")


def appliquer(df, garder, regle):
    """Garde les lignes où `garder` est vrai et affiche le bilan de la règle."""
    print(f"{regle} : {(~garder).sum()} retirées, {garder.sum()} restantes")
    return df[garder]


# Conversations : kWh manquant
conversations = appliquer(conversations, conversations[["total_conv_a_kwh", "total_conv_b_kwh"]].notna().all(axis=1), "kWh manquant")
# Conversations : réponse vide (0 token)
conversations = appliquer(conversations, (conversations["total_conv_a_output_tokens"] > 0) & (conversations["total_conv_b_output_tokens"] > 0), "0 token")
# Conversations : aucun tour de conversation
conversations = appliquer(conversations, conversations["conv_turns"] > 0, "0 tour")

# Votes : both_equal vide = il y a un gagnant, donc pas d'égalité
votes["both_equal"] = votes["both_equal"].astype("boolean").fillna(False)
# Votes : modèle choisi ni A ni B alors que ce n'est pas une égalité
votes = appliquer(votes, votes["both_equal"] | (votes["chosen_model_name"] == votes["model_a_name"]) | (votes["chosen_model_name"] == votes["model_b_name"]), "vote incohérent")

conversations.to_parquet("donnees_extraites/conversations_propres.parquet", index=False)
votes.to_parquet("donnees_extraites/votes_propres.parquet", index=False)

# Aperçus CSV (1000 premières lignes) pour ouvrir facilement les données
conversations.head(1000).to_csv("donnees_extraites/conversations_propres_apercu.csv", index=False)
votes.head(1000).to_csv("donnees_extraites/votes_propres_apercu.csv", index=False)
