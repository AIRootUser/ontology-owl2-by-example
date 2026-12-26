# 18. Map enterprise exports into a traceable graph

[简体中文](../../zh-CN/book/18-integration.md) · [Learning path](../../../README.md) · [Lab handbook](../../../examples/fulfillment/README.md#english)

Start with the legacy export from [Chapter 16](16-business.md) and the checked ontology from [Chapter 17](17-design.md).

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

## Adapt a legacy warehouse export yourself

Open `stage4/stock.csv`. The second record is `E,B12,M-B,C,1,2,18`. With the warehouse's definitions below, rewrite it on paper. The old export places reserved stock first. Renaming headers alone would leave two boxes reserved against just one on hand.

| Target | Source and rule | B12 result |
| --- | --- | --- |
| warehouse, lot | site E or W identifies East or West. serial is unique within a warehouse | EAST, B12 |
| wms_code | Keep material as the warehouse identifier for the catalog lookup | M-B |
| status | qa P means inspected, C certified for release, H quarantined | CERTIFIED |
| on_hand, reserved | physical and allocated both use warehouse packaging | 2, 1 |
| version | rev changes whenever the balance changes | 18 |

Create `stage4/import_stock.py` with the following program. Try covering `rows.append` and arranging the seven fields yourself. The first half reads values by column name with `DictReader` and translates codes with two dictionaries. The second writes in the agreed order. Rerunning it replaces only `stage4/data/wms.csv`. Preserve the original `stock.csv`. Use synthetic data throughout.

~~~python
import csv
from pathlib import Path

home = Path(__file__).resolve().parent
sites = {"E": "EAST", "W": "WEST"}
quality = {"P": "INSPECTED", "C": "CERTIFIED", "H": "HOLD"}
rows = []
with (home / "stock.csv").open(encoding="utf-8-sig", newline="") as source:
    for r in csv.DictReader(source):
        rows.append([sites[r["site"]], r["serial"], r["material"], quality[r["qa"]],
                     r["physical"], r["allocated"], r["rev"]])

with (home / "data" / "wms.csv").open("w", encoding="utf-8", newline="") as target:
    writer = csv.writer(target)
    writer.writerow(["warehouse", "lot", "wms_code", "status", "on_hand", "reserved", "version"])
    writer.writerows(rows)
~~~

~~~sh
python stage4/import_stock.py
python examples/fulfillment/workshop.py mapping stage4
~~~

The first command succeeds silently. Look for `PASS mapping` from the second. It imports your files and compares the resulting facts and source references with the agreed snapshot. Preserve record order for this exercise. For `KeyError` check the headings and code dictionaries. Ask quality control about a new U code before admitting it. Never default unknown codes to P. For `MAPPING` with matching counts, compare the subject, property and value in `missing` and `unexpected` to find the misread column.

**Why keep West?** The export contract covers all five records. Order queries have a narrower scope. Removing West at ingestion breaks the manifest and hides possible collisions between lots with the same label.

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

Follow `ingest` in [pipeline.py](../../../examples/fulfillment/pipeline.py). It reads CRM and catalog records first, building the `M-B → FILTER-B` lookup. The order points to a customer and specification. The warehouse record supplies a `(warehouse, lot)` address and a material code that resolves to a product address. Here are selected facts from all four tables using the `f:` prefix from Chapter 17. Leave these out of the ontology file.

~~~turtle
<https://example.org/demo/lot/EAST/B12> a f:StockLot, f:Certified ;
    f:hasSKU <https://example.org/demo/sku/FILTER-B> ;
    f:onHand 2 ; f:reserved 1 ; f:revision 18 .
<https://example.org/demo/sku/FILTER-B> f:packSize 2 ;
    f:approvedFor <https://example.org/demo/spec/F7> .
<https://example.org/demo/line/SO-1042/10> f:requiresSpec <https://example.org/demo/spec/F7> ;
    f:forCustomer <https://example.org/demo/customer/C17> .
<https://example.org/demo/customer/C17> f:partialAllowed true .
~~~

The identical `spec/F7` addresses connect demand to approved products. Order and lot must also share `warehouse/EAST`. On one node 2 counts boxes. On the other it counts pieces per box. Converting at import and again during calculation would double the result. Parse `C17,true` as a boolean. A nonempty Python string such as `"false"` would count as true in a condition.

Here `--data` selects the four normalized tables and manifest, `--model` supplies the ontology and `--out` creates a new directory. For `OUTPUT_EXISTS` change the final directory name to `audit-1042-v2` and inspect the new location.

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --draft --out stage4/audit-1042 --lang en
~~~

Open the three files in `stage4/audit-1042/` in sequence. Search for the last part of each IRI. Triple order can vary.

1. In `raw.ttl`, `lot/EAST/B12` points to `sku/FILTER-B`. The balance links through `prov:wasDerivedFrom` to `source/F-0601-0955/WMS/2`. The product points to `source/F-0601-0955/CATALOG/2`. Record numbers start at one and exclude the header.
2. `proofs.ttl` contains selected conclusions about release and matching. Find both inferred facts about B12, then identify the supporting axioms in the [ontology](../../../examples/fulfillment/model.ttl). This file contains conclusions only. A full derivation tree would require additional evidence.
3. In `trace.json`, `lots` preserves source references, quantities, pack size and revision. `order.sources` preserves order and contract references. Reconstruct (2 − 1) × 2 = 2 pieces.

**Who should see these files?** The administrator's raw graph and inference extract cover the entire synthetic batch, including West. The model gets scoped tool results for the authorized line and East. Separate debugging artifacts from user responses when handling real data. Never attach a full batch to a sales message. Record positions are meaningful only within a frozen export. Retain source keys, export versions and immutable snapshots in a deployed service.

## Step 3 · Let the evidence expire

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --now 2026-06-01T10:10:01Z --lang en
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
