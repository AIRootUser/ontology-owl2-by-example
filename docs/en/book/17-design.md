# 17. Design identities, boundaries and axioms

[简体中文](../../zh-CN/book/17-design.md) · [Learning path](../../../README.md) · [Lab handbook](../../../examples/fulfillment/README.md#english)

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
| Customer | CRM account C17 | Future agreements may have different terms |

**Why is there no Contract class?** Each customer in this snapshot has one active split-delivery term covering all orders. A boolean suffices under that assumption. Suppose C17 signs different agreements for two projects. Introduce Contract and ContractTerm, link the line to the applicable contract version and record the validity interval. Route zero or multiple applicable agreements to review. Two flags on the same customer would leave the choice ambiguous.

## Prove two different claims about one lot

Open the [ontology](../../../examples/fulfillment/model.ttl). This excerpt uses the prefixes in the file.

~~~turtle
f:Inspected rdfs:subClassOf f:Released .
f:Certified rdfs:subClassOf f:Released .
f:Released owl:disjointWith f:Quarantined .
f:matchesSpec owl:propertyChainAxiom ( f:hasSKU f:approvedFor ) .
~~~

The first proof follows a **class hierarchy**. Supplier certification makes B12 a Certified lot. Every Certified lot is Released. This axiom records a specific quality decision for this business. A certificate that merely permits inspection at a new supplier would require a different mapping.

The second proof follows **relationships**. B12 carries FILTER-B and the catalog approves FILTER-B for F7. The chain entails that B12 matches F7. This makes no exclusivity claim and does not merge products that satisfy the same requirement. Reversing the chain would require an approvedFor edge starting at the lot. That premise is absent here.

The two proofs are independent. B13 matches but lacks release. B14 has release but lacks evidence for F7. Tests limited to B11 and B12 can pass even if one condition is accidentally omitted.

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
