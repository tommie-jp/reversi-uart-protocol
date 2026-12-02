#!/usr/bin/env bash
# Build the slide PDFs with Marp CLI.
# Usage: slides/build.sh            (builds all three decks)
#        slides/build.sh rup-v0.2-min
set -euo pipefail

cd "$(dirname "$0")"

targets=("$@")
if [ ${#targets[@]} -eq 0 ]; then
  targets=(rup-v0.2-min rup-v0.2-normal rup-v0.2)
fi

# Copy rup-theme.css into each deck so the .md carries its own design.
python3 -I ./sync-style.py "${targets[@]/%/.md}"

for name in "${targets[@]}"; do
  npx --yes @marp-team/marp-cli@latest \
    --allow-local-files \
    --no-stdin \
    --pdf "${name}.md" -o "${name}.pdf"
done
