# Launch card · weekly reorder list

**Fictional filled example. All observations and amounts below are invented.**

**Decision** hold · **Owner** Rae · **As of** 8 May · **Next check** 9 May before the supplier cutoff  
**Sale type** subscription

### Offer

A shopkeeper counts empty shelves every Thursday. Through a retailer group that allows pilot invitations, Rae offered a reorder list from an item-count sheet for $12 USD per shop per month. One shopkeeper supplied a sample and reserved a pilot at that price. The first demand check will be payment followed by use before the supplier cutoff.

Assume $1 billing, $1 processing and $2 support per shop-month. Contribution is $8. Five active shops cover $40 monthly fixed costs before acquisition. At $16 acquisition cost, recovering that spend takes two paid months. Actual costs and retention remain open.

### Delivery

Group invite → recurring hosted checkout → account-bound upload → reorder list. With 3 units in stock against a target of 10, the useful answer is 7. The authorized pilot uses synthetic stock counts. The account supports hosted billing management. Live seller eligibility, data retention terms and release approval remain open.

**Paid but undelivered** · Check paid invoices against usable access every minute. At minute three, alert Rae in the support inbox. If Rae has not acknowledged by minute four, page Lee immediately. If access is still missing at minute five, Lee takes over even if Rae acknowledged. That leaves five minutes for restoration before the ten-minute promise. Rehearse both handoffs and time the recovery.

**First real order** · Once eligible and approved, invite one pilot shop. Rae will match its $12 USD monthly invoice to the correct account and verify a usable list within the promised ten minutes. Keep wider invitations on hold. Pause new sales on a mismatch, unauthorized access or missed deadline.

### Evidence

| Check | Fictional result on 8 May, release B |
|---|---|
| Local substitute | Synthetic sheet calculated 7. |
| Provider sandbox | Initial invoice paid. Renewal failure, billing recovery, cancellation at period end and refund checks remain open. |
| Deployed route | In sandbox mode the paid shop saw 7. Closing checkout and reopening the same account lost access. In a separate sandbox order, interrupting initial delivery triggered Rae’s overdue alert. Recovery failed. Verify restoration, shop isolation and access during a sales pause on the corrected release. |
| Provider notifications | Open. Verify unauthenticated, altered and incorrectly signed sandbox events leave the invoice unpaid in the app, with no access or list. Confirm a valid paid invoice against the provider and deliver its event twice. Expect one paid record and one access grant. |
| Access checks | Open on the corrected release. Verify unauthorized, unpaid, failed, pending, client-only success and wrong-shop cases receive neither access nor a list. Then confirm the rightful paid shop can retrieve its list. |
| Stateful rollback | Open. Restore a representative backup in isolation, run the previous release and reconcile later paid and reversed invoices through the cutoff. Verify each shop’s access and saved list against its own records, with no duplicate fulfillment. |
| Production configuration | Open. Check live merchant eligibility, monthly plan and currency, payment completion, return address, event delivery and shop-bound storage against the tested setup. Record intended live differences before inviting the pilot shop. |
| Live fulfillment monitor | Open. The sandbox alert reached Rae. On the approved production route, verify reads from live invoices and account access records. Send an authorized synthetic overdue alert through the same rule. Verify Rae receives the minute-three alert and acknowledges by minute four. Exercise the backup route with synthetic references and verify Lee takes over by minute five, without billing or contacting a shop. |
| Controlled live | No live action authorized. |
| External paid use | No genuine purchase observed. Wider invitations stay on hold until the live monitor matches the first genuine invoice to usable access within ten minutes and Rae confirms the shop’s list. |
| Business result | $0 customer receipts. Check second-list use at the next cutoff after first paid use, then actual renewal on its due date. |

**Independent check** · Lee reproduced the access loss on release B and recorded it as a release blocker.  
**Time** · Original forecast 35 minutes of effort and 40 elapsed to a recovery verdict. Actual effort was 47 minutes including 9 of rework, plus 3 minutes of provider wait, for 50 elapsed. Reproducing the lost session took longer than expected. Allow a separate recovery rehearsal in the next estimate.  
**Resume here** · Rae will restore the original paid account on a corrected release and have Lee verify it. Hold invitations until remaining release gates and approvals are complete.

### Decision history

- 7 May · Build a sandbox pilot after a buyer supplied a sample and reserved a priced trial.
- 8 May · Hold after the deployed recovery check failed. The sandbox invoice remains evidence only for its original release and mode.
