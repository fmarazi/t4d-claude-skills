---
name: analyse-donnees-python
description: Analyser un jeu de données en Python (pandas, matplotlib/plotly, scikit-learn) de bout en bout — chargement, nettoyage, exploration, visualisation, modèle simple, rapport — en expliquant chaque étape pour progresser.
---

# Analyse de données en Python

## Quand l'utiliser
Un fichier CSV/Excel/JSON ou une API à analyser ; un exercice d'apprentissage ; un projet de portfolio.

## Mode
Demander si l'utilisateur veut **le résultat** (Claude fait tout) ou **apprendre** (Claude explique chaque bloc, propose un mini-exercice et attend sa réponse avant la suite). Par défaut : résultat + explications courtes.

## Déroulé
1. **Charger** : `pd.read_csv/read_excel`, afficher `shape`, `dtypes`, `head()`, valeurs manquantes par colonne.
2. **Nettoyer** : types (dates, nombres avec séparateurs français), doublons, valeurs aberrantes (IQR), noms de colonnes en `snake_case`. Journaliser chaque transformation et le nombre de lignes touchées.
3. **Explorer** : statistiques descriptives, distributions, corrélations, ventilations par groupe. Répondre d'abord à la question posée.
4. **Visualiser** : un graphique par message clé, titre qui énonce la conclusion, axes et unités, couleurs accessibles ; cartes avec folium/plotly pour les données géographiques.
5. **Modéliser** (si pertinent) : séparation train/test, modèle de référence simple puis un modèle plus riche, métriques adaptées (MAE/RMSE, précision/rappel/F1), importance des variables. Ne jamais tester sur les données d'entraînement.
6. **Conclure** : 3 à 5 constats chiffrés, limites des données, prochaines étapes.

## Code
- Scripts ou notebooks propres, une cellule = une idée, commentaires en français, `requirements.txt`.
- Chiffres du rapport toujours calculés par le code, jamais estimés.
- Pour GitHub : README avec objectif, données, méthode, résultats, commande pour lancer.
