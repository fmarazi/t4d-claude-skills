# diagrammes-interactifs

A Claude skill that turns a description into an interactive diagram in your own colors. You get one HTML file that works offline, plus PNG and SVG for Word, PowerPoint or social media.

[Version française](#version-française)

![Architecture diagram made with the skill](../docs/diagrammes-interactifs/architecture.png)

To try it, download [demo.html](../docs/diagrammes-interactifs/demo.html) (use the **Download raw file** button) and open it in your browser. All examples are fictional.

## What it makes

| Type | Question it answers |
|---|---|
| `architecture` | What is the system made of, and what talks to what? |
| `processus` | Which steps and decisions, and who does what? |
| `organigramme` | Who reports to whom? |
| `sequence` | In what order are messages sent? |
| `chronologie` | What happens, and when? |

- **Interactive:** click a card to see its links and details. Add steps to get a guided tour.
- **Your brand:** two colors are enough. Add your fonts, logo and signature if you want.
- **Readable:** text that would be too hard to read is corrected, and a dark mode is included.
- **Accessible:** keyboard navigation and a text version of every diagram.
- **Honest:** a missing value appears as `?`. The skill is told not to invent anything.

<img src="../docs/diagrammes-interactifs/processus-vertical.png" alt="Vertical process diagram with two lanes" width="380">

## Install

**In the Claude app**

1. Download [diagrammes-interactifs.skill](../docs/diagrammes-interactifs/diagrammes-interactifs.skill).
2. Upload it in the skills section of the Claude settings. This depends on your plan and, on a work account, on your organization. If the file is refused, rename it to end in `.zip`.

**In Claude Code**

```bash
git clone https://github.com/fmarazi/t4d-claude-skills
mkdir -p ~/.claude/skills
cp -r t4d-claude-skills/diagrammes-interactifs ~/.claude/skills/
```

## Use

The instructions are in French, but you can write in English and get an English diagram:

> Draw how our online order works, from the customer to delivery. Our colors are #0B5D4A and #F2B705. Add a guided tour.

## Without Claude

The script needs Python 3.9 or later and nothing else:

```bash
cd diagrammes-interactifs
python scripts/diagramme.py assets/exemples/processus.json my-diagram.html --svg
```

Copy an example, change the text and run it again. Add `"langue": "en"` for English buttons. All fields are listed in [references/format.md](references/format.md) (in French). `--png` needs Chrome; the page also has a PNG button.

To use your brand, write a small file and add `--charte my-brand.json`:

```json
{"principale": "#0B5D4A", "accent": "#F2B705", "police_titre": "Montserrat", "logo": "logo.png", "signature": "My team"}
```

## Limits

- Keep to 20 elements or fewer. Split larger diagrams.
- On dense diagrams, a line or label can occasionally overlap another. Look at the result before you share it.
- Fonts are not embedded. If a font is not installed on the device, a similar one is used.
- The pages were tested in Chrome, not yet in Safari or Firefox.
- It does not draw number charts such as bars or curves.

## Privacy

The script works offline, and the pages load nothing from the internet. When you use the skill with Claude, what you describe is part of your conversation.

Found a problem? [Open an issue](https://github.com/fmarazi/t4d-claude-skills/issues), without personal data.

---

## Version française

Ce skill pour Claude transforme une description en diagramme interactif, à vos couleurs. Vous obtenez un seul fichier HTML qui marche hors ligne, plus des images PNG et SVG pour Word, PowerPoint ou les réseaux sociaux.

![Diagramme de séquence](../docs/diagrammes-interactifs/sequence.png)

**Pour l'essayer :** téléchargez [demo.html](../docs/diagrammes-interactifs/demo.html) (bouton **Download raw file**), puis ouvrez-le dans votre navigateur. Tous les exemples sont fictifs.

**Ce qu'il fait :** architecture d'un système, processus avec couloirs « qui fait quoi », organigramme, séquence et chronologie. Un clic sur une carte montre ses liens. Une visite guidée peut présenter le schéma étape par étape.

**Ce qu'il ne fait pas :** il ne dessine pas de graphiques de chiffres. Il a pour consigne de ne rien inventer : une information manquante s'affiche « ? ».

**Installation dans l'application Claude**

1. Téléchargez [diagrammes-interactifs.skill](../docs/diagrammes-interactifs/diagrammes-interactifs.skill).
2. Importez ce fichier dans la partie Skills des paramètres de Claude, si votre offre et votre organisation le permettent. S'il est refusé, remplacez la fin de son nom par `.zip`.

**Utilisation :** écrivez par exemple :

> Dessine le parcours d'une commande en ligne, du client à la livraison. Mes couleurs sont #0B5D4A et #F2B705. Ajoute une visite guidée.

> Voici notre procédure de congés. Fais-en un schéma vertical, lisible sur téléphone, avec un couloir par personne.

**Sans Claude :** le script fonctionne seul avec Python 3.9 ou plus. Copiez un exemple de `assets/exemples/`, changez le texte, puis lancez la commande donnée plus haut. Tous les champs sont expliqués dans [references/format.md](references/format.md).

**Avant de partager,** regardez toujours le résultat : sur un schéma très chargé, un trait ou une étiquette peut parfois en toucher un autre.

## License

[MIT](../LICENSE). Personal project, not an official product of any organization.
