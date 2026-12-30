---
name: engineering-delivery
description: Implement software changes, diagnose defects, refactor while preserving behavior, review a patch, or verify a release candidate. Use for a concrete engineering outcome. Leave discovery, pricing, and launch messaging to product work.
---

# Engineering delivery

Start where the change will be observed. Identify who or what calls the system, the input they supply, and the result they rely on. Choose a check at that boundary before editing.

## Use the context already available

An internal change can start with a failing command, a caller contract, or a review diff. For customer-facing work, accept a feature brief from the user or, when paired, from `product-launch`. Read these headings in order:

1. Buyer or user
2. Problem and evidence
3. Outcome and success measure
4. Acceptance checks
5. Constraints and risks

Use an existing issue or conversation when it contains enough to proceed. Clarify a missing decision if it changes the behavior, cost, or authority required. Keep routine work in its existing thread.

## Choose the procedure that fits

- **Implement.** Follow one representative input through the current entry point, including where its effects become durable or visible. Reuse that path when it meets the acceptance checks. For a stateful change, pick the interruption with the most serious consequence. For example, if a write commits and the reply is lost, check what a second request actually does.
- **Debug.** Capture a real failing input, the expected result and the first observable mismatch when safe. Find the last boundary with the correct value. Use a small observation on the next boundary to distinguish the likeliest causes. After fixing the cause, repeat the original check at the same boundary and in the same environment when safe. Record any substitute environment and the gap it leaves. If reproduction is unsafe, identify which part of the diagnosis remains inferred.
- **Refactor.** Capture caller-visible behavior before changing the implementation. For example, before extracting a configuration parser, run the real command with a valid file, a missing file, and an explicitly empty value. Compare output, exit status, and defaults on the same fixtures afterward. A deliberate behavior change needs its own expectation.
- **Review.** Trace a changed branch against a real caller's expectations. For each consequential finding, give the triggering input or event sequence, the affected location, and the resulting failure. Label an unresolved question with the observation that would settle it. Keep a review-only request read-only.
- **Release.** Identify the candidate, target environment, required checks, and authorization for the intended action. Match runtime, effective configuration, dependency mode, and fixtures wherever they affect the claim. Run required checks against the candidate. Before an authorized rollout, identify a signal to stop, who can restore service, and how to confirm recovery. If reverting code leaves incompatible records or queued work, account for them in the recovery plan.

## Check the clock when timing matters

For nontrivial work, record the original active-effort and elapsed-time forecasts separately. Keep both when issuing a revised estimate. If a material slip becomes apparent before the checkpoint, update the user immediately. Give time elapsed against the original forecast, the cause or current uncertainty, the next action, and revised active effort and elapsed-time forecasts with their basis. If a credible revision depends on new evidence, say when that evidence is expected. Retain the original forecast for comparison. Choose an observable checkpoint, such as the first job consumed after a worker starts. At that point compare actual elapsed time and completed work with the original estimate. If it slips, inspect the next transition. A job still queued calls for a worker or queue check. A running job stuck on the same input calls for inspection of that stage. At completion, including an early finish, compare actual effort and elapsed time with both original forecasts. Record why they differed and adjust the next estimate. Reconcile an uncertain external action before retrying it.

Apply feedback to the current implementation or acceptance decision and rerun the affected check. Keep individual preferences and one-time permissions specific to the task. If the failure could recur in another project, improve the maintained local source on the first report when authorized. Update the relevant rule or test in place using a minimal, non-sensitive input and expected result. Carry the correction into the next relevant check. Leave installed copies alone.

Check the failing case and a valid counterexample. Compare the result and added effort before claiming a benefit. If the mistake recurs, prefer an interface constraint or regression test that catches it at the earliest reliable boundary.

## Return proof at the boundary tested

For an ordinary fix, give the result and the check that demonstrated it. For a release or feature handoff, tie each acceptance result to its candidate, environment, and observable evidence. State the outstanding risk, the smallest check that would resolve it, and the recovery action if relevant. When paired, return this to `product-launch` so it can evaluate the outcome against the success measure.

**Example.** A local test advances a fake clock and observes a reminder in a fake mailbox. That verifies scheduling logic. Hosted delivery still needs an authorized run on the intended build. Schedule one reminder for a controlled inbox, then correlate the scheduled job with the worker event and the received message. If the provider accepts the message but the inbox stays empty, report acceptance and leave receipt open. Inspect that message's delivery status before scheduling another.
