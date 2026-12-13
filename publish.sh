#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
remote=https://github.com/ShilpaYR/Project-assignment-submission-Group.git
dest=$(mktemp -d)/InkCheck
git clone "$remote" "$dest"
if [ -n "$(git -C "$dest" ls-files)" ]; then
  echo "The repository already contains files. Stopped before changing it. Clean checkout at $dest"
  exit 2
fi
test -s video/final_presentation_github.mp4
tar --exclude=.git --exclude=.venv --exclude=.env --exclude=work --exclude=mlruns --exclude=mlartifacts --exclude='__pycache__' --exclude=.pytest_cache --exclude=.DS_Store --exclude=final_presentation.mp4 -cf - . | tar -xf - -C "$dest"
cd "$dest"
git add -A
git commit -m "Submit InkCheck training, review desk, evaluation and presentation"
git push origin HEAD:main
echo "Verify the run at https://github.com/ShilpaYR/Project-assignment-submission-Group/actions"
