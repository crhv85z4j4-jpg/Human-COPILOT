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

## Use it with Ollama (offline, and for Word documents)

You need [Ollama](https://ollama.com) installed. On Linux or WSL, install it with `curl -fsSL https://ollama.com/install.sh | sh`.

Set it up once from this repo's folder:

```bash
bash ollama/setup.sh              # uses llama3.1:8b; or: bash ollama/setup.sh qwen2.5:7b
```

This creates an Ollama model called `humanizer` with the skill built in.

**Chat:** run `ollama run humanizer` and paste text.

**Word documents:**

```bash
python3 ollama/humanize_docx.py "My Report.docx"
```

It saves `My Report.humanized.docx` next to the original and never changes the original. Headings and short lines (under 8 words) are left alone. Body paragraphs and table text are rewritten one at a time.

Limits:
- **Formatting:** paragraph styles are kept, but bold or italic on just a few words inside a rewritten paragraph is lost. The whole paragraph takes the first word's formatting.
- **Only .docx files:** for an older `.doc` file, save it as `.docx` in Word first.
- **Model size:** small local models follow the skill less closely than Copilot or Claude do. Bigger models do better if your computer can run them, for example `qwen2.5:14b`.
- **Speed and memory:** the skill takes about 9,000 tokens of context, so each paragraph takes a few seconds, and an 8B model needs about 8 GB of RAM.
