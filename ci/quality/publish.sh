#!/usr/bin/env bash
set -euo pipefail
[[ $EXPECTED_MAIN =~ ^[0-9a-f]{40}$ && $HEAD_SHA =~ ^[0-9a-f]{40}$ ]]
[[ $EVIDENCE_TREE =~ ^[0-9a-f]{40}$ ]]
[[ $VERSION =~ ^[0-9]+\.[0-9]+\.[0-9]+$ && $STATUS_BOT_ID =~ ^[1-9][0-9]*$ ]]
api="repos/$GITHUB_REPOSITORY"
tag="v$VERSION"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git show "$EXPECTED_MAIN:releases/$tag.md" > "$tmp/notes"
gh api --paginate --slurp "$api/commits/$HEAD_SHA/statuses?per_page=100" > "$tmp/statuses"
jq -e --argjson bot "$STATUS_BOT_ID" --arg proof "Verified evidence $EVIDENCE_TREE" \
  '[.[][] | select(.context == "bstack/independent-quality")][0] |
   .state == "success" and .creator.id == $bot and .description == $proof' "$tmp/statuses" >/dev/null

current_main() {
  [[ $(gh api "$api/git/ref/heads/main" --jq '.object.sha') == "$EXPECTED_MAIN" ]]
}
tag_matches() {
  [[ $(gh api "$api/git/ref/tags/$tag" --jq '[.object.type,.object.sha] | join(" ")') == "commit $EXPECTED_MAIN" ]]
}
# Reconcile from authoritative reads first. Transport errors are never absence.
get_release() {
  gh api --paginate --slurp "$api/releases?per_page=100" |
    jq -c --arg tag "$tag" '[.[][] | select(.tag_name == $tag)]'
}
check_release() {
  jq -e --rawfile notes "$tmp/notes" --arg tag "$tag" \
    'length == 1 and (.[0] | .draft == false and .prerelease == false and
      .tag_name == $tag and .name == $tag and .body == $notes)' >/dev/null
}
current_main
refs=$(gh api "$api/git/matching-refs/tags/$tag")
if jq -e --arg ref "refs/tags/$tag" 'any(.[]; .ref == $ref)' <<< "$refs" >/dev/null; then
  tag_matches
else
  gh api --method POST "$api/git/refs" -f ref="refs/tags/$tag" -f sha="$EXPECTED_MAIN" --silent
  tag_matches
fi
existing=$(get_release)
if [[ $existing == '[]' ]]; then
  current_main
  gh api --method POST "$api/releases" -f tag_name="$tag" -f target_commitish="$EXPECTED_MAIN" \
    -f name="$tag" -F "body=@$tmp/notes" --silent
fi
tag_matches
get_release | check_release
