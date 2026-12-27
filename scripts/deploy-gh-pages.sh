#!/usr/bin/env bash
# GitHub Pages 'gh-pages' 브랜치 배포 스크립트(대체 경로).
# GitHub Actions 워크플로(.github/workflows/deploy.yml)를 쓸 수 없을 때,
# 하위 경로(BASE_PATH) 기준으로 빌드한 dist/를 gh-pages 브랜치에 밀어 넣는다.
# 저장소 Settings → Pages → Build and deployment → Source 가
# "Deploy from a branch" (gh-pages / (root)) 로 설정되어 있어야 한다.
set -euo pipefail
cd "$(dirname "$0")/.."

SITE="${SITE:-https://mitchumchoi.github.io}"
BASE_PATH="${BASE_PATH:-/richtozero-blog}"
REMOTE="${REMOTE:-https://github.com/mitchumchoi/richtozero-blog.git}"

SITE="$SITE" BASE_PATH="$BASE_PATH" npm run build

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
cp -r dist/. "$TMP"/
touch "$TMP/.nojekyll"   # _astro/ 폴더를 Jekyll이 무시하지 않도록

cd "$TMP"
git init -q -b gh-pages
git add -A
git -c user.name=mitchumchoi -c user.email=mitchumchoi@users.noreply.github.com \
  commit -q -m "deploy: GitHub Pages build $(date -u +%Y-%m-%dT%H:%M:%SZ)"
git push -f "$REMOTE" gh-pages
echo "gh-pages 브랜치에 배포했습니다: $SITE$BASE_PATH/"
