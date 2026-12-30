# Quality gate

A release needs a genuinely better skill set, an independently verified PR status and owner approval. Missing evidence blocks qualification. The feature-branch workflow can run contract tests immediately.

| Decision | Evidence |
| --- | --- |
| Are the shipped skills better? | Both native clients, every skill alone and all installed together, exact candidate against the published release and an empty installation |
| Can a release PR merge? | Passing Actions **Quality gate**, passing **bstack/independent-quality** from the designated App, up-to-date base and independent review |
| Can this version ship? | Protected controller, approved environment, published previous release, signed evidence replay, exact merged tree, unique increasing manifest version, matching notes and protected tag |

## Routine source changes

For changes to the two current skills use the [matched source check](ROUTINE.md).
A source commit does not change the installed version. The release comparison
uses the original published tag or initial commit even when main has newer
skill Markdown. Catalog or manifest drift still blocks that comparison.

## Offline checks

Run these from the repository root. Python 3.9+, Git, Bash, jq and OpenSSH with SSH signature support are required. Tests use ephemeral identities and synthetic results.

```sh
python3 -Bm unittest discover -s ci/quality -p 'test_*.py'
skill-up validate ci/quality/example/evals/eval.yaml
```

To verify real evidence offline, use a clean operator copy of the reviewed policy at `POLICY_SHA`. In a separate bare object store containing both commits, the policy, the evidence commit, the immutable plan tag and previous release tag, run the following. The two key variables contain **public** keys in two-field OpenSSH format. Missing objects or keys block.

```sh
python3 -I "$QUALITY_ROOT/gate.py" "$BASE" "$HEAD_SHA" "$POLICY_SHA" "$EVIDENCE_SHA" "$GITHUB_REPOSITORY"
```

Offline verification covers signatures, bindings, the matrix and content rules. The online inspector also checks the live PR and main refs, test merge, and published release. A green contract test never substitutes for either.

## Freeze, run and grade

1. A trusted evaluator starts on clean, separate runner and grading systems. Freeze the approved head, base, release, policy, native CLI builds, exact Skill-Up 1.0.0 binary, image digest, model IDs, inference/budget settings, fixtures, blinded assignment and rubric before generation. Record input bytes and SHA-256 privately. A new candidate, changed procedure or exposed held-out task needs a fresh plan. Calibrate the grader on separate examples. Obtain the case owner's approval before sharing private data.
2. For each installation scope, register **two distinct positive tasks and one negative per split**, both representative and held out. On the combined installation, include a joint handoff in each split and a single-skill route for each discovered skill. Cover *all* installed skills individually. Use different task problems across splits and scopes. Keep held-out prompts, fixtures and anchors outside candidate and public Git history. A case owner checks semantic distinctness and absence from tuning. A hash alone cannot establish either.
3. Use a distinct immutable `quality-plan/<full-head>` tag on an evidence commit in this repository. Its commit contains `<head>/plan.json` and `plan.sig`. Lock this tag against replacement or deletion and record the remote creation before starting. The runner signs the exact bytes. The local operator independently checks the chronology, run inventory, raw records and frozen protocol before allowing its status. Evaluation and status authority belong to people or services independent of the PR author.
4. Prepare one trial at a time on the **trusted evaluator** using the command below. Its clean output directory contains the exact scoped skill Markdown and a credential-free Skill-Up v1 suite. The release arm uses the release commit. For a new skill the individual release arm is empty. The no-skill arm is always empty. Use both native clients, all three arms and exactly two independent repetitions. Randomize order, retain every attempt and use new sandbox/session IDs. The current two-skill minimum is **216 sessions**. Incremental cost and capacity require separate approval.

```sh
python3 "$QUALITY_ROOT/prepare_trial.py" plan.json "$CASE_ID" "$CLIENT" "$ARM" case-bundle.json client-settings.json "$FRESH_TRIAL_DIR"
skill-up validate "$FRESH_TRIAL_DIR/evals/eval.yaml"
```

The private case bundle contains `prompt`, four independent `anchors` and case-specific `critical` conditions. Put self-contained synthetic fixtures in the prompt for this adapter. Per-client settings contain `image` pinned by digest, `model`, `broker` (HTTPS URL), `max_turns` and `timeout_seconds`. Freeze any other effective model or client settings in the same file and confirm them on real sessions. Only the prompt goes to the model. The bundled public examples demonstrate the Skill-Up format and cannot serve as held-outs.

