#!/usr/bin/env bash
# Run from a clean bare repository with a public, credential-free origin.
set -euo pipefail
mode=${1:?pr or release}
pr=${2:?PR number}
[[ $pr =~ ^[1-9][0-9]{0,9}$ && $POLICY_SHA =~ ^[0-9a-f]{40}$ ]]
[[ $GITHUB_REPOSITORY =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]]
[[ $(git remote get-url origin) == "https://github.com/$GITHUB_REPOSITORY.git" ]]
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

snapshot() {
  gh api "repos/$GITHUB_REPOSITORY/pulls/$pr" --jq \
    '[.head.sha,.base.ref,.base.sha,.state,(.merged|tostring),(.merge_commit_sha // "-")] | @tsv'
}
initial=$(snapshot)
IFS=$'\t' read -r head branch api_base state merged merge <<< "$initial"
[[ $head =~ ^[0-9a-f]{40}$ && $branch == main ]]
git fetch --quiet --no-tags origin '+refs/heads/main:refs/inspect/main' \
  "+refs/pull/$pr/head:refs/inspect/candidate" '+refs/heads/quality-evidence:refs/inspect/evidence' \
  '+refs/tags/v*:refs/tags/v*'
main=$(git rev-parse refs/inspect/main)
[[ $(git rev-parse refs/inspect/candidate) == "$head" ]]
git fetch --quiet --no-tags origin "refs/tags/quality-plan/$head:refs/tags/quality-plan/$head"
if [[ $mode == pr ]]; then
  [[ $state == open && $merged == false && $api_base == "$main" && ${EXPECTED_HEAD:-} == "$head" ]]
  base=$main
  git fetch --quiet --no-tags origin "+refs/pull/$pr/merge:refs/inspect/merge"
  [[ $(git rev-list --parents -1 refs/inspect/merge) == "$(git rev-parse refs/inspect/merge) $base $head" ]]
  [[ $(git rev-parse 'refs/inspect/merge^{tree}') == "$(git rev-parse "$head^{tree}")" ]]
elif [[ $mode == release ]]; then
  [[ $state == closed && $merged == true && $main == "$merge" && $main == "${EXPECTED_MAIN:-}" ]]
  base=$(git rev-parse "$main^")
  [[ $(git rev-list --parents -1 "$main") == "$main $base" ]] # squash-only
  [[ $(git rev-parse "$main^{tree}") == "$(git rev-parse "$head^{tree}")" ]]
else
  exit 1
fi
evidence=$(git rev-parse refs/inspect/evidence)
python3 -I "$QUALITY_ROOT/gate.py" "$base" "$head" "$POLICY_SHA" "$evidence" "$GITHUB_REPOSITORY" > "$tmp/result"
version=$(jq -er '.version' "$tmp/result")
baseline_version=$(jq -er '.baseline_version' "$tmp/result")
if [[ $baseline_version != 0.1.0 ]]; then
  gh api "repos/$GITHUB_REPOSITORY/releases/tags/v$baseline_version" > "$tmp/baseline"
  jq -e --arg tag "v$baseline_version" \
    '.tag_name == $tag and .draft == false and .prerelease == false and .published_at != null' \
    "$tmp/baseline" >/dev/null
fi
proof_tree=$(git rev-parse "$evidence:$head")
cat "$tmp/result"
[[ $(snapshot) == "$initial" ]]
[[ $(git ls-remote --exit-code origin refs/heads/main | cut -f1) == "$main" ]]
if [[ -n ${GITHUB_OUTPUT:-} ]]; then
  printf 'head=%s\nmain=%s\nversion=%s\nevidence=%s\n' "$head" "$main" "$version" "$proof_tree" >> "$GITHUB_OUTPUT"
fi
