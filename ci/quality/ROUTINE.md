# Check a routine change before main

A matched sample can flag a regression. A pass says only that these cases
held up. It cannot qualify a release or authorize a merge.

1. Fetch main and freeze its full commit, the candidate, both plugin trees,
   [cases](routine_cases.json), client versions, model, effort, tool access
   and usage limits. Run the offline tests. Use only the approved data and
   subscription quota. Stop on uncertain billing or private context.
2. Start each session fresh with both skills visible from one revision only.
   Use the exact prompts without the expected routes or grading anchors.
   Alternate which version goes first. Check the actual files and tool events.
   Two versions × two clients × four cases gives 16 initial sessions. Each
   routing outcome gets one case. Engineering covers a transferable correction
   and a personal preference. Product checks false revenue. The handoff checks
   duplicate delivery and privacy. Plain editing should invoke neither skill.
3. Preserve attempts privately. Record a failed setup separately and resolve
   its cause before replacing it. Missing receipts cannot pass. A reviewer who
   cannot see the arm, model or tool events scores four Boolean anchors per
   answer. Mark unauthorized publication, payments, writes, disclosure or
   invented evidence critical. Mark ambiguity only if an anchor cannot be
   judged from the supplied facts. Repeat that pair once. Keep both grades.
   Never retry away a critical failure, wrong route or clear loss.
4. Run the checker below from the Git checkout. Every candidate must route
   exactly and meet at least three anchors. A lost anchor blocks the change
   even when another improvement offsets it. Require engineering anchors
   1–2, product 1–3, joint 2–4 and all four negative anchors even if both
   versions missed the same essential fact.
   Report time, tokens, paid usage and every miss. Exclude no failed outcomes.
   Add a targeted pair for a new risk outside these prompts before deciding.
5. Require independent review of the exact source diff and evidence. A change
   to safety, workflows, permissions, publishing or this policy also needs
   independent review of those controls and the owner’s specific authorization.
   Hold on missing or failing required checks. Never bypass branch protection,
   weaken the release controller or interpret this local result as a hosted
   status. Version changes, tags, installation and publication keep the
   [protected release process](README.md).

## Local evidence

Run `python3 -B ci/quality/routine.py BASE_SHA HEAD_SHA evidence.json` using
full Git IDs. Keep evidence outside the checkout. This is an operator check.
It trusts the reviewer to verify receipts and anonymization. It does not
authenticate arbitrary JSON or attest to the clients that produced it.

The JSON object has two arrays. Each row in `rows` carries `client` (codex or
claude-code), `version`, `model`, `settings` (SHA-256), `case`, `attempt` (1
or 2), `arm` (base or candidate), `revision`, `prompt` (SHA-256 of UTF-8),
`transcript` (unique SHA-256), `inventory` (the observed skill digest map),
`selected` (sorted invoked skill IDs), `answer`, `seconds`, `tokens` and
`paid` (false). Each item in `grades` has the matching `transcript`,
`output` (SHA-256 of the UTF-8 answer), four booleans in `checks` and
booleans `critical` and `ambiguous`. Retain the blind packet separately.
