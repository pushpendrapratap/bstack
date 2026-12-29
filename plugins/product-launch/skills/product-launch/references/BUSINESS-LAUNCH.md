# From an idea to a paying customer

**Can one reachable buyer pay the stated price and finish the job they bought?** Give one person responsibility from the first invitation through delivery and support. Keep a single [launch card](LAUNCH-CARD.md) as the place to resume work.

> **Find the buyer** → Can they describe the last time this hurt?  
> ↓ **Make an offer** → Will they take a concrete step at this price?  
> ↓ **Try the route** → Can this seller deliver it with the accounts available?  
> ↓ **Follow one purchase** → Can an outside buyer pay, use it and recover access?  
> ↓ **Check the outcome** → Did the sale leave a margin? For subscriptions, did the buyer return and renew?

## The first working hour

Use these minutes as a planning example when a buyer, approved accounts and a small deliverable are within reach. At each checkpoint, save the evidence or change the next action. A buyer reply, merchant approval or renewal may arrive days later. One person can use the same timebox with a text editor, browser and provider dashboard.

| Minutes | Leave with |
|---|---|
| 0–10 | A buyer, recent workaround, priced offer and one reachable channel. If the buyer is a guess, prepare the smallest authorized demand check. |
| 10–20 | A direct feasibility check on the intended account and host. Use existing review permissions to get an independent check of the proposed journey, biggest assumption and pass criteria while the owner checks access. If delivery or account activation is out of reach, narrow the offer or record the dependency now. |
| 20–40 | A checkout on the intended host in the permitted mode, connected to one useful result. If time is going into local components while the destination stays untested, stop and try the native route. |
| 40–50 | One purchase traced through use, plus a failed payment and a paid recovery on the candidate where permitted. Record mode and remaining release checks. |
| 50–60 | A decision to invite the first buyer, revise the offer or hold. Record the first missing proof, owner and trigger. Spend remaining time on the earliest open gate. |

Estimate elapsed time from prior actual durations or a small probe. Add dependent steps, take the longest of parallel branches, and allow time for review and recovery. Track useful work, rework and its false assumption, human wait and provider wait separately. Report total active minutes across people and agents and elapsed time once. Reforecast when the critical dependency changes.

## Choose an offer worth testing

