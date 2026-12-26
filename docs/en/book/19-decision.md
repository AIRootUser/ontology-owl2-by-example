# 19. Why 21 free units yield a proposal for six

[简体中文](../../zh-CN/book/19-decision.md) · [Learning path](../../../README.md) · [Lab handbook](../../../examples/fulfillment/README.md#english)

You will edit the table generated in [Chapter 18](18-integration.md). Make sure `stage4/import_stock.py` can restore it first.

A tempting shortcut is to ask a model to sum inventory by specification. Even perfect arithmetic will carry through duplicate balances, bad conversions or unreleased lots. Split the decision into stages so a failure points to a specific responsibility.

```mermaid
flowchart LR
    raw["Raw graph"] --> v{"Passes SHACL?"}
    v -->|No| stop["Stop with a violation"]
    v -->|Yes| owl["Materialize releases and matches"]
    owl --> q["Retrieve lots and evidence at this site"]
    q --> calc["Convert each lot and sum"]
    calc --> terms["Apply contract terms"]
```

## Gate 1 · Expose input defects before inference

Find `LotContract` in the [shapes](../../../examples/fulfillment/shapes.ttl). Follow the `reserved` path on B11. It requires one nonnegative integer no greater than `onHand` on the same balance. Change the reservation from 3 to 8 and the result identifies `lot/EAST/B11 reserved LessThanOrEqualsConstraintComponent`. Stop the calculation. Clamping a negative balance to zero would hide the source defect.

`sh:xone` requires exactly one of the three status branches. A generic release label alone would fail. The source must identify the status it used. OWL disjointness explains a conflict between release and quarantine. The exchange contract additionally requires exactly one reported status, even when two different statuses both imply release.

### Break a row in your own export

Edit only the generated `stage4/data/wms.csv`. In `EAST,B11,M-A,INSPECTED,7,3,31` temporarily replace 3 in the penultimate field with 8. Save. Leave West B11 and the original `stock.csv` alone.

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --draft --lang en
~~~

Expect a nonzero exit. Read the message from left to right. `STOP SHACL` identifies the failing stage, `lot/EAST/B11` the object and `reserved` the field. `LessThanOrEqualsConstraintComponent` means reservations exceeded on-hand stock. There is no reliable stock answer yet. Find `sh:path f:reserved` in the shapes and then `sh:lessThanOrEquals f:onHand` in the same brackets. Restore from the original export and recover six eligible pieces.

~~~sh
python stage4/import_stock.py
python examples/fulfillment/workshop.py mapping stage4
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --draft --lang en
~~~

## Gate 2 · Keep the rejected lots visible

The host binds `?line` in the [query](../../../examples/fulfillment/lots.rq) to the authorized line. A shared `?warehouse` variable keeps West out of the results. The order supplies the required specification. For each lot, look for two pieces of evidence.

~~~sparql
OPTIONAL { ?lot a f:Released . BIND(true AS ?releaseProof) }
OPTIONAL { ?lot f:matchesSpec ?spec . BIND(true AS ?specProof) }
~~~

With `OPTIONAL` a missing proof leaves the balance visible. `BOUND` in the projection tests whether the corresponding variable was bound. Making both patterns mandatory would still give six units, but the result would lose the row that explains why B13 was excluded.

| East lot | Release evidence | F7 evidence | Free pieces | Counted |
| --- | --- | --- | ---: | ---: |
| B11 | Yes | Yes | 4 | 4 |
| B12 | Yes | Yes | 2 | 2 |
| B13 | No | Yes | 9 | 0 |
| B14 | Yes | No | 6 | 0 |

The raw graph lacks explicit Released and matchesSpec statements. OWL RL expansion moves the number of lots with both proofs **from zero to two**. Physical inventory stays put. Excluding B14 means the evidence cannot justify allocating it today. Product management may approve it later. An unbound variable in a query does not establish an OWL negative assertion.

### Trace a variable by hand

Find `lots` in the Chapter 18 `trace.json`. Substitute B13. Binding `?line` to SO-1042/10 fixes `?warehouse` and `?spec` to EAST and F7 in the first pattern. The warehouse pattern admits East B13. Its product, reached through M-A, has F7 approval, so the second optional block binds `?specProof`. The first finds no release proof. You get `matched=true`, `released=false`, `eligible=false` and `free=9`. Keeping the last two fields separate explains why physical stock can contribute nothing.

**Try B14.** You can see a `matchesSpec` edge in `proofs.ttl`. Why does `trace.json` still report `matched=false`?

<details>
<summary>Check whether the specification changed mid-query</summary>

That edge targets F9. The optional pattern uses F7, already bound by the order. A new variable such as `?anySpec` would accept any approval, raising availability from six to twelve. Keep B14 as a regression case and check both the specification and the total.

</details>

## Gate 3 · Availability, proposals and reservations answer different questions

Find `decide` in the [pipeline](../../../examples/fulfillment/pipeline.py). Sum eligible free pieces, compare demand and apply the agreement.

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --line SO-1042/10 --draft --lang en
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --line SO-1043/10 --draft --lang en
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --line SO-1044/10 --draft --lang en
~~~

| Line | Requested | Split allowed | Available | Shortfall | Proposed | Remaining | Result |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| SO-1042/10 | 8 | Yes | 6 | 2 | 6 | 2 | PARTIAL |
| SO-1043/10 | 8 | No | 6 | 2 | 0 | 8 | REVIEW |
| SO-1044/10 | 3 | Yes | 6 | 0 | 3 | 0 | FULL |

**Decision order.** Sum `free` over rows with `eligible=true`. When supply meets demand, propose the requested amount. Otherwise propose the available amount only if it is positive and the customer accepts a split. Send the remaining cases to review with a proposal of zero. Compute `max(0, requested − available)` and `requested − proposed` separately. Redo the second row to explain a shortage of two with eight still outstanding.

These are independent what-if runs on the same snapshot. Adding the proposals would double-count stock. Simultaneous commitments need coordinated allocation and reservation. With no qualifying units even a split-friendly customer goes to review. Incomplete input causes an earlier STOP, leaving no reliable number to quote.

## Try a customer outside the fixture

C88 orders five F9 pieces and requires complete delivery. Predict which previously excluded lot will now matter. Copy the validated baseline so Chapter 22 can still check the original.

~~~sh
python -c "import shutil; shutil.copytree('stage4/data', 'stage4/new-order')"
~~~

Edit only `stage4/new-order/`. Use a plain text editor, preserve the headers and comma separators, and append each record on a new line.

1. Append `C88,false` to `crm.csv`. Use lowercase booleans. Resolve unknown terms with their owner.
2. Append `SO-2000,30,C88,EAST,F9,5` to `erp.csv`. The 30 identifies a business line independently of its record position in the file.
3. In `manifest.json` change `rows.erp` to 5 and `rows.crm` to 3. Assign batch `F-0601-0956` and cutoff `2026-06-01T09:56:00Z`. Assume the other tables stayed unchanged for that minute. Real exports need evidence from their owners.

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/new-order --line SO-2000/30 --draft --out stage4/new-audit --lang en
~~~

<details>
<summary>Check that you have connected the right data</summary>

Only B14 counts. Expect `FULL` with six available and five proposed. In `stage4/new-audit/trace.json` check `order.sources` for ERP record 5 and CRM record 3 in the new batch. The draft takes five pieces from B14 alone. In this exercise copy change demand to seven and retry with a fresh output path. Expect `REVIEW`, one short and seven outstanding. Restore demand to five before continuing.

For `ROW_COUNT` inspect the manifest. For `forCustomer ClassConstraintComponent` check the spelling of C88 and the CRM import. For `NOT_IN_SCOPE` verify `--data`, `--line` and warehouse. The `mapping` checkpoint compares with the baseline. Use `run.py` for new customer experiments.

</details>

**Experiment.** An upgrade drops the property chain. The file still parses and all four lots are present. Which result changes first?

~~~sh
python examples/fulfillment/test_lab.py Lab.test_chain_is_necessary Lab.test_impossible_balance
~~~

<details>
<summary>Compare the two failures</summary>

The first test removes the chain in a temporary ontology. Release evidence survives but the SKU path no longer proves compatibility. The decision moves to REVIEW and there is no draft. The second test makes B11 reservations exceed on-hand stock. SHACL stops the pipeline. Both tests print ok when the expected changes are observed. If that axiom is essential to your service, require the positive control on the intact model before release.

</details>

See [SHACL](https://www.w3.org/TR/shacl/), [SPARQL 1.1](https://www.w3.org/TR/sparql11-query/) and the [rule materialization walkthrough](field-guide.md#closure).

---

[← Previous](18-integration.md) · [Next →](20-agent.md)
