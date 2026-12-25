# 4. Reason with incomplete information

[简体中文](../zh-CN/04-reasoning.md) · [Contents](../../README.md)

Under the **open-world assumption**, missing information can remain unknown. If a mallet has no recorded site, the ontology may allow worlds where it has a site and worlds where it does not. An **entailment** is true in every interpretation that satisfies the axioms. A **consistent** ontology has at least one such interpretation.

OWL also makes no general **unique-name assumption**. Different IRIs can denote the same individual. If two site records must denote different places, assert `owl:differentFrom`. If they really identify the same place, `owl:sameAs` makes all facts about either apply to both, so use it only for genuine identity.

| Statement about a property | What follows |
| --- | --- |
| `keptAt some Site` | At least one filler exists and is a Site |
| `keptAt only Site` | All fillers are Sites, and there may be zero fillers |
| At most one `keptAt` filler | Two named fillers would have to denote the same individual |
| At most one filler, two fillers, and the two are different | The assertions are inconsistent |

A class can be unsatisfiable and still leave the ontology consistent. Imagine a class defined as both Tool and Site. Their disjointness forces that class to be empty. Adding an individual to the empty class makes the ontology inconsistent.

OWL 2 DL uses Direct Semantics for ontologies meeting its structural restrictions. OWL 2 Full uses RDF-Based Semantics over RDF graphs. EL, QL, and RL are restricted profiles designed for different computational workloads.

| Profile | Typical reason to start here |
| --- | --- |
| EL | Classifying large vocabularies with many existential restrictions |
| QL | Querying large bodies of instance data through query rewriting |
| RL | Applying rules to RDF triples to make certain consequences explicit |

The command-line lab applies OWL RL rules. Processing a graph with those rules does not certify its conformance to the OWL 2 RL profile. The Stored Tool equivalence in this course includes an existential on its defining side. The lab can classify tools with an existing site link, while only the OWL semantics in a suitable DL reasoner account for the full definition in both directions.

**Exercise.** A hammer has one recorded site and no local record for an asset code. Does an OWL axiom requiring one code necessarily make the ontology inconsistent?

**Check.** No. OWL can satisfy the axiom with a value that is absent from the file. SHACL can require the value to be present in the submitted graph.

[Next · Query and validate](05-query-validation.md) · [W3C Direct Semantics](https://www.w3.org/TR/owl2-direct-semantics/) · [W3C OWL 2 Profiles](https://www.w3.org/TR/owl2-profiles/)
