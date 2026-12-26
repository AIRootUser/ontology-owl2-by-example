# 16. One order, four sources of truth

[简体中文](../../zh-CN/book/16-business.md) · [Learning path](../../../README.md) · [Lab handbook](../../../examples/fulfillment/README.md#english)

At 10:00 on Monday, a maintenance crew calls its industrial parts distributor. Line 10 of SO-1042 requests eight F7 filters. Can the customer get some of them first? The warehouse reports 21 free units. Quality control says one lot is on hold. The account manager asks whether the contract permits a split delivery.

Your deliverable is an answer a sales representative can verify. Later you will play the inventory service and decide whether the proposal still holds at approval time. The case follows a common parts fulfillment workflow with synthetic records. Run commands from the repository root using the [Stage 3 Python environment](../../../README.md#try-the-lab).

## Work the shift on paper first

East has these four lots. On-hand and reserved quantities share a packaging unit within each row. The warehouse can open boxes and allocate individual pieces. Convert the free balance to pieces before deciding which lots qualify.

| Lot | On hand | Reserved | Packaging | Quality status | Approved specification |
| --- | ---: | ---: | --- | --- | --- |
| B11 | 7 | 3 | Each | Passed inspection | F7 |
| B12 | 2 | 1 | Two per box | Released by supplier certification | F7 |
| B13 | 9 | 0 | Each | Quarantined | F7 |
| B14 | 6 | 0 | Each | Passed inspection | F9 |

West also has a B11 with 30 free units. The desk serves East only and has no transfer authority. Customer C17 accepts split deliveries. Write down a proposed quantity, the amount left to arrange and whether you can claim shipment has happened.

<details>
<summary>Compare your shift note</summary>

B11 has four pieces free. B12 has one box, or two pieces. B13 lacks release evidence. B14 has approval for F9 and no evidence here of approval for F7. The warehouse total is 4 + 2 + 9 + 6 = 21. Six units qualify for this line.

A useful reply is “Based on the 09:55 UTC snapshot, East can propose six units now, four from B11 and two from B12. Two remain to be arranged. Nothing has been reserved. Recheck inventory at approval.” An arrival promise would also require picking, cutoff and carrier evidence outside this exercise.

</details>

## Assign ownership of each question

```mermaid
flowchart LR
    e["ERP order line"] --> q["Specification and quantity"]
    m["Product master"] --> c["Approved SKUs"]
    w["Warehouse and quality"] --> b["Released lots and free balances"]
    q --> d["Eligible units"]
    c --> d
    b --> d
    d --> p["Proposal"]
    r["CRM terms"] --> p
    p --> h["Approval and recheck"]
```

| Competency question | Business owner | Evidence to retain |
| --- | --- | --- |
| Which line is being discussed? | Order operations | Order and line IDs, warehouse, specification and requested units |
| Why do two SKUs both qualify? | Product management | Effective approvals for each SKU and the pack conversion |
| Can a physical lot be considered? | Warehouse and quality | Release evidence, on-hand and reserved quantities, revision |
| Can a shortage lead to a partial proposal? | Account management | The customer on the order and applicable terms |
| When did execution succeed? | Inventory service | Committed reservation and corresponding receipt |

Let the system responsible for a fact change it. A sales note saying “probably accepts a split” cannot change the CRM term. Route a discrepancy to the contract owner and preserve both sources. Import order should never settle that disagreement.

## Use a second customer to challenge the design

The first command prepares a local proposal. The second changes the customer to C42 under the same inventory conditions.

~~~sh
python examples/fulfillment/run.py --draft
python examples/fulfillment/run.py --line SO-1043/10 --draft --lang en
~~~

C42 requires a complete delivery. Both lines are short by two. The first proposes six with two left to arrange. The second proposes zero with all eight left and goes to review. Three measures now have distinct meanings.

- **Available** depends on the site, specification, release evidence and snapshot.
- **Shortfall** is requested minus available, floored at zero.
- **Remaining** is requested minus proposed, so contract terms matter.

**Stage deliverables.** The next six chapters produce a vocabulary and axioms, four mappings, data checks, a traceable query, agent tool traces and a reservation receipt. For each change, identify which business answer could move.

**Exercise.** A product owner asks for automatic shipment whenever there is enough stock. What is missing from the acceptance criteria?

<details>
<summary>One way to decompose it</summary>

Define the line, site, snapshot, quarantine treatment and substitution rules behind “enough.” Separate computing availability, drafting, approving a reservation and shipping. Even eight qualifying units would only produce a proposal here. Add a failure case where another order claims one of the eight before approval.

</details>

---

[← Previous](15-north-site.md) · [Next →](17-design.md)
