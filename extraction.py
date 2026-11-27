# Extraction des colonnes utiles des données Compar:IA
import os
import pandas as pd

os.makedirs("donnees_extraites", exist_ok=True)

colonnes_conversations = [
    "conversation_pair_id", "timestamp", "model_a_name", "model_b_name",
    "total_conv_a_output_tokens", "total_conv_b_output_tokens",
    "model_a_total_params", "model_b_total_params",
    "model_a_active_params", "model_b_active_params",
    "total_conv_a_kwh", "total_conv_b_kwh", "conv_turns", "categories",
]
colonnes_votes = [
    "conversation_pair_id", "timestamp", "model_a_name", "model_b_name",
    "chosen_model_name", "both_equal", "conv_turns",
    "conv_useful_a", "conv_useful_b", "conv_incorrect_a", "conv_incorrect_b",
]

conversations = pd.read_parquet("conversations.parquet", columns=colonnes_conversations)
votes = pd.read_parquet("votes.parquet", columns=colonnes_votes)

conversations.to_parquet("donnees_extraites/conversations_utiles.parquet", index=False)
votes.to_parquet("donnees_extraites/votes_utiles.parquet", index=False)

# Aperçus CSV (1000 premières lignes) pour ouvrir facilement les données
conversations.head(1000).to_csv("donnees_extraites/conversations_utiles_apercu.csv", index=False)
votes.head(1000).to_csv("donnees_extraites/votes_utiles_apercu.csv", index=False)

print("conversations :", conversations.shape)
print("votes :", votes.shape)
