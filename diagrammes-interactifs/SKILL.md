---
name: diagrammes-interactifs
description: "Crée des diagrammes interactifs aux couleurs de l'utilisateur, en un seul fichier HTML qui marche hors ligne, avec export SVG et PNG : architecture, processus, couloirs, organigramme, séquence, chronologie. À utiliser dès qu'on demande un schéma, un diagramme, un flowchart, un logigramme, un organigramme, une frise, une visite guidée d'un système, ou d'expliquer visuellement « qui fait quoi » ou « comment ça marche ». Also for architecture, flow, swimlane, sequence, org chart and timeline diagrams in English. Pas pour les graphiques de chiffres (barres, courbes)."
---

# Diagrammes interactifs

Vous décrivez le contenu dans un petit fichier JSON. Le script calcule les positions, trace les flèches, applique la charte et produit la page. Ne dessinez pas le SVG à la main et ne donnez jamais de coordonnées : c'est ce qui évite les flèches qui traversent les cartes.

## 1. Comprendre avant de dessiner

Trouvez la question à laquelle le diagramme répond, en une phrase. Elle décide du type :

| La question | `type` |
|---|---|
| De quoi est fait le système, qui parle à qui ? | `architecture` |
| Quelles étapes, quelles décisions, qui fait quoi ? | `processus` (avec `zones` pour les couloirs) |
| Qui dépend de qui ? | `organigramme` |
| Dans quel ordre partent les messages ? | `sequence` |
| Que se passe-t-il, et quand ? | `chronologie` |

Si la demande est claire, dessinez tout de suite. Posez une seule question, et seulement si la réponse change le diagramme.

**N'inventez rien.** Chaque élément, lien, nom ou chiffre vient de l'utilisateur ou de ses documents. Une valeur manquante s'écrit `?` et se signale dans la réponse. Pour un schéma technique qui doit être validé, ajoutez `"mention": "Schéma de principe, à valider"`.

## 2. Choisir la charte

Dans cet ordre :
1. La charte de l'utilisateur, s'il en a donné une (fichier, site, logo, couleurs). Créez `charte.json` :
   `{"principale": "#1F2A5C", "accent": "#E07B24", "police_titre": "Montserrat", "police_texte": "Inter", "logo": "logo.png", "signature": "Nom"}`
2. Sinon, une charte fournie : `indigo-ocre` (par défaut), `sable`, `neutre`.

Deux couleurs suffisent : le script en déduit le reste, le mode sombre compris, et corrige les textes trop peu lisibles. Ne devinez pas les couleurs d'une marque : demandez-les ou prenez `neutre`. Gardez le fichier de l'utilisateur pour ses prochains diagrammes.

## 3. Écrire le JSON

Partez de l'exemple du même type dans `assets/exemples/`. Les champs, icônes et cas particuliers sont dans `references/format.md`.

```json
{
  "type": "processus",
  "titre": "Traiter une demande de congé",
  "zones": [{"id": "agent", "titre": "Employé"}, {"id": "chef", "titre": "Responsable"}],
  "elements": [
    {"id": "demande", "titre": "Remplir la demande", "zone": "agent", "forme": "terminal"},
    {"id": "avis", "titre": "Accord ?", "zone": "chef", "forme": "decision", "role": "accent"},
    {"id": "fin", "titre": "Congé confirmé", "zone": "agent", "forme": "terminal", "role": "principal"}
  ],
  "liens": [
    {"de": "demande", "vers": "avis"},
    {"de": "avis", "vers": "fin", "texte": "oui"},
    {"de": "avis", "vers": "demande", "texte": "à revoir", "style": "pointille"}
  ]
}
```

Ce qui fait un bon diagramme :
- **5 à 15 éléments.** Au-delà de 20, faites une vue d'ensemble et un détail.
- **Titres de 30 caractères au plus.** Le reste va dans `detail`, qui s'affiche au clic.
- **Un seul élément `principal`** le plus souvent, et `accent` pour les points à surveiller. Si tout est mis en valeur, rien ne l'est.
- **Étiquetez un lien** seulement si le sens n'est pas évident. Toutes les sorties d'une décision ont une étiquette.
- **`parcours`** : ajoutez 3 à 5 étapes quand le diagramme sert à enseigner ou à présenter. Il devient une visite guidée.
- **`"direction": "vertical"`** pour un téléphone, une vidéo verticale ou une page A4 en portrait.
- `langue` vaut `fr` ou `en`, selon la langue de l'utilisateur.

## 4. Créer

```bash
python scripts/diagramme.py schema.json schema.html --charte charte.json --svg --png
```

Python 3.9 ou plus, rien à installer. En cas d'erreur, rien n'est écrit : corrigez tous les points listés, puis relancez. `--png` demande Chrome ; sans lui, la page a un bouton PNG.

## 5. Vérifier, puis livrer

**Regardez le PNG** avant de livrer. Le script évite les superpositions, mais il ne sait pas si le diagramme est juste.
- Chaque flèche va dans le bon sens et chaque décision a toutes ses sorties.
- L'idée principale se voit en trois secondes.
- Rien n'est coupé et aucune étiquette n'est ambiguë. Sinon, raccourcissez les textes, changez la direction ou coupez en deux. N'éditez pas le HTML produit.
- Comparez avec la source : rien d'ajouté, rien d'oublié.

Si vous ne pouvez pas voir l'image, dites que le rendu n'a pas été contrôlé.

Livrez le fichier HTML, et le PNG ou le SVG s'il ira dans Word, PowerPoint ou un réseau social. Signalez les `?` à compléter. Gardez le JSON : toute correction se fait dedans, puis on relance.
