# 19. Why 21 free units yield a proposal for six

[简体中文](../../zh-CN/book/19-decision.md) · [Learning path](../../../README.md) · [Lab handbook](../../../examples/fulfillment/README.md#english)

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

## Gate 3 · Availability, proposals and reservations answer different questions

Find `decide` in the [pipeline](../../../examples/fulfillment/pipeline.py). Sum eligible free pieces, compare demand and apply the agreement.

~~~sh
python examples/fulfillment/run.py --line SO-1042/10 --draft
python examples/fulfillment/run.py --line SO-1043/10 --draft
python examples/fulfillment/run.py --line SO-1044/10 --draft
~~~

| Line | Requested | Split allowed | Available | Shortfall | Proposed | Remaining | Result |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| SO-1042/10 | 8 | Yes | 6 | 2 | 6 | 2 | PARTIAL |
| SO-1043/10 | 8 | No | 6 | 2 | 0 | 8 | REVIEW |
| SO-1044/10 | 3 | Yes | 6 | 0 | 3 | 0 | FULL |

These are independent what-if runs on the same snapshot. Adding the proposals would double-count stock. Simultaneous commitments need coordinated allocation and reservation. With no qualifying units even a split-friendly customer goes to review. Incomplete input causes an earlier STOP, leaving no reliable number to quote.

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
