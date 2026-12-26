# 22. Stage 4 project · Onboard a new supplier

[简体中文](../../zh-CN/book/22-acceptance.md) · [Learning path](../../../README.md) · [Lab handbook](../../../examples/fulfillment/README.md#english)

Procurement adds a supplier. One box arrives at East. Customer C42 forbids split deliveries, so SO-1043/10 previously went to review with six qualifying units. Sales asks whether one more box is enough. Answer using your own copy of the data before opening the solutions.

## Brief

- The warehouse code is M-D. Product management confirms canonical SKU FILTER-D with F7 approval. One box contains three pieces and may be opened.
- At 09:58 East reports B15 with one box on hand, zero reserved, revision 1. It is quarantined.
- At 09:59 quality releases the lot by certification and increments the revision to 2. Everything else is unchanged. Both exports are fresh under the teaching clock.
- Preserve all orders, terms and site permissions. Record the result, reason and evidence at every step. Edit only the exercise copy. In production each owner would publish a new version.

```mermaid
flowchart LR
    a["New lot B15"] --> b["Unmapped product"]
    b --> c["Add catalog evidence"]
    c --> d["Matches but on hold"]
    d --> e["New release snapshot"]
    e --> f["Recompute and approve"]
    f --> g["Check balances and receipt"]
```

## Round 1 · Watch ingestion stop

~~~sh
python examples/fulfillment/supplier.py supplier-lab
python examples/fulfillment/run.py --data supplier-lab --line SO-1043/10 --draft
~~~

The [starter generator](../../../examples/fulfillment/supplier.py) creates a new directory with one more warehouse row. Expect the second command to fail. Record the code and lot. Explain why yesterday's product mapping is insufficient. If the directory exists, use a fresh name throughout.

## Round 2 · Change only the catalog

Open the exercise copy of `catalog.csv` and add one row using the header and brief. Update the catalog count in `manifest.json` too. Leave warehouse status untouched. Predict B15's match, release and counted quantity.

~~~sh
python examples/fulfillment/run.py --data supplier-lab --line SO-1043/10 --draft --out held-audit
~~~

<details>
<summary>Check the first two rounds</summary>

The first run should stop with `UNMAPPED_STOCK lot/EAST/B15`. Append `M-D,FILTER-D,F7,BOX,3` to the catalog and change its count to 4. B15 now has matched true but released false. It contributes zero. C42 still needs review. Inspect WMS record 6 and catalog record 4 in `held-audit/trace.json`. If the order already qualifies, check whether release was bypassed.

</details>

## Round 3 · Obtain new quality evidence

Keep the previous output. Change B15 in the exercise copy to CERTIFIED at revision 2. Set the manifest batch to `F-0601-0959` and as_of to `2026-06-01T09:59:00Z`. Compare both traces.

~~~sh
python examples/fulfillment/run.py --data supplier-lab --line SO-1043/10 --draft --simulate approve --out released-audit
python examples/fulfillment/test_lab.py Lab.test_supplier_rollout
~~~

The second command replays a reference solution in a temporary directory. It does not grade your directory. Compare your own output from the first command with the acceptance criteria below.

<details>
<summary>Expected numbers and a counterexample</summary>

Three East lots now qualify with 4 + 2 + 3 = 9 pieces. Demand is 8 and the shortage is zero. The complete delivery qualifies. Allocate 4, 2 and 2 respectively. After approval B15 has one piece left and the service has one receipt. Allocating nine would confuse supply with demand.

For an extra check change FILTER-D approval to F9 in a copy. Release remains, F7 evidence disappears, availability falls to six and C42 returns to review. A real catalog revision deserves a separate version.

</details>

## From the exercise to enterprise delivery

| Review area | Deliver now | Before production |
| --- | --- | --- |
| Business meaning | Line grain, units and the distinction between opening a box and splitting delivery | Obtain sign-off from product, warehouse and contract owners |
| Evidence | Both batches, counts, source IDs and the two proofs about B15 | Keep per-source cutoffs, versions and immutable extracts |
| Agent behavior | A contract-only request, a draft and an access denial | Enforce real row-level access and review logs and sensitive fields |
| Execution | Balances and receipts for approval, retry and conflict | Integrate transactional inventory and durable approvals |
| Release | Compare the existing customers before and after onboarding | Replay historical orders read-only and compare proposals by version |

If proposed quantities unexpectedly increase, suspend new automated drafts and retain inputs and receipts. Restore the last verified mapping, ontology, shapes and policy together. Recompute against trustworthy current data. Reverse any committed reservation through the inventory service. Rolling back an ontology file cannot undo a transaction.

**Final transfer exercise.** Suppose the new supplier requires full-box allocation. Can nine available pieces still fulfill eight without changing the proposal?

<details>
<summary>Check the boundary of your design</summary>

The existing 4, 2, 2 allocation would open B15. Try three from B11, two from B12 and one intact box of three from B15. That gives eight. Add an allocation increment per SKU and search for combinations respecting increments, balances and demand. Rounding just the last row can miss a feasible solution. The current implementation assumes boxes may be opened. This is a design change for a subsequent iteration.

</details>

---

[← Previous](21-approval.md) · [Review](coverage.md) · [Source guide](field-guide.md)
