#!/usr/bin/env bash
# Build the slide PDFs with Marp CLI.
# Usage: slides/build.sh            (builds min and normal)
#        slides/build.sh rup-v0.2-min
set -euo pipefail

cd "$(dirname "$0")"

targets=("$@")
if [ ${#targets[@]} -eq 0 ]; then
  targets=(rup-v0.2-min rup-v0.2-normal rup-v0.2)
fi

for name in "${targets[@]}"; do
  npx --yes @marp-team/marp-cli@latest \
    --theme-set rup-theme.css \
    --allow-local-files \
    --no-stdin \
    --pdf "${name}.md" -o "${name}.pdf"
done
