# 18. Map enterprise exports into a traceable graph

[简体中文](../../zh-CN/book/18-integration.md) · [Learning path](../../../README.md) · [Lab handbook](../../../examples/fulfillment/README.md#english)

Sales questions the two substitute filters. The warehouse sees only one free box. Where did two pieces come from? Start at the recommendation and follow it back to two exports. This chapter shows what evidence it takes to explain a number.

## Step 1 · Decide whether the tables can be joined

Read the [manifest](../../../examples/fulfillment/data/manifest.json). The teaching clock is fixed at 10:00 UTC on June 1, 2026. Batch F-0601-0955 represents 09:55 UTC. Upstream prepared the four exports at one cutoff. The lab requires a complete batch, matching row counts and an age between zero and 15 minutes inclusive. The 15-minute limit is a scenario policy. Real owners should set it according to the rate of inventory change.

| Source and grain | Join | Failure behavior |
| --- | --- | --- |
| [ERP](../../../examples/fulfillment/data/erp.csv), one open order line | order + line identify demand, customer links to terms | Reject duplicate keys. Shapes catch unresolved customers |
| [CRM](../../../examples/fulfillment/data/crm.csv), one current term per customer | customer determines partial_allowed | Require explicit true or false. Stop on unknown terms |
| [Catalog](../../../examples/fulfillment/data/catalog.csv), one mapping per warehouse code | wms_code resolves the SKU, specification and pack size | Reject ambiguous mappings and unit conflicts |
| [WMS](../../../examples/fulfillment/data/wms.csv), one balance per site and lot | warehouse + lot identify a balance, wms_code identifies the product | Stop on unmapped products or statuses |

Two lines may share an order number. Two B11 records may coexist at distinct warehouses. Duplicate balances at one site need investigation. If the real source splits rows by bin, check whether bins overlap and whether reservations are per lot or per bin. Summing rows blindly could subtract the same shared reservation twice.

## Step 2 · Follow B12 through the mapping

~~~text
EAST,B12,M-B,CERTIFIED,2,1,18
M-B,FILTER-B,F7,BOX,2
~~~

Read the WMS row first and the catalog row second. M-B identifies a warehouse material, FILTER-B is the canonical SKU and F7 is the approved target specification. The final 18 on the WMS row is a revision. The 2 at the end of the catalog row is the number of pieces per box.

```mermaid
flowchart LR
    a["WMS record 2"] --> l["EAST/B12"]
    l -->|code M-B| sku["FILTER-B"]
    b["Catalog record 2"] --> sku
    sku --> p["Two pieces per box"]
    sku --> s["Approved for F7"]
    l --> v["Two boxes on hand · one reserved"]
    v --> n["Two free pieces"]
    p --> n
```

Use a new directory for each export. The default run writes no artifacts.

~~~sh
python examples/fulfillment/run.py --draft --out audit-1042
~~~

Open three files in sequence. Search for the last part of each IRI. Triple order can vary.

1. In `raw.ttl`, `lot/EAST/B12` points to `sku/FILTER-B`. The balance links through `prov:wasDerivedFrom` to `source/F-0601-0955/WMS/2`. The product points to `source/F-0601-0955/CATALOG/2`. Record numbers start at one and exclude the header.
2. `proofs.ttl` contains selected conclusions about release and matching. Find both inferred facts about B12, then identify the supporting axioms in the [ontology](../../../examples/fulfillment/model.ttl). This file contains conclusions only. A full derivation tree would require additional evidence.
3. In `trace.json`, `lots` preserves source references, quantities, pack size and revision. `order.sources` preserves order and contract references. Reconstruct (2 − 1) × 2 = 2 pieces.

**Who should see these files?** The administrator's raw graph and inference extract cover the entire synthetic batch, including West. The model gets scoped tool results for the authorized line and East. Separate debugging artifacts from user responses when handling real data. Never attach a full batch to a sales message. Record positions are meaningful only within a frozen export. Retain source keys, export versions and immutable snapshots in a deployed service.

## Step 3 · Let the evidence expire

~~~sh
python examples/fulfillment/run.py --now 2026-06-01T10:10:01Z
~~~

Expect a nonzero exit and `STALE_OR_FUTURE`. At 10:10:00 the same batch is exactly 15 minutes old and accepted. One second later the service stops. It neither reports zero inventory nor reuses an older draft. Obtain a new batch.

**Exercise.** A source replaces a stock row with another row. The count is unchanged. Can the manifest catch that? What if CRM only caught up through yesterday?

<details>
<summary>Answer and production mapping considerations</summary>

A count cannot detect a one-for-one replacement. Supply per-source cutoffs, key manifests or content checks and reconcile each extract. Replay mutually compatible versions. The last sync time alone is insufficient. Contract validity must cover the decision instant. Escalate unresolved gaps. This lab trusts the upstream shared manifest.

For relational input, compare the key templates, column mappings and joins in the [mapper](../../../examples/fulfillment/pipeline.py) with [W3C R2RML](https://www.w3.org/TR/r2rml/). The exercise reads CSV directly. The provenance link follows [PROV-O](https://www.w3.org/TR/prov-o/#wasDerivedFrom).

</details>

---

[← Previous](17-design.md) · [Next →](19-decision.md)
