---
name: rapport-incident-ict
description: Rédiger un rapport d'incident ICT (panne réseau, messagerie, énergie, sécurité, perte de données) avec chronologie, cause racine, impact, actions et leçons apprises, au format ITIL 4.
---

# Rapport d'incident ICT

## Quand l'utiliser
Après (ou pendant) un incident affectant un ou plusieurs bureaux : coupure Internet/VSAT, panne de serveur ou de stockage, incident de sécurité (phishing, compte compromis), panne d'énergie solaire/onduleur, indisponibilité d'une application, perte de données. Aussi pour un rapport de situation rapide (sitrep) pendant l'incident.

## Recueillir
Bureau(x) touché(s), heure de début / détection / résolution, symptômes, utilisateurs et services impactés, actions menées et par qui, fournisseurs contactés, tickets ouverts. Demander les heures exactes ; ne pas les inventer.

## Classer
- **Priorité** = impact × urgence (P1 critique : bureau entier ou service essentiel arrêté ; P2 élevé ; P3 moyen ; P4 faible).
- **Catégorie** : réseau, énergie, matériel, logiciel, sécurité, fournisseur.
- Incident de sécurité ou de données personnelles : le signaler comme tel et rappeler l'escalade vers l'équipe sécurité de l'organisation selon la procédure en vigueur.

## Structure du rapport
1. **Résumé** (5 lignes) : quoi, où, combien de temps, impact, statut.
2. **Chronologie** : tableau horodaté (heure locale, fuseau précisé) — détection, escalade, actions, rétablissement.
3. **Impact** : utilisateurs, services, programmes, durée d'indisponibilité, données perdues ou non.
4. **Cause racine** : méthode des 5 pourquoi ; distinguer cause directe et cause sous-jacente. Si non confirmée : « cause probable ».
5. **Actions correctives immédiates** et **actions préventives** : tableau action · responsable · échéance · statut.
6. **Leçons apprises** : ce qui a bien marché, ce qui a manqué (supervision, pièces de rechange, procédure BCP/DRP).
7. **Annexes** : captures, logs pertinents (sans mots de passe ni données personnelles).

## Style
Factuel, sans blâme, au passé composé. Une version courte (e-mail de clôture) peut accompagner le rapport complet.

## Contrôle
Heures cohérentes entre elles ; durée d'indisponibilité recalculée ; chaque action a un responsable et une date ; aucune donnée sensible exposée.
