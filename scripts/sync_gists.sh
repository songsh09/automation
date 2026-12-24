#!/usr/bin/env bash
# 유저스크립트 저장소(현재 폴더)의 */*.user.js 를 각자의 비밀 Gist로 배포 (gist-sync.yml이 실행)
#  1. Gist와 내용은 다른데 @version이 같으면 마지막 자리를 하나 올림, SCRIPT_VERSION도 @version에 맞춤
#  2. 폴더에 gist-id 파일이 없으면 비밀 Gist를 새로 만들고 @updateURL·@downloadURL을 넣음
#  3. 바뀐 버전·gist-id를 저장소에 먼저 올린 뒤 Gist에 복사
# 실행 기록이 공개되므로 스크립트 이름·Gist 주소·명령 오류 내용은 출력하지 않고 번호와 버전만 보여 줌
# 필요한 환경 변수: GH_TOKEN (Gist 쓰기), REPO_TOKEN (저장소 푸시), OWNER
set -euo pipefail
exec 3>&1 4>&2 2>/dev/null   # 명령 오류에 비공개 정보가 섞일 수 있어 가림
STEP=준비
trap 'echo "::error::실패한 단계: $STEP" >&3' ERR

T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
ver() { grep -m1 -oP '^// @version\s+\K\S+' "$1"; }
fix_const() { sed -i -E "s/^([[:space:]]*const SCRIPT_VERSION = ')[^']*'/\1$(ver "$1")'/" "$1"; }

shopt -s nullglob
n=0; changed=()
for f in */*.user.js; do
  n=$((n + 1)); dir=$(dirname "$f"); name=$(basename "$f"); STEP="스크립트 $n 확인"
  fix_const "$f"
  if [ ! -s "$dir/gist-id" ]; then
    STEP="스크립트 $n Gist 만들기"
    id=$(jq -n --rawfile c "$f" --arg f "$name" --arg d "$dir" \
      '{description: $d, public: false, files: {($f): {content: $c}}}' | gh api -X POST gists --input - --jq .id)
    [[ "$id" =~ ^[0-9a-f]+$ ]]
    echo "::add-mask::$id" >&3
    echo "$id" > "$dir/gist-id"
    url="https://gist.githubusercontent.com/$OWNER/$id/raw/$name"
    sed -i -E '/^\/\/ @(updateURL|downloadURL)/d' "$f"
    sed -i -E "0,/^(\/\/ @version.*)/s##\1\n// @updateURL    $url\n// @downloadURL  $url#" "$f"
    changed+=("$n:$f"); continue
  fi
  id=$(tr -d '[:space:]' < "$dir/gist-id"); [[ "$id" =~ ^[0-9a-f]+$ ]]
  echo "::add-mask::$id" >&3
  STEP="스크립트 $n Gist 읽기"
  gh api "gists/$id" > "$T/gist.json"
  jq -e --arg f "$name" '.files[$f].truncated != true' "$T/gist.json" > /dev/null
  jq -j --arg f "$name" '.files[$f].content // ""' "$T/gist.json" > "$T/old.js"
  if cmp -s "$T/old.js" "$f"; then echo "스크립트 $n: 이미 최신 ($(ver "$f"))" >&3; continue; fi
  if [ "$(ver "$T/old.js" || true)" = "$(ver "$f")" ]; then
    new=$(ver "$f" | awk -F. -v OFS=. '{ $NF = $NF + 1; print }')
    sed -i -E "0,/^(\/\/ @version[[:space:]]+).*/s//\1$new/" "$f"
    fix_const "$f"
    echo "스크립트 $n: 버전 자동 올림 $new" >&3
  fi
  changed+=("$n:$f")
done

STEP="저장소에 버전 올리기"
git add -A -- '*/*.user.js' '*/gist-id'
if ! git diff --cached --quiet; then
  git config user.name "github-actions[bot]"
  git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
  git commit -qm "Gist 동기화: 버전·업데이트 주소"
  git push -q origin HEAD:main
fi

for x in "${changed[@]}"; do
  i=${x%%:*}; f=${x#*:}; dir=$(dirname "$f"); name=$(basename "$f"); STEP="스크립트 $i Gist에 복사"
  id=$(tr -d '[:space:]' < "$dir/gist-id")
  gh api "gists/$id" --jq '.files | keys' > "$T/keys.json"
  # Gist를 이 파일 하나로 맞춤
  jq -n --rawfile c "$f" --arg f "$name" --arg d "$dir" --slurpfile old "$T/keys.json" \
    '{description: $d, files: (($old[0] | map({(.): null}) | add // {}) + {($f): {content: $c}})}' \
    | gh api -X PATCH "gists/$id" --input - > /dev/null
  echo "스크립트 $i: Gist 업데이트 완료 ($(ver "$f"))" >&3
done
echo "끝: 스크립트 $n개 중 ${#changed[@]}개 배포" >&3
