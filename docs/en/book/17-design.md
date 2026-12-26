# 17. Design identities, boundaries and axioms

[简体中文](../../zh-CN/book/17-design.md) · [Learning path](../../../README.md) · [Lab handbook](../../../examples/fulfillment/README.md#english)

If you started here, initialize `stage4/` in [Chapter 16](16-business.md) before editing your ontology.

At a design meeting, the warehouse says “B12 is available.” Product management says “FILTER-B is available.” Sales says “this customer can take a partial delivery.” Attaching one flag called `available=true` to all three makes it hard to tell what must change when the customer, site or time changes.

## Separate things that change independently

Draw four boxes for the catalog, orders, warehouse and contracts. Put facts in the box that can maintain them. Read each cross-boundary arrow as a sentence. B12 and the line meet because both paths reach F7.

```mermaid
flowchart LR
    line["Line SO-1042/10"] -->|requiresSpec| sp["Specification F7"]
    line -->|forCustomer| c["Customer C17"]
    line -->|atWarehouse| w["East"]
    lot["Lot balance EAST/B12"] -->|atWarehouse| w
    lot -->|hasSKU| sku["SKU FILTER-B"]
    sku -->|approvedFor| sp
    lot -.->|matchesSpec| sp
    lot -->|type| q["Certified"]
    q -->|subclass| r["Released"]
```

| Entity | Identity here | Limit of that identity |
| --- | --- | --- |
| OrderLine | Order plus line number, `line/SO-1042/10` | A second line on the same order may ship from West |
| Specification | A product requirement such as F7 | Different products may meet that requirement |
| SKU | Canonical stock keeping unit, such as FILTER-B | Warehouse code M-B identifies it under the current mapping |
| StockLot | Current balance by warehouse and lot, `lot/EAST/B12` | The same lot label at West is independent |
| Warehouse | A shared warehouse code such as EAST | Another enterprise may reuse it |
| Customer | CRM account C17 | Future agreements may have different terms |

**Why is there no Contract class?** Each customer in this snapshot has one active split-delivery term covering all orders. A boolean suffices under that assumption. Suppose C17 signs different agreements for two projects. Introduce Contract and ContractTerm, link the line to the applicable contract version and record the validity interval. Route zero or multiple applicable agreements to review. Two flags on the same customer would leave the choice ambiguous.

## Build the vocabulary from sentences

Open `stage4/model.ttl` from Chapter 16. Keep the first three lines. The prefix `f:` abbreviates this project's vocabulary address. The other two refer to OWL and RDFS. The data and query must use the same address, including its final `#`. You will save twice and run the same order after each change. Leave the reference ontology closed for now.

**1. Which kinds recur?** “East B12 is a stock balance for FILTER-B with two boxes on hand.” Tomorrow another lot arrives. `StockLot` is a class. The importer creates `lot/EAST/B12` as one individual. Making B12 a class would force a vocabulary edit with every delivery.

**2. What sits at the end of each arrow?** We need the pack size and approvals for FILTER-B, so `hasSKU` points to an object with its own identity. The 2 in two boxes is an integer used in calculations, so `onHand` takes a literal. F7 looks like text, yet the line and several SKUs must reference the same specification. Give it a shared identity. Sketch these sentences before selecting the property types.

| Subject | Object links | Values |
| --- | --- | --- |
| Order line | Customer, warehouse, required specification | Pieces requested |
| Lot balance | Warehouse, SKU, inferred compatible specification | On hand, reserved, revision |
| SKU | Approved specification | Pieces per pack |
| Customer | None needed here | Accepts split deliveries |

**3. Declare the vocabulary.** Write the first few declarations yourself. Then complete them with the names the importer expects. Read `a` as “is an instance of.” A period ends a statement. Nothing yet tells the program which lots qualify for release.

<details>
<summary>First block to append to model.ttl</summary>

~~~turtle
f:OrderLine a owl:Class .
f:Customer a owl:Class .
f:Warehouse a owl:Class .
f:Specification a owl:Class .
f:SKU a owl:Class .
f:StockLot a owl:Class .
f:Released a owl:Class .
f:Inspected a owl:Class .
f:Certified a owl:Class .
f:Quarantined a owl:Class .

f:forCustomer a owl:ObjectProperty .
f:atWarehouse a owl:ObjectProperty .
f:requiresSpec a owl:ObjectProperty .
f:hasSKU a owl:ObjectProperty .
f:approvedFor a owl:ObjectProperty .
f:matchesSpec a owl:ObjectProperty .

f:requested a owl:DatatypeProperty .
f:partialAllowed a owl:DatatypeProperty .
f:packSize a owl:DatatypeProperty .
f:onHand a owl:DatatypeProperty .
f:reserved a owl:DatatypeProperty .
f:revision a owl:DatatypeProperty .
~~~

</details>

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --draft --lang en
~~~

Expect `REVIEW` and `0 → 0` qualified lots. All the quantities are there, yet the required proofs are missing. We use the standard exports to isolate the vocabulary change. The `--model` argument selects your ontology. Omitting it loads the finished example.

## Prove two different claims about one lot

Write two directional rules. Inspection or certification suffices for release. Following the SKU reveals the approved specification. A lot balance cannot also be an order line. Release and quarantine must be disjoint in the same snapshot. Try expressing these axioms before opening the solution.

<details>
<summary>Second block to append after the declarations</summary>

~~~turtle
f:StockLot owl:disjointWith f:OrderLine .
f:Released rdfs:subClassOf f:StockLot .
f:Quarantined rdfs:subClassOf f:StockLot .
f:Inspected rdfs:subClassOf f:Released .
f:Certified rdfs:subClassOf f:Released .
f:Released owl:disjointWith f:Quarantined .
f:matchesSpec owl:propertyChainAxiom ( f:hasSKU f:approvedFor ) .
~~~

</details>

~~~sh
python examples/fulfillment/workshop.py model stage4
python examples/fulfillment/run.py --model stage4/model.ttl --draft --lang en
~~~

Look for `PASS model`, then `0 → 2` and `PARTIAL`. The checker uses unfamiliar IDs for inspection P, certification C, quarantine H and a product without approval. It exercises this vocabulary and selected entailments. Full consistency checking is a separate task. For `DECLARE` add the named declaration. For `TURTLE` check prefixes, parentheses and periods on the indicated line and the one above. For `qa=C Released` trace the missing link from certification to release. Compare with the [reference model](../../../examples/fulfillment/model.ttl).

The first proof follows a **class hierarchy**. Supplier certification makes B12 a Certified lot. Every Certified lot is Released. This axiom records a specific quality decision for this business. A certificate that merely permits inspection at a new supplier would require a different mapping.

The second proof follows **relationships**. B12 carries FILTER-B and the catalog approves FILTER-B for F7. The chain entails that B12 matches F7. This makes no exclusivity claim and does not merge products that satisfy the same requirement. Reversing the chain would require an approvedFor edge starting at the lot. That premise is absent here.

The two proofs are independent. B13 matches but lacks release. B14 has release but lacks evidence for F7. Tests limited to B11 and B12 can pass even if one condition is accidentally omitted.

**Change just one thing.** Reverse the chain to `( f:approvedFor f:hasSKU )` and rerun both commands. The first should flag `matchesSpec`. The order returns to `REVIEW`. Restore the order and retest. What if you made `Certified` and `Released` equivalent? B11 would acquire supplier certification from factory inspection alone. You would be inventing a certificate. For every axiom, look for an example where the converse must fail.

## Which mechanism owns each sentence?

| Business sentence | Mechanism | Reason |
| --- | --- | --- |
| Inspected lots are released | OWL subclass | Reusable across orders and supports inference |
| Each balance must report a revision | SHACL | Checks which values were actually submitted |
| A box holds two pieces. How many are free? | Arithmetic on query results | Units and intermediate values are inspectable |
| A customer forbids partial fulfillment during a shortage | Business policy | Terms change and decisions use a particular snapshot |
| Two approvals must never claim the same stock | Inventory transaction | Shared state needs checking at write time |

Ordinary OWL entailment is monotonic. Adding statements does not withdraw earlier conclusions. If a released lot is recalled tomorrow, appending Quarantined to the same individual clashes with disjointness. This lab rebuilds the graph for every batch. For history, separate the physical lot from observations with their own times, revisions and states, as in [battery measurements](10b-observations.md).

**Design review.** Two companies merge and both have EAST/B12. Is the key still sufficient? Should the lot label become an OWL key to remove duplicates?

<details>
<summary>Review the identity boundary</summary>

The original key assumes one enterprise and one warehouse namespace. Scope warehouse IDs by enterprise or source first, curate the crosswalk and then construct lot IRIs. Detect duplicate imports during mapping. A lot-label key could entail false identity and mix evidence from two plants. Test with equal labels, separate sites and different balances.

</details>

Revisit [chains and keys](09-property-rules.md) and the [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/).

---

[← Previous](16-business.md) · [Next →](18-integration.md)
