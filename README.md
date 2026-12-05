# Human COPILOT

This repo holds the [Humanizer](https://github.com/blader/humanizer) skill (v4.0.0, MIT license) set up for GitHub Copilot. Humanizer rewrites AI-sounding text so it reads like a person wrote it.

The skill lives at `.github/skills/humanizer/SKILL.md`. Copilot loads it from that folder whenever you work in this repo.

## Use it

In VS Code, open this repo and switch Copilot Chat to **Agent** mode. Then type:

```
/humanizer
[paste your text]
```

You can also ask in plain words, for example: "Humanize the prose in notes.md".

The Copilot CLI and the Copilot coding agent pick up the skill in this repo too.

## Use it in every project

Copy the folder to your personal skills folder:

```bash
mkdir -p ~/.copilot/skills
cp -r .github/skills/humanizer ~/.copilot/skills/
```

## Update it

Copy the latest `SKILL.md` from https://github.com/blader/humanizer over the one in `.github/skills/humanizer/`.
