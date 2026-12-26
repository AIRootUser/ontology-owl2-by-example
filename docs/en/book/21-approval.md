# 21. From a proposal to a stock reservation

[简体中文](../../zh-CN/book/21-approval.md) · [Learning path](../../../README.md) · [Lab handbook](../../../examples/fulfillment/README.md#english)

Use the [Chapter 18 baseline](18-integration.md). Each simulation creates a fresh draft. No Ollama service or saved trace is required.

The 09:55 snapshot supports six pieces. At 10:00 sales prepares a draft. At 10:01 another order claims one piece from B12. At 10:02 a supervisor approves the original proposal. The arithmetic on the snapshot still works. Repeating inference over the same data cannot discover the intervening reservation.

## Separate three moments

1. **Proposal.** The agent drafts four units from B11 at revision 31 and two from B12 at revision 18. No inventory changes.
2. **Approval.** A reviewer checks the customer, terms, quantity and scope. Edits should produce a new proposal. A command flag simulates approval here. There is no authenticated approver.
3. **Execution.** The inventory service checks current balances and revisions, commits all lines together and returns a reservation receipt. Shipment requires a separate dispatch process.

```mermaid
sequenceDiagram
    participant A as Assistant
    participant H as Supervisor
    participant I as Inventory service
    A->>H: Four from B11 and two from B12
    Note over I: Another order claims one B12 unit at revision 19
    H->>I: Approve original proposal
    I->>I: B11 update succeeds inside transaction
    I->>I: B12 revision differs, roll back attempt
    I-->>H: STALE_DRAFT, refresh data
```

## Run three simulations and predict the last two columns

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --draft --simulate approve --out stage4/approve --lang en
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --draft --simulate retry --out stage4/retry --lang en
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --draft --simulate race --out stage4/race --lang en
~~~

Each invocation starts an independent in-memory SQLite database. It contains the two eligible balances expressed in pieces. The database disappears on exit. The second invocation performs its retry within that one process.

| Simulation | Events | Final free units B11 / B12 | Receipts |
| --- | --- | --- | ---: |
| Approval | RESERVED | 0 / 0 | 1 |
| Same request twice | RESERVED, ALREADY_RESERVED | 0 / 0 | 1 |
| Competing reservation before approval | STALE_DRAFT | 4 / 1 | 0 |

Why does the race leave 4 / 1 instead of 4 / 2? The other order committed independently. Rolling back this attempt restores four on B11 and preserves the competing reservation on B12. This is also why the conflict happens on the second lot. Failure on the first lot cannot reveal a partial update left behind.

## Reconcile each change before seeking approval again

Open `stage4/race/trace.json`. `lots` is the evidence at proposal time, `draft` is the request and `simulation.free` is the balance after execution. The table reconstructs revisions in parentheses from the [simulation SQL](../../../examples/fulfillment/ledger.py). The final JSON reports balances, events and receipt count.

| Moment | B11 pieces (revision) | B12 pieces (revision) | Can both approved lines commit? |
| --- | --- | --- | --- |
| Draft prepared | 4 (31) | 2 (18) | Both currently qualify |
| Competing order commits | 4 (31) | 1 (19) | B12 has changed |
| Our transaction just updated B11 | 0 (32) | 1 (19) | B11 is still uncommitted |
| B12 fails and our transaction rolls back | 4 (31) | 1 (19) | No receipt for this attempt |

Compare `stage4/retry/trace.json`. Two events produced one receipt. Track event count and committed operations separately. For `STALE_DRAFT` record the line and revisions, refresh and seek approval again. When a timeout leaves the outcome unknown, look up the original request ID first. A new request could reserve twice.

**A subtle unit problem.** B12 arrives in boxes while the transaction counts pieces. After the race, one loose piece remains. A whole-number box field can no longer represent the balance. Ask the WMS for balances in the smallest allocatable unit, or track sealed boxes and loose pieces explicitly. Rounding up to a box promises one extra piece.

## Read the SQL that decides the outcome

Open the [reservation service](../../../examples/fulfillment/ledger.py). The host binds the placeholders to units requested, lot ID, expected revision and units requested again.

~~~sql
UPDATE stock SET free=free-?, version=version+1
WHERE lot=? AND version=? AND free>=?
~~~

The update checks lot, revision and sufficient free units together. If it affects zero rows the service raises an error, reversing earlier changes in the transaction. Even if the balance happens to recover, a changed revision requires review. We start a write transaction with [SQLite](https://www.sqlite.org/lang_transaction.html) `BEGIN IMMEDIATE` and simulate a stale draft using a previously committed competing change.

**What if the network drops after success?** Inventory may have committed without sales receiving the response. The exercise combines batch and order line as an operation key and saves the allocation payload with a receipt. A retry with the same key and content returns the previous outcome. Different content under the same key is rejected. Check receipts before revisions because a successful first attempt already changed the revisions.

## Moving to a real inventory service

- Issue server-side operation IDs bound to the tenant, order line, approved content and actor. Several valid operations may occur for one line in one batch. The simplified key cannot represent that. Persist receipts across restarts.
- Recheck outstanding demand, terms, release status and validity. This simulation checks inventory revisions and quantities. A canceled contract or recall must also invalidate an old proposal.
- Get atomic reservation from the system that owns stock. An application transaction cannot encompass an independent remote WMS by itself. Agree on deduplication, status lookup, timeout reconciliation and responsibility for releasing stock.

**Exercise.** Five units remain after the race. Can the service silently reduce the approved six to five and execute?

<details>
<summary>Answer and acceptance criteria</summary>

Approval covered a specific quantity, allocation and revisions. Refresh the snapshot, re-evaluate the terms and propose five. If the business allows a range, record the authorized bounds and expiration explicitly. To test stale execution, inspect both balances and the receipt table. An error message alone is incomplete evidence.

</details>

---

[← Previous](20-agent.md) · [Next →](22-acceptance.md)
