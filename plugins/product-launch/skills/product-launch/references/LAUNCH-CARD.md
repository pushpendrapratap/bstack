# Launch card · [idea]

**Decision** [test demand / build / invite / hold / pivot / stop]  
**Owner** [one person] · **As of** [date] · **Next check** [date or trigger and fallback date]  
**Sale type** [one-time / subscription]

### Offer

- **Buyer and trigger** [who pays, recent workaround and cost]
- **Promise and price** [useful result, timing, currency, once or interval]
- **Distribution and demand** [first buyer/channel, observed action at this price]
- **Economics** [price less variable costs, fixed costs, acquisition, break-even]
- **Decision rule** [biggest guess, cheapest check, result and window that would change the decision]

### Delivery

- **Route** [entry → payment → first useful action] · **Feasibility** [verified host/account, native tools, missing step]
- **Terms and controls** [region, data, refund, support, recovery, pause new sales; for subscriptions add recurring consent, billing management and cancellation]
- **Paid but undelivered** [owner, overdue window, reconciliation cadence, alert destination, response deadline, backup]
- **First real order** [operator, limited audience, delivery deadline, first useful action, pause trigger]
- **Authority** [approved scope/destination, mode and cap, decision still needed]

### Evidence

Date each result. Include version/configuration, mode and a private reference. For substitutes, record the gap and next direct check.

| Check | Observed result or open question |
|---|---|
| Local substitute | [result] |
| Provider sandbox | [sale-type checks, denied unauthorized/unpaid/failed/pending/client-only success/cross-buyer cases, positive control] |
| Provider notifications, if used | [unauthenticated, altered and incorrectly signed events leave order unpaid with no access/delivery; valid confirmed event processed twice, one fulfillment] |
| Deployed route and recovery | [same purchase, serving version, alert receipt and original-order recovery] |
| Rollback | [paid access during pause, stateful restore and payment/reversal reconciliation if applicable] |
| Production configuration | [effective settings compared, intended differences and unresolved gaps] |
| Live fulfillment monitor | [actual live payment and delivery sources read; safe test through overdue rule, on-duty owner and receipt time; genuine match still open] |
| Controlled live | [permitted result or limitation] |
| External paid use | [first real order, channel, monitor’s genuine payment-to-delivery match and elapsed time, first use, expand or pause] |
| Business result | [receipts, costs, refunds; subscriptions also track repeat use and renewal] |

**Independent check** [scope, reviewer, blockers, disposition]  
**Time** [original effort / elapsed forecast, checkpoint, revised forecast if any, actual effort / elapsed, reason and next adjustment]  
**Correction, if any** [decision changed, next check, prevention if repeated]  
**Resume here** [owner, one action, evidence, stop condition]

### Decision history

- [Date · decision · reason · affected evidence to recheck]
