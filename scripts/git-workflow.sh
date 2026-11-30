#!/usr/bin/env bash
# Phase 1 demo: branches, merge, deliberate merge conflict + resolution.
# Run inside the cloned repo. Take screenshots of each step for the report.
set -e
git checkout -b feature/login-ui
sed -i 's/<h4>Login<\/h4>/<h4>Sign In<\/h4>/' app/templates/login.html
git commit -am "feat: rename login heading (feature branch)"

git checkout main
git checkout -b feature/login-heading-alt
sed -i 's/<h4>Login<\/h4>/<h4>Welcome Back<\/h4>/' app/templates/login.html
git commit -am "feat: alternate login heading"

git checkout main
git merge feature/login-ui                       # fast-forward / clean
git merge feature/login-heading-alt || echo ">>> CONFLICT - resolve manually"
git status
echo "Edit app/templates/login.html, remove <<<<<<< ======= >>>>>>> markers, then:"
echo "  git add app/templates/login.html && git commit -m 'merge: resolve login heading conflict'"
git log --oneline --graph --all