5. Provision an isolated OpenSandbox endpoint and prebuilt images with the two pinned clients. Enforce the generated broker-only egress policy. The model broker authenticates the sandbox externally and keeps upstream provider credentials outside it. The evaluator, grader and GitHub App keys stay off the execution host. No host homes, Docker sockets, shared state, privileged mounts, personal login, real customer fixtures or signing material. Use a harmless probe to verify isolation, host routing, native discovery, no-skill baseline, usage accounting and broker access on **each client**. Skill-Up or a client may require a key during initialization. An agreed public dummy value is permissible only if the separately authenticated broker works without an in-sandbox secret. Stop if these contracts cannot be verified.
6. After these checks and spend approval, run `skill-up run "$FRESH_TRIAL_DIR/evals/eval.yaml"` for each scheduled trial from the isolated evaluator. Preserve the actual request/response, native selection trace, model and client version, fixture evidence, session ID, time, tokens and cost. Confirm native plugin discovery and selection against a clean installation of the same shipped manifests on each client. Forced selection, a missing trace, incorrect effective settings, a timeout, a missing arm or a retry replacing an original attempt invalidates the run. Resolve any setup failure separately.
7. Shuffle outputs under independent random 256-bit IDs. The independent grader gets the anonymized task, private anchors and output only. Keep the mapping, client, arm, timing, traces, metadata and candidate version hidden. Audit blinding and adjudicate ambiguous cases before unblinding. The grader signs output-linked marks before receiving the mapping. Keep the native artifacts and signed plan in private audit storage. Public summaries require separate approval.

### Evidence contract

JSON digests are lowercase SHA-256 of exact file bytes. Git IDs are full commit or tree IDs. The plan contains the following fields.

- `binding` holds `repository` (owner/name), `base`, `candidate`, `tree`, `release`, `policy`. The candidate must contain base and have the same tree as GitHub's PR test merge.
- `skills` is the sorted inventory of skill IDs. `rubric` hashes the pinned policy's rubric.md. `harness` hashes the audited harness/toolchain lock. `settings` maps `codex` and `claude-code` to their frozen settings file digests.
- `cases` contains objects with unique `id`, `scope` (a skill ID or `all`), `split` (`representative` or `heldout`), `task` (private bundle digest) and `expected` (sorted exact skill IDs or an empty list).

At `<head>/` on the evidence branch store `runs.json`, `runs.sig`, `grades.json` and `grades.sig`. Both JSON files have `plan` equal to the signed plan's SHA-256. Each run in `rows` has `case`, `client`, `repeat` (1 or 2), `arm` (candidate/release/none), anonymous `id`, `output` hash, unique `transcript` hash, the native `installation` receipt (below), observed `selected` IDs, `elapsed_ms`, `tokens`, `cost_usd`. Each grade in `marks` has `id`, `output`, four boolean `checks` in rubric order and a boolean `critical`. Actual cost may be zero for verified included usage. Unknown cost remains incomplete.

**Native installation receipt.** The trusted evaluator must identify *all* skill discovery directories visible to that exact client session and freeze them read-only for its entire lifetime. Verify the client actually uses those mounts, with no fallback, ambient skills, or in-memory cache from an earlier session. If the evaluator cannot establish that, hold the trial. Once the unique native transcript is complete, before sandbox teardown, measure the same mounts from the trusted host. Use an explicitly inspected, existing empty directory for an empty control. Never substitute a staging directory, Git inventory, version label or personal plugin cache.

```sh
python3 -Es "$QUALITY_ROOT/observe_skills.py" --transcript "$NATIVE_TRANSCRIPT" "$NATIVE_SKILLS_DIR"
```

Pass additional native directories as further arguments. Save the complete JSON object as `installation` in that signed run row. Its transcript hash must match the row. Its `available` map covers every skill's relative filenames and Markdown bytes, including references. The gate derives the expected map from the bound Git contents and accepts only an exact match for the trial arm and scope. Every selected skill must be present. Previously signed rows without this measurement stay ineligible; start a fresh study under the approved policy. This check relies on the independent evaluator for truthful, complete, session-specific discovery.

