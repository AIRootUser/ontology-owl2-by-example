# 3. Build your first OWL 2 model

[简体中文](../zh-CN/03-owl.md) · [Contents](../../README.md)

Open [ontology.ttl](../../examples/tool-library/ontology.ttl) and [data.ttl](../../examples/tool-library/data.ttl) side by side. The first file defines vocabulary and axioms, and the second states facts about particular objects. Both can be loaded into one graph for this exercise.

| OWL or RDFS term | Meaning in this example |
| --- | --- |
| `rdfs:subClassOf` | Every power tool is a tool |
| `owl:inverseOf` | If the drill is kept at East Site, East Site stores the drill |
| `rdfs:domain` and `rdfs:range` | A `keptAt` subject is a Tool and its object is a Site |
| `owl:equivalentClass` | The class definition works in both directions |
| `owl:disjointWith` | No individual can belong to both Tool and Site |

The model defines Stored Tool as the intersection of Tool and the class of things with at least one `keptAt` link to a Site. In Manchester syntax the expression reads:

~~~text
Tool and (keptAt some Site)
~~~

The data supplies both ingredients for the drill. It is a Power Tool, hence a Tool, and the recorded East Site is a Site. A reasoner can infer that the drill belongs to Stored Tool. Conversely, asserting that something is a Stored Tool implies that it is a Tool and has some site, even if the file contains no named site for it.

Domain and range infer types. Suppose someone asserts `lib:ladder lib:keptAt lib:drill`. The range implies the drill is a Site. The drill is already a Tool by subclass reasoning. Since those classes are disjoint, the combined ontology is inconsistent. Without that axiom, both types could coexist.

**Exercise.** If you replace `owl:equivalentClass` with `rdfs:subClassOf` on Stored Tool, does the original data still entail that the drill is a Stored Tool?

**Check.** The restriction becomes necessary for members of Stored Tool. Matching the restriction would no longer be sufficient to infer membership.

[Next · Reason with incomplete information](04-reasoning.md) · [W3C OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/)
