# Cadrage résumé : énergie et préférences

Nov 27, 2026 · @lelio

**Question** : les modèles d'IA les plus gourmands en énergie sont-ils vraiment les préférés des utilisateurs ? Si non, l'ADEME peut recommander des modèles plus sobres sans perte de satisfaction.

**Données** : Compar:IA Conversations (kWh estimés, tokens, taille des modèles) et Votes (modèle choisi), plus AI Energy Score pour contrôler les kWh. Noms de colonnes à confirmer à l'étape 2.

## Hypothèses

|  | Hypothèse | Méthode | Validée si |
| --- | --- | --- | --- |
| H1 | Plus de paramètres = plus de kWh | Corrélation de Spearman par modèle | rho > 0,5 |
| H2 | Les kWh de Compar:IA classent les modèles comme AI Energy Score | Spearman sur les modèles communs | rho > 0,5 |
| H3 | Plus de kWh ne veut pas dire plus de votes | Spearman kWh / taux de victoire | rho < 0,3 ou non significatif |
| H4 | En duel, la réponse la plus gourmande ne gagne pas plus d'une fois sur deux | Test binomial, puis contrôle de la longueur des réponses | Pas au-dessus de 50 % |

## Limites

- Les kWh sont estimés à partir de la taille et des tokens, pas mesurés.
- La taille des modèles propriétaires n'est pas publique.
- Les votants sont volontaires et francophones, donc pas représentatifs.
- Les réponses longues consomment plus et plaisent plus : il faut contrôler la longueur.

## Rendu à l'ADEME

Une note d'une page avec la réponse et une recommandation, un graphique énergie / préférence par modèle, le verdict de chaque hypothèse et un notebook reproductible.
