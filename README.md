# T4D skills for Claude

Seven reusable skills for Technology for Development (T4D) work and careers. Each one is a folder with a `SKILL.md` file that tells Claude how to do one task the same way every time. `un-ngo-job-application` is written in English and produces documents in English or French. The others are written in French.

| Skill | What it does |
|---|---|
| [`un-ngo-job-application`](un-ngo-job-application/README.md) | Compares a UN or NGO vacancy with a CV, then writes a tailored CV and cover letter in Word |
| [`diagrammes-interactifs`](diagrammes-interactifs/README.md) | Draws interactive diagrams in your own colors as one offline HTML file, with PNG and SVG |
| [`formulaire-kobotoolbox`](formulaire-kobotoolbox/SKILL.md) | Builds a KoboToolbox survey as an XLSForm, with a test plan |
| [`note-conceptuelle-t4d`](note-conceptuelle-t4d/SKILL.md) | Writes a concept note for a digital project |
| [`powerapps-sharepoint-app`](powerapps-sharepoint-app/SKILL.md) | Designs a Power Apps canvas app on SharePoint lists |
| [`rapport-incident-ict`](rapport-incident-ict/SKILL.md) | Writes an ICT incident report in line with ITIL 4 |
| [`analyse-donnees-python`](analyse-donnees-python/SKILL.md) | Analyses a dataset in Python, from cleaning to findings |

## Install

For Claude Code, copy a skill folder to `~/.claude/skills/`:

```bash
git clone https://github.com/fmarazi/t4d-claude-skills
mkdir -p ~/.claude/skills
cp -r t4d-claude-skills/formulaire-kobotoolbox ~/.claude/skills/
```

## Featured: UN and NGO job applications

[![Sample CV made with the skill](docs/un-ngo-job-application/cv-en.png)](un-ngo-job-application/README.md)

`un-ngo-job-application` compares a vacancy with your CV, then writes a tailored CV and cover letter in Word. [Read the guide](un-ngo-job-application/README.md) (English and French).

## Featured: interactive diagrams

[![Architecture diagram made with the skill](docs/diagrammes-interactifs/architecture.png)](diagrammes-interactifs/README.md)

`diagrammes-interactifs` turns a description into a clickable diagram, with a guided tour and your own brand colors. [Read the guide](diagrammes-interactifs/README.md) (English and French).

## License

[MIT](LICENSE). This is a personal project, not an official product of any organisation.
