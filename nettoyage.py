import pandas as pd

conversations = pd.read_parquet("donnees_extraites/conversations_utiles.parquet")
votes = pd.read_parquet("donnees_extraites/votes_utiles.parquet")


def appliquer(df, garder, regle):
    """Garde les lignes où `garder` est vrai et affiche le bilan de la règle."""
    print(f"{regle} : {(~garder).sum()} retirées, {garder.sum()} restantes")
    return df[garder]


conversations = appliquer(conversations, conversations[["total_conv_a_kwh", "total_conv_b_kwh"]].notna().all(axis=1), "kWh manquant")
conversations = appliquer(conversations, (conversations["total_conv_a_output_tokens"] > 0) & (conversations["total_conv_b_output_tokens"] > 0), "0 token")
conversations = appliquer(conversations, conversations["conv_turns"] > 0, "0 tour")

votes["both_equal"] = votes["both_equal"].astype("boolean").fillna(False)
votes = appliquer(votes, votes["both_equal"] | (votes["chosen_model_name"] == votes["model_a_name"]) | (votes["chosen_model_name"] == votes["model_b_name"]), "vote incohérent")

conversations.to_parquet("donnees_extraites/conversations_propres.parquet", index=False)
votes.to_parquet("donnees_extraites/votes_propres.parquet", index=False)

conversations.head(1000).to_csv("donnees_extraites/conversations_propres_apercu.csv", index=False)
votes.head(1000).to_csv("donnees_extraites/votes_propres_apercu.csv", index=False)
