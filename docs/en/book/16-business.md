# 16. One order, four sources of truth

[简体中文](../../zh-CN/book/16-business.md) · [Learning path](../../../README.md) · [Lab handbook](../../../examples/fulfillment/README.md#english)

At 10:00 on Monday, a maintenance crew calls its industrial parts distributor. Line 10 of SO-1042 requests eight F7 filters. Can the customer get some of them first? The warehouse reports 21 free units. Quality control says one lot is on hold. The account manager asks whether the contract permits a split delivery.

Your deliverable is an answer a sales representative can verify. Later you will play the inventory service and decide whether the proposal still holds at approval time. The case follows a common parts fulfillment workflow with synthetic records. Run commands from the repository root using the [Stage 3 Python environment](../../../README.md#try-the-lab).

## Start your own project

From GitHub choose **Code → Download ZIP** and extract it, or use an existing clone. Open a terminal in the directory containing both `requirements.txt` and `examples`. Follow the environment link above to install dependencies. Reactivate the virtual environment whenever you open another terminal.

~~~sh
python --version
python examples/fulfillment/workshop.py init stage4
~~~

Expect Python 3.12.x and a `READY` message. All your edits go in `stage4/`. Its `model.ttl` contains three prefixes. The warehouse sent `stock.csv` in an older format. The `data/` folder holds orders, terms, the catalog and a manifest. You will supply the missing warehouse table. Use a UTF-8 plain text editor. If you already started, resume your work. Initialization refuses to overwrite an existing folder.

| Chapter | Deliverable | How to check your understanding |
| --- | --- | --- |
| 16 | A business question with acceptance criteria | Predict which number changes with the customer |
| 17 | Your own OWL file | Explain a proof and why the converse does not follow |
| 18–19 | An adapter and row-level evidence | Break one row and predict which check stops it |
| 20–21 | Tool choices and a simulated receipt | Explain why the assistant can propose stock but cannot reserve it itself |
| 22 | Two supplier snapshots | Check both outcomes against your actual files |

ERP tracks what is owed on each order. CRM supplies customer terms such as permission to split a delivery. WMS tracks physical stock and reservations. The catalog gives each separately managed product a stock keeping unit (SKU). Two SKUs can meet one specification. **Splitting a delivery** lets a customer receive less now. **Opening a box** lets the warehouse pick individual pieces. Each permission comes from a different owner.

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

## Turn a request into an acceptance test

Create `stage4/brief.md`. Write five lines covering who asks and when, the smallest unit of work, required evidence, the last permitted action and conditions that stop the process. Refine “Do we have enough?” until two colleagues can independently reach the same answer.

<details>
<summary>Compare your scope with this brief</summary>

- At 10:00 UTC East sales asks about SO-1042/10, specification F7. Handle one order line at a time. Count pieces.
- Require orders, terms, catalog and stock from a common cutoff. Missing terms or expired data stop the answer. Retain a reason for each lot lacking release evidence.
- Return availability, proposed quantity, remaining demand, lots and sources. Even a full match authorizes only a proposal.
- Control A changes only the customer to one who forbids split delivery. Control B keeps the customer and places one eligible lot on hold. One tests terms, the other tests stock eligibility.
- Defer transfers, transit times and arrival promises. They require additional evidence and authority.

If your brief requests just one number, try explaining why it excludes West B11. Add scope and exclusion evidence where the brief falls short.

</details>

## Use a second customer to challenge the design

Use the reference ontology and exports to establish a baseline. Starting in Chapter 17 you will replace them with your own files. The first command prepares a local proposal. The second changes the customer to C42 under the same inventory conditions.

~~~sh
python examples/fulfillment/run.py --draft --lang en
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
