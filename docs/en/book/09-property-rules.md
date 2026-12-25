# 9. Design property chains and identity rules

[简体中文](../../zh-CN/book/09-property-rules.md) · [Learning path](../../../README.md)

A property describes a set of ordered pairs. Advanced property axioms describe how edges constrain one another across the domain. Ask which new edges must follow, and which combinations your domain rules out.

| Characteristic | Consequence | A test from the library |
| --- | --- | --- |
| Inverse | A —P→ B entails B —Q→ A | “The drill is kept at East Site” gives “East Site stores the drill.” You can also use `inverse stores` as an expression |
| Symmetric | A —P→ B entails B —P→ A | Site adjacency can work both ways. Managing a site does not |
| Asymmetric | A —P→ B rules out B —P→ A | Strict precedence rules out reversal and self-links |
| Transitive | A —P→ B and B —P→ C entail A —P→ C | Region containment can be transitive. Adjacency usually is not |
| Reflexive | Every domain individual has an A —P→ A edge | Use with care. The axiom applies beyond named sites |
| Irreflexive | An A —P→ A edge is forbidden | No site is adjacent to itself. Distinct sites can still be mutually adjacent |
| Functional | Two fills of P for one subject must be the same object or value | A tool can have at most one normal storage site and can have none |
| Inverse-functional | Two subjects sharing an object via P must denote the same person or thing | Think of a truly exclusive locker assignment. This applies to object properties |
| Disjoint properties | One ordered pair cannot participate in both P and Q | Permission and denial for the same access, if the facts describe the same time |

Reflexivity is global. To give just the sites a self-link, use a class axiom such as `Site SubClassOf reachableFrom Self`. OWL 2 DL places limits on the properties used in a `Self` expression and in several of the characteristics above.

## Follow a chain of different edges

~~~turtle
lib:coversTool owl:propertyChainAxiom ( lib:managesSite lib:stores ) .
~~~

If Jo manages East Site and East Site stores the drill, Jo covers the drill. Reversing the list changes how the links must connect. The ontology first uses an inverse axiom to derive that East Site stores the drill, then connects that fact to Jo's management relation. The path does not establish anything about today's availability.

OWL 2 DL requires **simple object properties** for uses such as cardinality, `Self`, functionality, inverse functionality, asymmetry, irreflexivity, and property disjointness. A transitive property and the output of a property chain are common examples of non-simple properties. Avoid imposing `max 1` on `coversTool`. If a coordinator can designate one primary tool, give the designation a separate simple relation and constrain that. If the requirement is a rule about a derived dataset, validate or query that dataset. The global restrictions also govern the regularity of property hierarchies, so use a profile checker on the combined ontology.

## A key derives identity

~~~turtle
lib:Asset owl:hasKey ( lib:issuerCode lib:assetCode ) .
~~~

The asset register and repair system use two names for the drill. Both names are known to be Assets with the same issuer and the same asset code, so the reasoner can identify them. The wrench can use T-101 under a different issuer. The sample also says the wrench and drill are different.

Under Direct Semantics, the key acts on named individuals in the specified class. A composite key requires a shared value for each key property, subject to the additional named-filler condition for object-property keys. It does not require the values to be present in each submitted record and does not make a key property functional. An ingestion system can separately reject duplicates when the operational requirement is to flag those records. Check whether codes ever get reused and what makes an issuer identity stable.

**Exercise.** Give the drill one more normal storage site, West Site. The sample says East Site and West Site are different. What follows? Now consider only the functional property and the two location assertions, without a fact that distinguishes the sites.

**Answer.** With the explicit difference the ontology is inconsistent. With just the functional property and its two assertions, the two names must denote the same place. There is no instruction to pick whichever assertion arrived last.

[Next · Datatypes, annotations, and ontology versions](10-datatypes-metadata.md) · [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) · [OWL 2 Direct Semantics](https://www.w3.org/TR/owl2-direct-semantics/)
