#!/usr/bin/env bash
# Sets up the Humanizer for Ollama: installs python-docx, pulls a base model,
# and creates an Ollama model called "humanizer" with the skill built in.
# Usage:  bash ollama/setup.sh            (uses llama3.1:8b)
#         bash ollama/setup.sh qwen2.5:7b (pick another base model)
set -euo pipefail
BASE="${1:-llama3.1:8b}"
DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL="$DIR/../.github/skills/humanizer/SKILL.md"

command -v ollama >/dev/null || { echo "Ollama isn't installed. Run: curl -fsSL https://ollama.com/install.sh | sh"; exit 1; }

if ! python3 -c "import docx" 2>/dev/null; then
  echo "Installing python-docx..."
  sudo apt-get install -y python3-docx || pip install --user python-docx
fi

echo "Pulling base model $BASE (first time only, a few GB)..."
ollama pull "$BASE"

{
  echo "FROM $BASE"
  echo "PARAMETER num_ctx 16384"
  echo "PARAMETER temperature 0.4"
  echo 'SYSTEM """'
  awk 'n>=2; /^---$/ && n<2 {n++}' "$SKILL"
  echo '"""'
} > "$DIR/Modelfile"

ollama create humanizer -f "$DIR/Modelfile"
echo
echo "Ready. Try:  ollama run humanizer"
echo "Word docs:   python3 ollama/humanize_docx.py yourfile.docx"