Use the detached OpenSSH signing command separately in each role's trusted system. For example, `ssh-keygen -Y sign -f "$SIGNING_KEY" -n bstack-plan-v1 plan.json` produces `plan.json.sig`. Rename to `plan.sig`. Use namespaces `bstack-runs-v1` and `bstack-grades-v1` for the other files. The runner signs plan and runs. A different independent grader signs grades. File paths, public keys and exact output bytes matter.

**Decision rule.** Each candidate run must meet the request, be substantively correct, pass at least 3/4 anchors, select exactly the expected skills and have zero critical failures. For every matched case and repetition its score must equal or exceed both controls. In each client and scope, at least one representative and one held-out positive task must beat both controls by at least one point in **both** repetitions. Both controls use identical settings within the client. Efficiency is reported separately for every arm. This is a conservative release decision on the frozen tasks, not a population confidence estimate.

## Bootstrap and enforce

1. Inspect the feature diff and pin the independently approved policy **commit SHA**. A push to `codex/quality-gate` runs unprivileged contracts. The final job intentionally fails because qualifying evidence is skipped. This previews the jobs without granting merge or release authority.
2. Bootstrap only with explicit owner authorization for the exact control-plane diff, independent review and the original plugin and marketplace trees byte-identical to published `8313b9e`. Install the workflow definitions on default main and the separately protected `quality-controller` ref. Do not bump manifests, tag, claim a quality win or create a release for bootstrap. If that exceptional installation is not approved, leave main untouched. The first product candidate must satisfy every check.
3. Protect main and the controller before normal operation. Restrict changes to controller/evidence refs, prohibit force-push and deletion, protect plan tags from update/deletion, require PR review independent of the latest pusher, dismiss stale approvals, require strict up-to-date PRs, allow only squash merges, and exclude bypass, direct pushes and auto-merge. Disable merge queues for this protocol. Require both **Quality gate** from GitHub Actions and **bstack/independent-quality** from the dedicated App's integration ID. Never accept “any source” for the latter. Configure protections after the exact contexts exist on a non-releasing rehearsal, avoiding accidental main lockout.
4. Set non-secret repository variables `QUALITY_POLICY_SHA`, `QUALITY_EVALUATOR_PUBLIC_KEY`, `QUALITY_GRADER_PUBLIC_KEY`, `QUALITY_STATUS_BOT_ID` (numeric bot user ID). Install the status App only on this repository with commit statuses write, contents and pull requests read, webhooks disabled. Keep its key **entirely outside GitHub Actions** and away from PR/evaluation processes. An independent operator mints a short-lived installation token and runs `bash "$QUALITY_ROOT/status.sh" "$PR_NUMBER"` from a clean, immutable checkout of the approved policy, with `GH_TOKEN`, `GITHUB_REPOSITORY`, `POLICY_SHA`, `EXPECTED_HEAD`, `EVALUATOR_KEY` and `GRADER_KEY` set. A changed head needs a new run. A changed policy, revoked key, invalidated study or changed trust configuration requires invalidating outstanding statuses and requalifying under new heads before reopening merges.
5. Keep ordinary workflow tokens read-only. Configure the **bstack-release** environment to allow only the protected **quality-controller** branch, require an independent reviewer, prevent self-review and administrator bypass. Protect `v*` tags against changes and deletion. A separate creation rule allows only the release App to create them. Store only that App's private key in the restricted environment, expose `RELEASE_APP_ID` there, grant repository contents write and statuses read. Keep the status App, release App and evaluation identities distinct. Verify effective rules, including refusal of credential access from feature branches and refusal of spoofed statuses, before enabling releases.
6. A product PR increments all plugin versions together and includes `releases/vX.Y.Z.md` headed `# vX.Y.Z` with meaningful notes. After a qualified squash merge, dispatch **Approved release** explicitly on `quality-controller` with the merged PR number and current full main SHA. Review that exact tag, notes and destination. The job verifies the full tree, parent, prior publication, signatures, status issuer and current main. It creates a tag at the supplied SHA, then publishes the approved notes. Re-running reconciles an existing matching tag and release. Investigate mismatches or interrupted publication before retrying. Keep main at this commit through completion. Subsequent candidates block if the previous release stopped at tag creation.
