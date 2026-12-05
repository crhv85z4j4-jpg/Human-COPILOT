#!/usr/bin/env python3
"""Humanize a Word document (.docx) with a local Ollama model.

Rewrites each body paragraph (and table cell paragraph) using the Humanizer
skill as the system prompt, and saves a new file next to the original:
    report.docx  ->  report.humanized.docx

The original file is never changed.

Usage:
    python3 humanize_docx.py report.docx
    python3 humanize_docx.py report.docx --model qwen2.5:7b
    python3 humanize_docx.py report.docx -o cleaned.docx
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

try:
    import docx  # python-docx
except ImportError:
    sys.exit("python-docx is missing. Install it with:  sudo apt install python3-docx\n"
             "(or: pip install python-docx)")

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / ".github" / "skills" / "humanizer" / "SKILL.md"

DOC_MODE = """

## Mode for this conversation: document paragraphs

You are editing a Word document one paragraph at a time. Each user message is a
single paragraph from the document, sometimes preceded by the previous paragraph
for context. Apply the process above silently and return ONLY the final rewrite of
the paragraph marked PARAGRAPH: no list of tells, no first draft, no preamble such
as "Here is", no quotation marks around it, no markdown. Never rewrite or repeat the
context paragraph. If the paragraph has no tells, return it unchanged."""

PREAMBLE = re.compile(
    r"^(here('s| is)[^:\n]*:|sure[^:\n]*:|rewritten[^:\n]*:|final( version| rewrite)?:|paragraph:)\s*",
    re.IGNORECASE)


def load_system_prompt():
    text = SKILL.read_text(encoding="utf-8")
    if text.startswith("---"):
        text = text.split("---", 2)[2]  # drop YAML front matter
    return text.strip() + DOC_MODE


def ask(host, model, system, user, ctx):
    body = json.dumps({
        "model": model,
        "stream": False,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user}],
        "options": {"num_ctx": ctx, "temperature": 0.4},
    }).encode()
    req = urllib.request.Request(host.rstrip("/") + "/api/chat", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())["message"]["content"]


def clean(reply):
    reply = re.sub(r"<think>.*?</think>", "", reply, flags=re.S).strip()
    reply = PREAMBLE.sub("", reply).strip()
    if len(reply) > 1 and reply[0] in "\"'“" and reply[-1] in "\"'”":
        reply = reply[1:-1].strip()
    return reply.replace("**", "")


def set_text(par, text):
    """Replace paragraph text, keeping the paragraph style and first run's formatting."""
    runs = par.runs
    if not runs:
        par.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r._element.getparent().remove(r._element)


def paragraphs(document):
    for p in document.paragraphs:
        yield p
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                yield from cell.paragraphs


def should_rewrite(par, min_words):
    style = (par.style.name if par.style is not None else "").lower()
    if style.startswith(("heading", "title", "subtitle", "toc", "caption")):
        return False
    return len(par.text.split()) >= min_words


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="the .docx file to humanize")
    ap.add_argument("-o", "--output", help="output file (default: NAME.humanized.docx)")
    ap.add_argument("--model", default="humanizer",
                    help="Ollama model name (default: humanizer, made by setup.sh)")
    ap.add_argument("--host", default="http://localhost:11434", help="Ollama address")
    ap.add_argument("--ctx", type=int, default=16384,
                    help="context window in tokens; the skill alone needs ~9000")
    ap.add_argument("--min-words", type=int, default=8,
                    help="skip paragraphs shorter than this (default 8)")
    args = ap.parse_args()

    src = Path(args.input)
    if src.suffix.lower() != ".docx":
        sys.exit("Only .docx files are supported. In Word, use File > Save As > .docx first.")
    out = Path(args.output) if args.output else src.with_name(src.stem + ".humanized.docx")

    system = load_system_prompt()
    document = docx.Document(str(src))
    todo = [p for p in paragraphs(document) if should_rewrite(p, args.min_words)]
    if not todo:
        sys.exit("No paragraphs long enough to rewrite.")

    print(f"Humanizing {len(todo)} paragraphs with model '{args.model}'...")
    changed = kept = 0
    prev = ""
    for i, par in enumerate(todo, 1):
        original = par.text.strip()
        user = (f"CONTEXT (do not rewrite):\n{prev}\n\n" if prev else "") + f"PARAGRAPH:\n{original}"
        try:
            reply = clean(ask(args.host, args.model, system, user, args.ctx))
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")
            sys.exit(f"Ollama error: {detail}\nIs the model pulled? Try: ollama list")
        except urllib.error.URLError:
            sys.exit(f"Can't reach Ollama at {args.host}. Start it with:  ollama serve")
        # Guard against a reply that is empty or wildly off in length.
        ratio = len(reply) / max(len(original), 1)
        if not reply or ratio < 0.3 or ratio > 2.5:
            print(f"  [{i}/{len(todo)}] kept original (model reply looked wrong)")
            kept += 1
        elif reply != original:
            set_text(par, reply)
            changed += 1
            print(f"  [{i}/{len(todo)}] rewritten")
        else:
            print(f"  [{i}/{len(todo)}] no change needed")
        prev = original

    document.save(str(out))
    print(f"\nDone: {changed} rewritten, {kept} kept as-is. Saved to {out}")


if __name__ == "__main__":
    main()
