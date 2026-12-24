---
name: formulaire-kobotoolbox
description: Construire un formulaire de collecte KoboToolbox au format XLSForm (.xlsx) — sections, logique de saut, contraintes, choix en cascade, GPS, multilingue — prêt à importer et à tester.
---

# Formulaire KoboToolbox (XLSForm)

## Quand l'utiliser
Enquête, évaluation rapide, suivi de distribution, inventaire, monitoring de site ou tout questionnaire à collecter sur mobile (KoboCollect / Enketo).

## Cadrer
Objectif de la collecte, unité d'observation (ménage, école, centre de santé, site), indicateurs à calculer, langues (français, arabe tchadien…), mode (en ligne / hors ligne), données personnelles réellement nécessaires.

## Construire le XLSForm
Produire un fichier .xlsx avec trois feuilles, en Python (openpyxl) :
- **survey** : `type`, `name`, `label::Français`, `label::Arabe` (si demandé), `hint`, `required`, `relevant`, `constraint`, `constraint_message`, `calculation`, `choice_filter`, `appearance`.
- **choices** : `list_name`, `name`, `label::...`, colonnes de filtre pour les cascades (ex. `province`, `departement`).
- **settings** : `form_title`, `form_id`, `version` (date `AAAAMMJJ`), `default_language`.

Bonnes pratiques :
- `name` courts, en minuscules, sans accents ni espaces, uniques.
- Groupes (`begin_group`/`end_group`) par section ; `begin_repeat` pour les membres d'un ménage, avec `repeat_count` si connu.
- Métadonnées : `start`, `end`, `today`, `deviceid`, `username`.
- Contraintes sur les nombres (`. >= 0 and . <= 120`), dates (`. <= today()`), téléphones (`regex(., '^[0-9]{8}$')`).
- `select_one` + `or_other` quand la liste peut être incomplète ; « Ne sait pas » et « Refus » codés 98/99.
- Géolocalisation : `geopoint` avec `appearance` adaptée.
- Consentement au début ; si refus, `relevant` saute tout le reste.
- Limiter la collecte de données personnelles au strict nécessaire et le signaler.

## Vérifier
1. Valider la structure avec `pyxform` si disponible (`pip install pyxform` puis `xls2xform form.xlsx form.xml`) et corriger chaque erreur.
2. Relire chaque `relevant` : aucune question orpheline, aucune boucle.
3. Fournir un **plan de test** : 3 parcours (cas normal, refus, valeurs extrêmes).

## Livrer
Le .xlsx, un tableau récapitulatif des questions (section, question, type, logique), et les étapes d'import : Kobo → Nouveau projet → Importer un XLSForm → Prévisualiser → Déployer.
