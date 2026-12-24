---
name: powerapps-sharepoint-app
description: Concevoir ou améliorer une application Power Apps (canvas) adossée à des listes SharePoint / Microsoft Lists, avec Power Fx fiable, rôles, fichiers d'import Excel et livrable .msapp.
---

# Application Power Apps + SharePoint Lists

## Quand l'utiliser
Demande de création, d'amélioration ou de correction d'une app canvas Power Apps qui s'appuie sur des listes SharePoint (gestion de factures, carburant, RH on/off-boarding, inventaire, demandes internes...). Aussi pour un tableau de bord Power BI branché sur les mêmes listes.

## Étape 1 — Cadrer avant de construire
Recueillir (ou lire dans la note conceptuelle fournie) :
- **Objectif** et processus métier, étape par étape (qui crée, qui valide, qui clôture).
- **Rôles** et ce que chaque rôle voit / peut faire. Prévoir les suppléants.
- **Site SharePoint** cible (URL exacte) et listes existantes. Préférer **ajouter des colonnes** à une liste existante plutôt que créer une nouvelle liste.
- **Format du livrable** : .msapp (par défaut), captures, documentation, fichiers Excel d'import des listes.
- Si une app existe déjà : partir de son .msapp exporté, **garder sa structure** et ses écrans sauf demande explicite de refonte.

## Étape 2 — Modèle de données
Pour chaque liste, produire un tableau : nom interne de colonne · type SharePoint · obligatoire · valeurs (choix) · rôle de la colonne.
- Noms internes sans espaces ni accents (`DateEffet`, `Suppleant`), titres affichés en français.
- Une colonne `Statut` (Choix) pilote le workflow ; une liste `Audit` (qui, quoi, quand, ancien/nouveau statut) trace les actions sensibles.
- Fournir un fichier Excel (.xlsx) par liste, prêt à importer, avec 3 à 5 lignes d'exemple fictives.

## Étape 3 — Règles Power Fx (à respecter dans tout le code)
- Couleurs toujours qualifiées : `Color.White`, `Color.Transparent`, `RGBA(...)` — jamais `White` seul.
- Écritures protégées : `IfError(Patch(...), Notify("Erreur : " & FirstError.Message, NotificationType.Error))`. Le message de succès n'apparaît **que** si l'opération a réussi.
- Toute collection qui sert ensuite à un `Patch`/`Remove` garde la colonne `ID`.
- Valeur « en vigueur » = dernier enregistrement dont la date d'effet est `<= Today()` (`First(SortByColumns(Filter(...), "DateEffet", SortOrder.Descending))`).
- Délégation : éviter `in`, `Search` et `CountRows` non délégables sur les grosses listes ; filtrer d'abord sur des colonnes indexées. Signaler chaque avertissement de délégation restant.
- Rôles chargés une fois dans `App.OnStart` (ou `App.Formulas`) dans une variable globale ; la visibilité des écrans et boutons dépend de cette variable.
- Noms de contrôles préfixés : `scr`, `gal`, `btn`, `lbl`, `txt`, `drp`, `frm`, collections `col`, variables `var`.

## Étape 4 — Interface
- Charte de l'organisation (couleurs définies une fois dans `App.Formulas`), fond clair, police lisible, contrastes WCAG AA.
- En-tête commun, menu latéral par rôle, écrans : accueil/tableau de bord, liste filtrée « mes éléments », formulaire, détail + historique, administration (rôles, paramètres).
- Formats : montants `"#,##0"` (devises sans décimales) ou `"#,##0.####"` pour les taux, dates `dd/mm/yyyy`.

## Étape 5 — Livrer
1. Le .msapp (ou, si impossible, le code YAML/Power Fx écran par écran prêt à coller).
2. Les fichiers Excel d'import des listes.
3. Une note de version : ce qui change, écrans touchés, tests à faire, points en attente.
4. Une checklist de test par rôle (créer, valider, rejeter, supprimer, cas d'erreur).

## Garde-fous
- Ne jamais inventer d'URL SharePoint, de noms de listes ou d'adresses : demander.
- Données d'exemple toujours fictives.
- Attendre le « go » de l'utilisateur avant de reconstruire une app existante quand il l'a demandé.
