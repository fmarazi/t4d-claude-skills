# un-ngo-job-application

A Claude skill that helps you apply for jobs at the UN, international organizations and NGOs. It compares a vacancy with your CV, tells you honestly whether to apply, then writes a CV and a cover letter as Word files.

[Version française](#version-française)

![Two-page sample CV in English](../docs/un-ngo-job-application/cv-en.png)

Open the samples in Word: [CV](../docs/un-ngo-job-application/cv-en.docx) and [letter](../docs/un-ngo-job-application/letter-en.docx) in English, [CV](../docs/un-ngo-job-application/cv-fr.docx) and [letter](../docs/un-ngo-job-application/letter-fr.docx) in French. All people and organizations in them are fictional.

## What it does

1. Lists the requirements of the vacancy.
2. Shows which ones your CV proves, partly proves or misses.
3. Gives a verdict: apply, apply with care, or do not apply.
4. Writes a tailored CV and a one-page cover letter in English or French.
5. Prepares text for the online form.
6. Runs a practice competency-based interview, using real stories from your career.

## What it does not do

- It does not invent facts. A missing figure appears in yellow, such as `[number of users]`.
- It does not submit applications or send e-mails.
- It does not help during a live test or interview.
- It cannot promise that you will be shortlisted.

## Install

**In the Claude app**

1. Download this repository (**Code > Download ZIP**) and unzip it.
2. Compress the `un-ngo-job-application` folder into its own ZIP file.
3. Upload that file in the skills section of the Claude settings. This depends on your plan and, on a work account, on your organization.

**In Claude Code**

```bash
git clone https://github.com/fmarazi/t4d-claude-skills
mkdir -p ~/.claude/skills
cp -r t4d-claude-skills/un-ngo-job-application ~/.claude/skills/
```

## Use

Attach your CV, then write for example:

> Here is my CV and the link to a P-3 vacancy. Should I apply? If yes, prepare my CV and cover letter.

> I have a competency-based interview next week. Here is the vacancy. Let's practice one question at a time.

Read every line before you send anything. The application is yours, and organizations have their own rules on AI. UNDP, for example, publishes [guidance for candidates](https://www.undp.org/careers/using-ai-responsibly-undp-recruitment-and-selection).

## The Word files

- Real Word styles and bullets, so the files are easy to edit
- One column, with no tables, images or text boxes, so screening software can read the text in order
- A4 or US Letter
- Job titles stay with their first bullets when a page ends
- French spacing before `: ; ? !` and typographic apostrophes

You can also use the script without Claude. It needs Python 3.10 or later:

```bash
pip install python-docx
cd un-ngo-job-application
python scripts/build_word.py assets/example-en.json output
```

Copy an example, replace the text with your own and run the script again.

| Field | Meaning |
|---|---|
| `lang` | `en` or `fr` |
| `paper` | `A4` or `Letter` |
| `cv_pages` | Page limit for the CV (3 if left out) |
| `job` | Title of the post, used in the file name |
| `person` | Name, location, phone, e-mail, LinkedIn |
| `cv` | Sections of the CV. Leave out the ones you do not need |
| `letter` | Date, recipient, subject, greeting, paragraphs, closing |

The script reports placeholders that remain. It also checks the number of pages if LibreOffice is installed.

## Privacy

The script works offline and only writes the Word files. When you use the skill with Claude, your CV is part of your conversation. If you copy this repository, do not commit your own CV or JSON file to a public one.

## Files

| Path | Content |
|---|---|
| `SKILL.md` | Instructions for Claude |
| `references/interview.md` | Values, competencies and STAR method |
| `scripts/build_word.py` | Word file builder |
| `assets/` | Fictional examples in English and French |

## Limits

- The layout was checked in LibreOffice. Page breaks can differ slightly in Microsoft Word.
- Organizations change their forms and competency frameworks. The vacancy always comes first.
- This is a personal project. It is not linked to or approved by the United Nations or any other organization.

Found a problem? [Open an issue](https://github.com/fmarazi/t4d-claude-skills/issues), without personal data.

---

## Version française

Ce skill pour Claude vous aide à postuler à l'ONU, dans une organisation internationale ou une ONG. Il compare l'offre à votre CV, vous dit franchement s'il faut postuler, puis rédige un CV et une lettre de motivation au format Word.

![Exemple de CV en français](../docs/un-ngo-job-application/cv-fr.png)

**Ce qu'il fait :** tableau des exigences, verdict, CV et lettre adaptés en français ou en anglais, textes pour le formulaire en ligne, entraînement à l'entretien par compétences.

**Ce qu'il ne fait pas :** il n'invente aucun fait, n'envoie aucune candidature et n'aide pas pendant un test ou un entretien. Une information manquante apparaît en jaune.

**Installation dans l'application Claude**

1. Téléchargez ce dépôt (**Code > Download ZIP**) et décompressez-le.
2. Compressez le dossier `un-ngo-job-application` dans son propre fichier ZIP.
3. Importez ce fichier dans la partie Skills des paramètres de Claude, si votre offre et votre organisation le permettent.

**Utilisation :** joignez votre CV, puis écrivez par exemple :

> Voici mon CV et le lien d'une offre P-3. Est-ce que je dois postuler ? Si oui, prépare mon CV et ma lettre.

Relisez chaque ligne avant l'envoi et vérifiez les règles de l'organisation sur l'IA. Ne publiez jamais votre CV dans un dépôt public.

Projet personnel, sans lien avec les Nations Unies ni aucune autre organisation.

## License

[MIT](../LICENSE)
