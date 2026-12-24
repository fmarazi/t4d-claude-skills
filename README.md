# T4D skills for Claude

Five reusable skills for Technology for Development (T4D) work. Each one is a folder with a `SKILL.md` file that tells Claude how to do one task the same way every time. The skills are written in French.

| Skill | What it does |
|---|---|
| [`formulaire-kobotoolbox`](formulaire-kobotoolbox/SKILL.md) | Builds a KoboToolbox survey as an XLSForm, with a test plan |
| [`note-conceptuelle-t4d`](note-conceptuelle-t4d/SKILL.md) | Writes a concept note for a digital project |
| [`powerapps-sharepoint-app`](powerapps-sharepoint-app/SKILL.md) | Designs a Power Apps canvas app on SharePoint lists |
| [`rapport-incident-ict`](rapport-incident-ict/SKILL.md) | Writes an ICT incident report in line with ITIL 4 |
| [`analyse-donnees-python`](analyse-donnees-python/SKILL.md) | Analyses a dataset in Python, from cleaning to findings |

## Install

For Claude Code, copy a skill folder to `~/.claude/skills/`:

```bash
git clone https://github.com/fmarazi/t4d-claude-skills
cp -r t4d-claude-skills/formulaire-kobotoolbox ~/.claude/skills/
```

## License

[MIT](LICENSE). This is a personal project, not an official product of any organisation.
