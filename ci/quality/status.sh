#!/usr/bin/env bash
# Independent operator only. GH_TOKEN must be a short-lived installation token
# for the dedicated statuses:write App. No signing keys are needed here.
set -euo pipefail
: "${GH_TOKEN:?use the independent status App installation token}"
: "${EXPECTED_HEAD:?supply the exact reviewed PR head}"
[[ $EXPECTED_HEAD =~ ^[0-9a-f]{40}$ && $POLICY_SHA =~ ^[0-9a-f]{40}$ ]]
root=$(cd "$(dirname "$0")" && pwd)
trusted=$(git -C "$root" rev-parse HEAD)
[[ $trusted == "$POLICY_SHA" ]]
git -C "$root" diff --quiet "$trusted" -- ':(top)ci/quality'
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
git init --bare -q "$work/objects.git"
cd "$work/objects.git"
git remote add origin "https://github.com/$GITHUB_REPOSITORY.git"
git fetch --quiet --no-tags origin "$POLICY_SHA"
git show "$POLICY_SHA:ci/quality/gate.py" > "$work/gate.py"
git show "$POLICY_SHA:ci/quality/inspect.sh" > "$work/inspect.sh"
export QUALITY_ROOT=$work
export GITHUB_OUTPUT="$work/verified"
post() {
  gh api --method POST "repos/$GITHUB_REPOSITORY/statuses/$EXPECTED_HEAD" \
    -f state="$1" -f context='bstack/independent-quality' -f description="$2" --silent
}
post pending 'Verifying signed quality evidence'
if bash "$work/inspect.sh" pr "$1"; then
  proof_tree=$(sed -n 's/^evidence=//p' "$GITHUB_OUTPUT")
  [[ $proof_tree =~ ^[0-9a-f]{40}$ ]]
  post success "Verified evidence $proof_tree"
else
  post failure 'Verification failed or evidence unavailable'
  exit 1
fi
