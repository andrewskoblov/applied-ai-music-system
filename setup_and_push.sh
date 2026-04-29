#!/bin/bash
# setup_and_push.sh
# Run this once to initialize the git repo and push everything to GitHub.
# Usage: bash setup_and_push.sh

set -e

echo ""
echo "========================================"
echo "  Applied AI Music System — Setup & Push"
echo "========================================"
echo ""

# Step 1: Init git
git init
git add .
git commit -m "Initial commit: Applied AI Music Recommendation System (CodePath AI110 Final)"

echo ""
echo "Now we need to connect to your GitHub repo."
echo "Go to github.com/new and create a NEW empty public repo named:"
echo "  applied-ai-music-system"
echo ""
read -p "Paste your new repo URL (e.g. https://github.com/andrewskoblov/applied-ai-music-system.git): " REPO_URL

git remote add origin "$REPO_URL"
git branch -M main
git push -u origin main

echo ""
echo "========================================"
echo "  Done! Your project is live on GitHub."
echo "========================================"
echo ""
echo "Next steps:"
echo "  1. Record your Loom walkthrough showing main.py running"
echo "  2. Add the Loom link to README.md"
echo "  3. Run: git add README.md && git commit -m 'Add Loom link' && git push"
echo ""