1. **Find a buying occasion.** Among candidate ideas, prefer a buyer you can reach who recently spent time or money on the problem. Ask what triggered the last occurrence, how they handled it, what it cost and who can approve a purchase. If the answer is speculative, get an example before writing software. [First-user recruitment](https://paulgraham.com/ds.html)
2. **Give the buyer a choice.** Write one invitation naming the outcome, delivery time, price, currency and whether the charge repeats. Use a channel where the buyer already seeks help. Record the action they actually took at that price, such as scheduling a priced pilot, declining with a reason, or paying. Only a completed purchase establishes a sale. Agree in advance what response, by when, warrants another attempt.
3. **Price the work behind delivery.** From price excluding collected tax, subtract variable payment fees, delivery, expected refunds and support time. Divide monthly fixed costs by positive contribution per order for one-time sales, or per subscriber-month for subscriptions. Round up to find the required monthly orders or active subscribers. Compare acquisition cost with contribution over a credible paid lifetime. If support or acquisition consumes the margin, change the offer, price or channel before scaling. [Break-even calculation](https://www.sba.gov/counseling/plan-your-business/)

## Prove the route before custom work

- **Seller and promise.** Check who may sell and receive payouts, product and region eligibility, currency, account activation and actual fees. For the seller and buyer locations, use applicable authorities and provider terms to verify tax/invoicing, refunds and privacy obligations. For subscriptions, also verify recurring consent and cancellation terms. Show the customer the actual terms and a working support contact. Narrow the market or hold sales wherever eligibility is unresolved.
- **Try the hosted option first.** From a fresh customer browser, follow the intended HTTPS address to checkout. Verify domain control or use an approved provider address. Check the plan, deployment rights, secure credential binding, customer sign-in, protected storage and delivery on that account. Use synthetic data. Record the first missing capability. Keep native checkout, billing management and receipts if they work. Build only the missing customer action, or offer a clearly described manual pilot if it fits the promise and margin. [Hosted payment links](https://docs.stripe.com/payment-links) · [Customer billing portal](https://docs.stripe.com/customer-management)
- **Give each dependency an owner.** Parallelize buyer research, platform checks and critique when authorized and independent. One operator owns each deployment or payment. Bundle outstanding decisions with exact content, destination, cost cap, exposure and rollback. Reuse existing approvals within scope. Check public solutions with generic search terms, verify the provider's current contract, then try the cheapest permitted direct check before declaring a blocker.

On confirmed payment, fulfill once and issue a receipt. Set a maximum payment-to-delivery window consistent with the promise. Compare confirmed provider payments with completed deliveries on a continuing schedule short enough to catch late orders. Use a native exception alert or assign a timed manual check for a small pilot. Name who receives an overdue alert, when they must respond and who takes over if they miss it. Before opening sales, interrupt a sandbox delivery and verify the alert reaches that owner, who restores the original order and closes the exception.

## Decide whether to open sales

**Freeze the candidate.** Record the serving version, checkout settings, destination and mode. From a fresh phone and desktop session, follow the advertised entry to the first useful action. Tie the result to the provider-confirmed payment, buyer, amount, currency and item or plan on that same order.

**Run the denial checks.** In an authorized test environment, use separate cases for an unauthorized visitor, an unpaid order, a failed or still-pending payment, a client reporting success without provider confirmation, and a second buyer requesting the first buyer’s purchase. Each must deliver nothing and create no paid access. Retest the rightful paid buyer as a positive control.

**Verify payment notifications separately.** If the checkout consumes provider notifications, use the provider’s sandbox to check unauthenticated, altered and incorrectly signed events. Each must leave the order unpaid and grant no access or delivery. Verify authenticity before trusting the event. For the valid counterpart, confirm the payment against the provider’s authoritative record where required. Process the valid event twice and verify one paid order, one access grant and one fulfillment. [Provider guidance on webhook verification](https://docs.stripe.com/events/manage-webhook-endpoints)

| Sale type | What the buyer must be able to do |
|---|---|
| **One-time** | Receive the exact item or service once per paid order, open or use it, and recover interrupted delivery without repurchase. Exercise duplicates, delay, refund and dispute handling. Verify the promised refund and any resulting access change without promising to recall a file already downloaded. |
| **Subscription** | Get initial access, renew, handle a failed renewal and restore billing, then cancel at the promised time. Verify access after cancellation, refund or dispute against the terms. Exercise delayed and duplicate events. [Subscription testing](https://docs.stripe.com/billing/testing) |

**Rehearse rollback.** Pause new sales while existing buyers retain delivery, support and refund access, plus subscription management where applicable. Keep reconciliation running. Protect retained records with the agreed access, retention and deletion controls.

For releases that store or migrate purchase or customer state, restore a representative backup in an isolated environment and run the previous release against it. Include a payment and a reversal after the backup. Reconcile restored records with authoritative payment and delivery history through the rollback cutoff. Verify each affected buyer’s access, detect missing or duplicate fulfillment and establish who resolves mismatches before reopening.

**Compare the effective live configuration.** On the intended production release, verify the merchant account and live mode, price and currency, payment completion settings, customer entry and return addresses, event delivery if used, and the fulfillment target and access controls. Match their behavior to the tested setup. Record intended mode-specific differences with redacted evidence. Hold if a consequential difference is unexplained.

**Check the live fulfillment monitor.** Verify its running configuration and a successful read from the actual live merchant payment source and production delivery records. Through the same production overdue rule and notification route, run an authorized, labeled test alert using a synthetic reference. Keep it out of billing, fulfillment and customer messaging. Record the trigger time and the named on-duty owner’s receipt and acknowledgment within the promised window. This proves alert routing and timing. Matching a genuine payment to its delivery remains open until a real order arrives.

**Limit the first live exposure.** A fresh reviewer checks the frozen release against these gates. Resolve reproducible failures, missing required proofs and breached controls, then rerun affected checks and required sign-off. Use approved scope for the live action and audience. Follow provider rules on controlled tests. [Payment testing terms](https://docs.stripe.com/testing)

For the first genuine order, name the operator and delivery deadline before inviting that buyer. Hold wider invitations until the live monitor itself matches that provider payment to one correct fulfillment within the promised window and the operator verifies the match and the buyer’s first use. A manual match alone leaves the monitor unverified. On a missing monitor match, wrong amount, missing or duplicate delivery, unauthorized access or overdue confirmation, pause new sales, protect existing buyers, reconcile the original order and resolve the discrepancy before resuming.

Keep separate records for local doubles, provider sandbox, deployed customer path, permitted controlled live activity and an independent buyer's genuine purchase. Each record names date, version, mode, journey, observed outcome and a redacted evidence reference. For a substitute, state the real contract, difference, residual risk and next direct check. If live testing is prohibited, record that limit and seek the applicable release decision for a genuine first sale. A required gate still needs its designated evidence.

**Stop a loop when the next action cannot change the decision.** After a repeated symptom, suspend retries and isolate the shared assumption. If a payment response is lost, inspect the original transaction before acting. If the next transition belongs to a person or provider, record who, expected signal, check time and what to do if it never arrives. Resume from the card. Check existing review permissions against the frozen brief, reviewer, destination and cost. Send within that authority. Request approval only for uncovered scope. Record reviewer, scope, finding and disposition. A design verdict applies to the design.

## Invite, observe, decide

Once the release and invitation are approved, send the specific offer through the chosen channel. Count invitations or qualified visits → checkout starts → genuine payments → first useful actions. Track delivery time, support and refunds for every sale. For subscriptions, follow repeat use and paid renewals. Use minimal, non-identifying event references. Keep buyer cohorts and observation windows consistent. Reconcile collected amounts, refunds, fees, taxes and payouts separately against provider records.

If people never arrive, check distribution. If they reach the offer and decline, ask what they chose instead. If they pay and stall, restore service and fix the first failed step. If subscribers use it once and cancel, ask what changed before adding features. At the agreed decision date, keep the offer, test one change with a new prediction, pivot to a better-supported buyer or stop.

## Worked examples

- [One-time sale · market-stall sign kit](examples/sign-kit.md) follows a buyer from an event organizer’s invitation to printing a sign. See how an order missed by delivery reaches the support owner.
- [Subscription · weekly reorder list](examples/reorder-list.md) follows a shop from a priced pilot to an incorrect recovery result. See why a paid sandbox invoice leaves the release on hold.
