# 11. Choose semantics, profiles, and tools

[简体中文](../../zh-CN/book/11-semantics-tools.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

An RDF parser accepts your Turtle file. There are two more questions to ask. Which structural restrictions does the ontology satisfy? Which reasoning tasks can your chosen tool carry out? The filename suffix alone cannot answer those questions.

<a name="p-9"></a>

## Direct Semantics and RDF-Based Semantics

**OWL 2 DL** imposes global structural restrictions. An ontology that satisfies them can be interpreted with **Direct Semantics**, which gives axioms meaning through individuals, sets, and relations. Standard reasoning tasks such as deciding consistency and class satisfiability are decidable for OWL 2 DL. Actual running time depends on the data and model.

**RDF-Based Semantics** gives meaning to OWL vocabulary over RDF graphs. It permits more flexible metamodeling. **OWL 2 Full** commonly refers to OWL under that broader semantics without the DL structural restrictions. There is no general decision procedure for reasoning over the full language. A DL ontology can also be viewed as an RDF graph and interpreted under RDF-Based Semantics. State the semantics explicitly when comparing a particular conclusion.

Suppose you want Power Tool to be both a class of assets and a catalog entry assigned to an editor. Direct Semantics treats a shared IRI in certain distinct roles separately, a pattern called **punning**. Assigning Jo to the catalog entry does not assign Jo to maintain every member of the class. You can also give the two resources separate IRIs and deliberately model a link between them. In DL, the same IRI cannot be both a class and a datatype, or be reused across object, data, and annotation property types.

## Pick a profile for the actual workload

```mermaid
flowchart LR
    w["Main workload"] -->|classify| a["Explore EL"]
    w -->|rewrite queries| b["Explore QL"]
    w -->|materialize rules| c["Explore RL"]
    a --> d["Check axioms and expected answers"]
    b --> d
    c --> d
```

<a name="p-10-1"></a>

**EL**　For a large device taxonomy, try classifying definitions built with intersections and existential restrictions. An exact part count calls for another expressivity check.

<a name="p-10-2"></a>

**QL**　If loans live in relational tables, try rewriting a PowerTool query to account for subclasses. Compare the returned rows with expected instances.

<a name="p-10-3"></a>

**RL**　For a nightly RDF job, materialize inverse links and query the expanded graph. Chapter 12 uses this workflow. Check the rule output and structural conformance separately.

| Profile | Common fit | Question to ask first |
| --- | --- | --- |
| EL | Classifying large vocabularies built from many intersections and existential restrictions | Do required expressions use features such as arbitrary union, complement, or cardinality that take the ontology outside EL? |
| QL | Rewriting queries over relational instance data | Which queries must work on the data as stored, and are the required axioms supported? |
| RL | Rules applied to RDF graphs, including materialized inference | Does the ontology pass the structural profile, or do you intend to apply a useful subset of rules to a more general graph? |

Before optimizing, demonstrate the required inference on a small example. Then list the features your real ontology uses and validate its profile. The expanded sample uses functionality, a chain, existential definitions, and qualified cardinality. It passes the DL profile check. The original Python lab applies RL rules and verifies selected consequences. A successful rule run does not prove profile conformance or full DL consistency.

<a name="p-11"></a>

## Use a tool that answers the question in front of you

| Question | Tool or check |
| --- | --- |
| What definition was written and what types were inferred? | New to Protégé? Follow the [small model walkthrough](14-protege.md#gui) through the instance query. Then open this chapter's [complete example](../../../examples/owl2/library.ttl) separately and compare the types of `drill` in that window before and after starting HermiT |
| Does the ontology conform to a profile? | Use an OWLAPI profile checker or ROBOT `validate-profile` and review violations |
| Does a consequence follow and is the ontology consistent? | Use a reasoner that supports the necessary constructs, such as HermiT in the [verified example](../../../examples/owl2/README.md) |
| Which graph patterns match this dataset? | Use SPARQL and identify the asserted, materialized, or entailment-aware dataset |
| Which submission requirements fail? | Use pySHACL or another suitable SHACL validator and inspect focus nodes and paths |

## Debug unfamiliar behavior in this order

1. **Load.** Check syntax, expanded IRIs, and the import closure.
2. **Support.** Check the profile and which constructs and datatypes the tool handles.
3. **Consistency.** When no model satisfies the axioms, find the conflicting statements. If a class is empty, check whether any asserted member is turning a class issue into a global one.
4. **Entailment.** Try to derive the conclusion in a few premises or construct a counterexample. Check the property direction, equivalence versus subclass, and equality versus difference.
5. **Visibility.** See whether the query dataset contains the inferred facts or provides entailment. A consequence can be provable without being stored as a triple. Validate the submission graph separately.

**Predict.** Protégé shows the drill is a Stored Tool, but a plain RDFLib query over the original Turtle file finds zero such tools. Where do you look first?

<details>
<summary>Show a hint</summary>

Compare what the two tools actually read. Which dataset includes inferred types?

</details>

<details>
<summary>Check your reasoning</summary>

Check the query dataset for inferred facts, the vocabulary's full IRIs, and the property direction. The ontology can be correct even when the original asserted graph does not match the query.

</details>

## Separate three kinds of missing answers with one file

Save the query as `study/stored.rq`. Give the same input to three tools. Restore the [Chapter 7 copy](07-core-owl.md#probe) first if needed.

~~~sparql
PREFIX lib: <https://example.org/ontology-course/library#>
SELECT ?tool WHERE { ?tool a lib:StoredTool }
ORDER BY ?tool
~~~

~~~sh
java -jar study/robot.jar validate-profile --profile DL --input study/library.ttl
python examples/practice.py query study/library.ttl study/stored.rq
python examples/practice.py query study/library.ttl study/stored.rq --rl
java -cp study/robot.jar examples/Probe.java study/library.ttl drill a StoredTool
java -cp study/robot.jar examples/Probe.java study/library.ttl unlocatedTool a StoredTool
~~~

- `validate-profile` checks structural eligibility for OWL 2 DL. The original passes without identifying any stored tools. Giving the drill two known distinct normal sites can still pass the structural test despite a logical conflict.
- The first query produces 0 rows. The file asserts no direct StoredTool membership. Rules give three rows, drill, drillFromRepair and wrench. Two names refer to one drill. Revisit Chapter 9 before counting physical items. Success on one question cannot establish coverage of every construct in the ontology.
- The two probes give YES and UNKNOWN. If your question asks for proof that a tool has no site, treating a missing result as proof would misclassify the second item. Write down what evidence you need before picking the tool.

If the profile passes and the rule query is empty, compare namespaces character by character and check whether facts and definitions are in the same graph. For profile failures, locate the offending axiom before interpreting any inferences.

[Primer §9](https://www.w3.org/TR/owl2-primer/#OWL_2_DL_and_OWL_2_Full) · [Primer §10.1](https://www.w3.org/TR/owl2-primer/#OWL_2_EL) · [Primer §10.2](https://www.w3.org/TR/owl2-primer/#OWL_2_QL) · [Primer §10.3](https://www.w3.org/TR/owl2-primer/#OWL_2_RL) · [Primer §11](https://www.w3.org/TR/owl2-primer/#OWL_Tools) · [OWL 2 Profiles](https://www.w3.org/TR/owl2-profiles/) · [RDF-Based Semantics](https://www.w3.org/TR/owl2-rdf-based-semantics/) · [ROBOT profile validation](https://robot.obolibrary.org/validate-profile.html)

---

[← Previous · 10.2. Reuse a model for observations](10b-observations.md) · [Next · Stage 2 assessment · Repair an ontology →](11b-repair.md)
