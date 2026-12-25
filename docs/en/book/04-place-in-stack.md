# 4. Put the ontology in a system

[简体中文](../../zh-CN/book/04-place-in-stack.md) · [Learning path](../../../README.md)

The library receives a submission saying that T-107 is a power tool kept at East Site. The asset code is missing. Follow that one record through the system and you can see where each technology fits.

| Job | Example | Typical technology |
| --- | --- | --- |
| Describe vocabulary | Say every power tool is a tool | RDFS, OWL |
| Represent facts | Link T-107, its type, and its storage site using shared identifiers | RDF |
| Infer facts | Derive that T-107 is a tool | OWL reasoner or suitable rule engine |
| Query facts | Find tools and their sites in the graph | SPARQL |
| Validate the submission | Require a string asset code | SHACL or application validation |
| Record a transaction | Lock the item and create one loan even under concurrent requests | Database and application service |

RDF is a graph data model. Turtle and RDF/XML are ways to write a graph down. RDFS supplies basic vocabulary for class and property hierarchies, domains, and ranges. OWL adds richer logical axioms such as equivalence, disjointness, existence restrictions, and property chains. SPARQL queries an RDF dataset. Which inferred facts it can see depends on materialization or the entailment regime provided by the environment.

A knowledge graph is usually the network of identifiable facts you can traverse or query. The edge from T-107 to East Site is part of that network. The meaning of “kept at” and its relationship to “stores” belong to the ontology. They can live in separate files or in a single RDF graph. Source records can stay in a database, with a mapping layer assigning shared identifiers and vocabulary.

## How a missing code can pass one check and fail another

Suppose an OWL axiom requires every Tool to have an asset code. There can be an interpretation in which a code exists for T-107 even though the submitted file omits it. Now apply a SHACL shape requiring `minCount 1` to the submission graph. The check counts the available values in that graph and reports zero. One exercise looks for possible interpretations of axioms, while the other checks a specific dataset against its submission requirements.

Validation can also change when you change the input graph. If you materialize inferences before validation, the shape may select more focus nodes or see more relationships. Decide whether you are validating the submitted graph or an enriched view of it. The command-line lab tells you which files it loads and when it adds inferences.

## When a lightweight vocabulary is enough

A navigation menu for powered and manual equipment may only need well-maintained terms and a hierarchy. If you need alternative labels, concept mappings, or links for navigation, explore SKOS. An OWL model earns its keep when you need to classify things from multiple facts or detect incompatible axioms across teams.

A relational database can enforce keys and handle transactions. When there is an explicit completeness guarantee, an application can use a missing SQL row as evidence of absence. That guarantee needs a scope, for example a specific data source, interval, and refresh point. A graph drawn from open sources has a different contract.

**Exercise.** Who should answer “Which tool has no open loan at 2 p.m. and has been borrowed more than five times in the last six months?”

**Answer.** Use the operational database or query a well-defined dataset for time, completeness, and counts. An ontology can align terms such as Loan, Return, and Tool and help discover the assets to consider.

[Next · Design an ontology you can test](05-design-method.md) · [RDF 1.1 Primer](https://www.w3.org/TR/rdf11-primer/) · [W3C SHACL](https://www.w3.org/TR/shacl/)
