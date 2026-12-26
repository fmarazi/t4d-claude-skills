# Format du fichier JSON

## Racine

| Champ | Valeur |
|---|---|
| `type` | `architecture`, `processus`, `organigramme`, `sequence`, `chronologie`. Obligatoire |
| `titre` | Obligatoire |
| `sous_titre`, `source`, `mention` | Texte. `source` et `mention` s'affichent en bas |
| `langue` | `fr` (par défaut) ou `en` : langue des boutons |
| `direction` | `horizontal` ou `vertical`. Sans effet sur `sequence` |
| `zones` | `[{"id", "titre"}]`. Bandes ou couloirs, dans l'ordre d'affichage. Pour `architecture` et `processus` |
| `elements` | Voir plus bas. Obligatoire |
| `liens` | Voir plus bas |
| `parcours` | `[{"titre", "texte", "montrer": [ids]}]`. Étapes de la visite guidée. `montrer` accepte des ids d'éléments ou de liens |
| `legende` | `{"role": "libellé"}`, plus `"pointille"` pour les traits en pointillé |

## Élément

| Champ | Valeur |
|---|---|
| `id`, `titre` | Obligatoires. `id` est unique |
| `texte` | Une ligne ou deux sous le titre |
| `detail` | Explication affichée au clic |
| `lien` | Adresse `https://`, affichée au clic |
| `zone` | `id` d'une zone. Obligatoire si le diagramme a des zones |
| `date` | Obligatoire dans une `chronologie`. Texte libre : « Mars », « 14 h », « 2027 » |
| `role` | `standard`, `principal` (plein), `accent` (point d'attention), `donnee`, `externe` (tirets) |
| `forme` | `carte`, `decision`, `terminal` (début ou fin). Pour `processus` surtout |
| `icone` | personne, equipe, ecran, mobile, serveur, base, nuage, document, message, courriel, reseau, cle, bouclier, outil, ia, calendrier, argent, lieu, energie, graphique |

Mettez des icônes à tous les éléments ou à aucun. Les formes `decision` et `terminal` n'en affichent pas.

## Lien

| Champ | Valeur |
|---|---|
| `de`, `vers` | Ids d'éléments. Obligatoires |
| `texte` | Étiquette courte, 20 caractères environ |
| `style` | `plein` ou `pointille` (secondaire, retour, réponse) |
| `id` | Facultatif, `l1`, `l2`… par défaut. Utile pour `parcours` |

## Selon le type

- **architecture, processus** : l'ordre de lecture vient des liens. Un lien qui revient en arrière est accepté.
- **organigramme** : `de` est le responsable, `vers` la personne rattachée. Un seul responsable par élément. Avec plus de 6 personnes au même niveau, passez `direction` à `horizontal`.
- **sequence** : `elements` sont les participants, de gauche à droite. `liens` sont les messages, de haut en bas dans l'ordre du fichier. `de` et `vers` identiques donnent une action interne.
- **chronologie** : l'ordre de `elements` est l'ordre du temps. Pas de `liens`. Les écarts ne sont pas proportionnels aux durées.

## Charte

| Champ | Valeur |
|---|---|
| `principale`, `accent` | Couleurs `#RRGGBB`. Obligatoires |
| `fond`, `surface`, `texte` | Facultatifs. `surface` est le fond des cartes |
| `police_titre`, `police_texte` | Noms de polices. Elles s'affichent si elles sont installées sur l'appareil, sinon une police proche les remplace |
| `logo` | Fichier png, jpg ou svg, à côté du fichier de charte. Il est intégré à la page |
| `signature` | Texte en bas : nom, chaîne, site |
