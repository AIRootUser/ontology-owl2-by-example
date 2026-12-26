# Reading an unfamiliar ontology project

[简体中文](../../zh-CN/book/field-guide.md) · [Learning path](../../../README.md) · [Glossary](reference.md)

Choose a stop by the question you have. Read one small file or function, change one premise locally and explain the outcome. The local exercises work without visiting the links. Each source link identifies a specific revision so you can follow the same lines. Use the [course dependencies](../../../requirements.txt). No development builds of these projects are required.

## After Stage 1 · Follow the object

<a name="observation"></a>

### 1 · W3C Spatial Data on the Web · Why identify an event?

Trace [two barometer observations](https://github.com/w3c/sdw/blob/7bd73ac1f7e19a252db2f68a6c0d6f96c0094687/ssn/integrated/examples/iphone_barometer-sosa.ttl#L20-L53) back to the same sensor. They share a device and a feature of interest while keeping separate results and times. The second observation also illustrates how to represent a result as a resource. Your starting node determines which context you can preserve.

Revisit [Chapter 5](05-design-method.md). How would you represent one person borrowing an item twice? A single binary edge collapses the visits. Submit a sketch with two event IDs and try the same test with [battery readings](10b-observations.md). Knowing how to read an RDF triple is enough to start.

## Stage 2 · Trace a symptom to an axiom

<a name="repair"></a>

### 2 · OBO Academy · Why did a class move to the bottom?

Read the [disjointness tutorial](https://github.com/OBOAcademy/obook/blob/adb7b803f30d79e47ceb42f40f4c9778dab404bb/docs/tutorial/disjointness.md#L14-L44). Look for the new disjointness axiom, two existing subclass links and Nothing in the inferred hierarchy. Borrow the method of tracing a conflict. Decisions about biological categories remain with domain experts.

Circle three relevant axioms in the [repair assignment](11b-repair.md). Removing disjointness can make a bench possible again, but A will fail. Keeping that commitment and modeling location as a relation repairs the example. Explain which domain decision you preserved.

### 3 · OWLAPI · Why ask three separate questions?

Find `isConsistent`, `isSatisfiable` and `isEntailed` in the [OWLReasoner interface](https://github.com/owlcs/owlapi/blob/dee53400f3da0fe009bd50af1285b28095fa5178/api/src/main/java/org/semanticweb/owlapi/reasoner/OWLReasoner.java#L367-L458). The first asks about the ontology, the second takes a class expression and the third can take an axiom. OWLAPI supplies the interface. HermiT answers the questions here.

Locate B, E and F in the [checker](../../../examples/model-clinic/CheckRepair.java). B asks if a bench is possible. E checks the general sufficient condition. F concerns just one drill. Asserting the drill's type directly can satisfy F while E still fails. Test the rule as well as its examples.

<a name="closure"></a>

### 4 · OWL-RL · When can a query see inferred edges?

Read the [rule loop in Closure.py](https://github.com/RDFLib/OWL-RL/blob/17c8bc4af6f76aa048d702e72ff56e706b176a61/owlrl/Closure.py#L307-L333). Each pass visits triples, collects new ones and adds them to a destination graph. Further passes can use new conclusions as premises.

Find `expand` between two queries in the [quick lab](../../../examples/tool-library/run.py). Sketch a drill that is a power tool, a power tool hierarchy under Tool and Tool under Asset. Mark the asserted edges. Materializing rules can change the graph available to a plain query. Testing satisfiability of arbitrary DL expressions requires a reasoner with the relevant support.

## Stage 3 · Trace a result back to execution

<a name="query"></a>

### 5 · RDFLib · What does one result row represent?

Read the [local graph query example](https://github.com/RDFLib/rdflib/blob/4cbe65507412fd8fde82453b2acbd63e0d2ed4ed/examples/sparql_query_example.py#L24-L36). It loads a graph, iterates over results and reads a value by variable name. The query projects only the person known. If two people know Jo, Jo can appear twice.

Try the [tag diagnostic](../../../examples/loans/fanout.rq). Replace the person with a loan and the two sources with two tags. Explain four rows for two events. If computing revenue, aggregate at the invoice level before joining display information. Deduplicating equal amounts would lose a payment when two invoices have the same total.

<a name="validation"></a>

### 6 · pySHACL · Why are there three return values?

Inspect the [two-file call](https://github.com/RDFLib/pySHACL/blob/e1967ac1222045f4d66b6bbb61d27a91ac26ca37/examples/two_file_example.py#L67-L76). It returns conformance, a structured report and human-readable text. The example asks for RDFS inference and a serialized report graph. Serialized data needs parsing before you can traverse it as an RDFLib graph.

Compare `check_shapes` in the [loan checker](../../../examples/loans/check.py). We turn off additional pre-inference and traverse the graph directly. Removing L3's type should give a focus of L3 with no path. Before switching to inferred input, list which missing facts a reasoner could supply.

<a name="verify"></a>

### 7 · ROBOT · How should a data issue fail a build?

Read the [verify documentation](https://robot.obolibrary.org/verify.html) and the [failure branch](https://github.com/ontodev/robot/blob/37d514d2ac8970b6ce7b9f5cfe83ba08dc97e9d8/robot-command/src/main/java/org/obolibrary/robot/VerifyCommand.java#L127-L141). A useful convention is to return only violations. By default any resulting rows fail the command. A query listing all valid tools would therefore treat ordinary records as violations.

Find loans with a checkout time and no tool. Predict the original answer and then remove the tool edge from L1.

~~~sparql
PREFIX : <https://example.org/loans#>
SELECT ?loan WHERE {
  ?loan :out ?time .
  FILTER NOT EXISTS { ?loan :tool ?tool }
}
~~~

<details>
<summary>Answer and limits</summary>

Expect zero rows on the original snapshot and L1 after removal. The query only sees records with a checkout time. It misses records that also lack that field. Combine the targets and constraints in Lesson 13.3 with batch reconciliation to distinguish missing fields, missed targets and missing records. The exercise adopts ROBOT's convention and uses RDFLib on the raw graph.

</details>

## Read an eighth project

Start with one question. Record the revision and source location, phrase the question in your own words, sketch the smallest input, change one premise and identify a situation where the conclusion would fail. When [contributing](../../../CONTRIBUTING.md), update both languages and include observed results.
