# 22. Stage 4 project · Onboard a new supplier

[简体中文](../../zh-CN/book/22-acceptance.md) · [Learning path](../../../README.md) · [Lab handbook](../../../examples/fulfillment/README.md#english)

Starting with the assignment? Follow the [handbook](../../../examples/fulfillment/README.md#english) through the three checkpoints in Chapters 16–18.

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

## Submit a change assessment first

Extend `stage4/brief.md` before coding. Which of supplier, product, lot and certificate needs a separate identity for this decision? What change would require an OWL edit? Draw a path from the new lot to F7 on your Chapter 17 diagram.

<details>
<summary>Review the case for adding a class</summary>

The new individuals are FILTER-D and EAST/B15. Existing product links, pack size and release rules answer this question. The supplier's name plays no role yet. Now suppose only a current, unrevoked certificate from an approved issuer counts. Give the certificate its own ID, issuer, covered lot, validity interval and revocation history. A service must evaluate evidence at the decision time before asserting effective release. A plain `CERTIFIED` code loses the expired-certificate counterexample.

</details>

Make sure `stage4/model.ttl` and `stage4/data/wms.csv` are ready. Get `PASS model` and `PASS mapping` with the Chapter 17 and 18 checks. Keep the baseline and two independent versions of the change so you can replay each decision.

## Round 1 · Watch ingestion stop

~~~sh
python examples/fulfillment/supplier.py stage4/held --data stage4/data
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/held --line SO-1043/10 --draft --lang en
~~~

The [starter generator](../../../examples/fulfillment/supplier.py) creates a new directory with one more warehouse row. Expect the second command to fail. Record the code and lot. Explain why yesterday's product mapping is insufficient. If `stage4/held` exists, resume where you left off. To restart everything, initialize another folder in Chapter 16 and replace `stage4` throughout.

## Round 2 · Change only the catalog

Open `stage4/held/catalog.csv` and add one row using the header and brief. Update `rows.catalog` in `stage4/held/manifest.json` too. Leave warehouse status untouched. Predict B15's match, release and counted quantity.

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/held --line SO-1043/10 --draft --out stage4/held-audit --lang en
~~~

<details>
<summary>Check the first two rounds</summary>

The first run should stop with `UNMAPPED_STOCK lot/EAST/B15`. Append `M-D,FILTER-D,F7,BOX,3` to the catalog and change its count to 4. B15 now has matched true but released false. It contributes zero. C42 still needs review. Inspect WMS record 6 and catalog record 4 in `stage4/held-audit/trace.json`. If the order already qualifies, check whether release was bypassed.

</details>

## Round 3 · Obtain new quality evidence

Copy the snapshot containing your completed mapping. Run this command once with a new destination.

~~~sh
python -c "import shutil; shutil.copytree('stage4/held', 'stage4/released')"
~~~

Edit just two files under `stage4/released/`. Replace the last line of `wms.csv` with `EAST,B15,M-D,CERTIFIED,1,0,2`. In `manifest.json` set `batch` to `F-0601-0959` and `as_of` to `2026-06-01T09:59:00Z`. Keep the counts. Confirm that `stage4/held/wms.csv` still says HOLD.

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/released --line SO-1043/10 --draft --simulate approve --out stage4/released-audit --lang en
python examples/fulfillment/workshop.py grade stage4
~~~

The second command checks your actual ontology, baseline, held and released files. It reruns inference, the offline agent and a simulated reservation independently of saved logs. It never calls a language model. If you see `released/wms/6`, check the sixth warehouse record in the released folder. Fix it and rerun `grade` without recreating directories. Keep `stage4/held-audit/trace.json` and `stage4/released-audit/trace.json` to explain the differences.

<details>
<summary>Expected numbers and a counterexample</summary>

~~~text
PASS model | P,C released | H held | SKU -> T1
PASS mapping | 5 WMS rows | East and West B11 separated | sources preserved
PASS held | REVIEW | 6 | no draft
PASS released | FULL | 9 | 4+2+2 | B15 left 1 | receipts 1
~~~

Three East lots now qualify with 4 + 2 + 3 = 9 pieces. Demand is 8 and the shortage is zero. The complete delivery qualifies. Allocate 4, 2 and 2 respectively. After approval B15 has one piece left and the service has one receipt. Allocating nine would confuse supply with demand.

Run the extra check in two steps. Run the first line, change FILTER-D approval to F9 only in `stage4/other-spec/catalog.csv` and save before running the second line.

~~~sh
python -c "import shutil; shutil.copytree('stage4/released', 'stage4/other-spec')"
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/other-spec --line SO-1043/10 --draft --out stage4/other-audit --lang en
~~~

 Release remains, F7 evidence disappears, availability falls to six and C42 returns to review. A real catalog revision deserves a separate version.

</details>

## Design for a different business

A service desk needs a technician with high-voltage qualifications in zone A from 14:00 to 16:00. Alex is qualified but booked at 15:00. Blair is free throughout, but the certificate expires at 15:30. Casey is free and qualified throughout but serves only zone B. Identify entities, keys, source systems, possible inferences, calculations and the final action. Can anyone be dispatched automatically?

<details>
<summary>A design that survives a change of industry</summary>

Use the ticket and line number for the job, staff ID for the technician, issuer and certificate ID for the credential, and a shift ID with a revision for a schedule record. Tickets own location and time. The credential registry owns skill coverage. Scheduling owns bookings. Following technician → certificate → skill gives evidence of relevant training. Check the whole validity interval, conflicts and territory separately. Each person fails one test. Escalate. Renew Blair's certificate through 17:00 and Blair should qualify. Add a competing booking before approval and the old plan should expire. The agent can inspect evidence and draft a proposal. Scheduling checks revisions before committing. Merely renaming inventory terms while keeping the sum would miss the central role of time intervals.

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
