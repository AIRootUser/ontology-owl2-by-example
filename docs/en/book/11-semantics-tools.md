# 11. Choose semantics, profiles, and tools

[简体中文](../../zh-CN/book/11-semantics-tools.md) · [Learning path](../../../README.md)

An RDF parser accepts your Turtle file. There are two more questions to ask. Which structural restrictions does the ontology satisfy? Which reasoning tasks can your chosen tool carry out? The filename suffix alone cannot answer those questions.

## Direct Semantics and RDF-Based Semantics

**OWL 2 DL** imposes global structural restrictions. An ontology that satisfies them can be interpreted with **Direct Semantics**, which gives axioms meaning through individuals, sets, and relations. Standard reasoning tasks such as deciding consistency and class satisfiability are decidable for OWL 2 DL. Actual running time depends on the data and model.

**RDF-Based Semantics** gives meaning to OWL vocabulary over RDF graphs. It permits more flexible metamodeling. **OWL 2 Full** commonly refers to OWL under that broader semantics without the DL structural restrictions. There is no general decision procedure for reasoning over the full language. A DL ontology can also be viewed as an RDF graph and interpreted under RDF-Based Semantics. State the semantics explicitly when comparing a particular conclusion.

Suppose you want Power Tool to be both a class of assets and a catalog entry assigned to an editor. Direct Semantics treats a shared IRI in certain distinct roles separately, a pattern called **punning**. Assigning Jo to the catalog entry does not assign Jo to maintain every member of the class. You can also give the two resources separate IRIs and deliberately model a link between them. In DL, the same IRI cannot be both a class and a datatype, or be reused across object, data, and annotation property types.

## Pick a profile for the actual workload

| Profile | Common fit | Question to ask first |
| --- | --- | --- |
| EL | Classifying large vocabularies built from many intersections and existential restrictions | Do required expressions use features such as arbitrary union, complement, or cardinality that take the ontology outside EL? |
| QL | Rewriting queries over relational instance data | Which queries must work on the data as stored, and are the required axioms supported? |
| RL | Rules applied to RDF graphs, including materialized inference | Does the ontology pass the structural profile, or do you intend to apply a useful subset of rules to a more general graph? |

Before optimizing, demonstrate the required inference on a small example. Then list the features your real ontology uses and validate its profile. The expanded sample uses functionality, a chain, existential definitions, and qualified cardinality. It passes the DL profile check. The original Python lab applies RL rules and verifies selected consequences. A successful rule run does not prove profile conformance or full DL consistency.

## Use a tool that answers the question in front of you

| Question | Tool or check |
| --- | --- |
| What definition was written and what types were inferred? | Inspect the [complete example](../../../examples/owl2/library.ttl) in Protégé |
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

**Check.** Protégé shows the drill is a Stored Tool, but a plain RDFLib query over the original Turtle file finds zero such tools. Where do you look first?

**Answer.** Check the query dataset for inferred facts, the vocabulary's full IRIs, and the property direction. The ontology can be correct even when the original asserted graph does not match the query.

[Start Stage 3 · Build and test an extension](12-capstone.md) · [OWL 2 Profiles](https://www.w3.org/TR/owl2-profiles/) · [RDF-Based Semantics](https://www.w3.org/TR/owl2-rdf-based-semantics/) · [ROBOT profile validation](https://robot.obolibrary.org/validate-profile.html)
