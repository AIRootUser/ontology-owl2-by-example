# 7. Write your first OWL axioms

[简体中文](../../zh-CN/book/07-core-owl.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

Keep [library.ttl](../../../examples/owl2/library.ttl) open. Snippets from this stage use its prefixes. Tools, assets, and sites have the characteristics given by the axioms and assertions you load. The reasoner cannot learn those characteristics from the spelling of a name.

<a name="p-4-2"></a>

## Subclasses, equivalence, and disjointness

~~~turtle
lib:Tool rdfs:subClassOf lib:Asset ;
    owl:disjointWith lib:Site .
lib:PowerTool rdfs:subClassOf lib:Tool .
lib:drill a lib:PowerTool .
~~~

Follow the type and then two subclass links. The drill is a Tool and an Asset. The path does not run backward. A network router can be an Asset without being a Tool. Use `owl:equivalentClass` when the two classes really have the same members. A shared label alone gives no such guarantee across organizations.

<a name="p-4-3"></a>

Disjointness rules out the overlap. If someone assigns the drill to Site, the drill is now required to be in two classes that cannot share a member. This makes the ontology inconsistent. A disjointness rule by itself does not make an arbitrary individual choose one of the classes. Many pairs of classes legitimately overlap.

<a name="p-4-5"></a>

## Subproperties and inverses

```mermaid
flowchart LR
    x["drill"] -->|normallyKeptAt| e["eastSite"]
    x -.->|keptAt| e
    e -.->|stores| x
```

The solid arrow is the input. Cover the dotted arrows and reconstruct them from the two axioms below.

~~~turtle
lib:normallyKeptAt rdfs:subPropertyOf lib:keptAt .
lib:keptAt owl:inverseOf lib:stores .
lib:drill lib:normallyKeptAt lib:eastSite .
~~~

The subproperty axiom entails `lib:drill lib:keptAt lib:eastSite`. The inverse axiom then entails `lib:eastSite lib:stores lib:drill`. A subproperty keeps the direction and generalizes the relation. An inverse changes direction. “Kept there” alone does not establish “normally kept there.” If two property names really express the same relation, `owl:equivalentProperty` states inclusion in both directions. Subproperty and equivalent-property axioms are also available for data properties.

<a name="p-4-6"></a>

## Domain and range can supply types

Give `keptAt` a domain of Tool and a range of Site. If someone adds “Q is kept at P” without declaring either type, the reasoner infers the types from the relation. An incorrect link might simply yield unexpected types. It causes a contradiction when other axioms forbid those types.

Two separate domain axioms mean **both** domains apply. Declaring Tool and Loan as domains for one property classifies a subject using that property as both. To allow either, describe a union or use distinct properties according to the meaning you intend. The same applies to multiple ranges. If a submission must explicitly provide correct types, validate its graph and decide whether to include inferences before validation.

<a name="p-4-7"></a>

## Positive facts, negative facts, and identity

“Is a power tool,” “is at East Site,” and “has code T-101” are positive assertions. Failing to find a triple leaves its truth undecided in the ontology. To say explicitly that loan 17 did not involve the wrench, state a negative object property assertion. It excludes exactly that subject-property-object combination.

~~~turtle
[] a owl:NegativePropertyAssertion ;
    owl:sourceIndividual lib:loan17 ;
    owl:assertionProperty lib:forTool ;
    owl:targetIndividual lib:wrench .
~~~

A data property negative assertion uses `owl:targetValue` with a literal, for example to rule out an incorrect code. A positive assertion for the exact same combination makes the ontology inconsistent.

If two names describe the same physical item, `owl:sameAs` identifies the individual and its facts apply to either name. If two items merely share a model, link them to that model. Use `owl:differentFrom` when two individuals are known to be distinct. For a set of inventory states with pairwise distinct meanings, use `owl:AllDifferent` with `owl:distinctMembers`.

<a name="p-4-8"></a>

## Choose the literal form that carries the meaning

The leading zeros in asset code `"001"` can be significant. The number 1 expresses a numeric value instead. A data property range can use `xsd:string`, `xsd:integer`, or other data ranges. A range constrains the possible values of a property. Parse the incoming text according to the source conventions separately. An explicit typed literal can be written as `"12"^^xsd:integer`. A language label uses a tag such as `@en`.

**Exercise.** Add a `keptAt` link from an untyped `lib:spare` to East Site. Which types follow? What if the spare was already asserted to be a Site?

<details>
<summary>Show a hint</summary>

Look up the domain of `keptAt`, then the relationship between Tool and Site.

</details>

<details>
<summary>Check your reasoning</summary>

The domain yields Tool. Power Tool needs more evidence. With existing Site membership, the Tool–Site disjointness leaves no interpretation satisfying all the assertions.

</details>

<a name="probe"></a>

## Ask the reasoner about your own file

You can continue on paper. To run the experiments, create `study/` in [Chapter 6](06-rdf-to-owl.md#desk), install [JDK 17](https://adoptium.net/temurin/releases/?version=17) and download `robot.jar` from the Assets of [ROBOT 1.9.11](https://github.com/ontodev/robot/releases/tag/v1.9.11) into `study/robot.jar`. This is the version used by the course tests. Reactivate Python in a new terminal. Check Java, the compiler and the download. The last line should be `True`. If it is `False`, verify the version and file before running the Java exercises.

~~~sh
java -version
javac -version
python -c "import hashlib; print(hashlib.file_digest(open('study/robot.jar','rb'),'sha256').hexdigest() == '53cd275c8e4c0dad1fc2c1c34174876795cd7d6b6926e1444adcbb0cb3c7ab26')"
~~~

In Chapters 7–11 the probe reads `study/library.ttl`, your copy of the full example. The last three words are subject, question and object. Use `a` for membership, `same` for identity or an object property for a relationship. Names are case-sensitive. Omit `lib:`.

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl drill a Tool
java -cp study/robot.jar examples/Probe.java study/library.ttl loan17 forTool wrench
java -cp study/robot.jar examples/Probe.java study/library.ttl futureLoan forTool wrench
~~~

Expect `YES`, `NO` and `UNKNOWN` in order. The second claim has an explicit negative assertion. The third refers to a different loan and lacks evidence either way. The [probe](../../../examples/Probe.java) checks OWL 2 DL structure and consistency before asking both the positive and negative questions. For `INCONSISTENT` undo the conflicting change first. Misspelled names get a separate error. If Java cannot find the source file, return to the repository root. If it cannot find OWLAPI, check the jar name and location.

### Check your first prediction

Open the [full lab checklist](../../../examples/owl2/README.md#english). Predict whether the drill remains a Tool if the Power Tool subclass axiom is removed. Try the first snippet on its own, then consider the full file.

<details>
<summary>Compare the two inputs</summary>

The isolated snippet has no other evidence. In the full file the normal site implies `keptAt`, whose domain entails Tool. The range of `loan17 forTool drill` gives a third route. Delete the subclass line under `lib:PowerTool a owl:Class ;` in the copy, together with the final block starting at `[] a owl:Axiom`, which annotates that same axiom. The first probe still returns YES. Remove the drill's `normallyKeptAt` line and loan17's `forTool` line as well. Only now does it return UNKNOWN. Restore the three lines and annotation. A correct result alone cannot identify its proof.

</details>

[Primer §4.2](https://www.w3.org/TR/owl2-primer/#Class_Hierarchies) · [Primer §4.3](https://www.w3.org/TR/owl2-primer/#Class_Disjointness) · [Primer §4.5](https://www.w3.org/TR/owl2-primer/#Property_Hierarchies) · [Primer §4.6](https://www.w3.org/TR/owl2-primer/#Domain_and_Range_Restrictions) · [Primer §4.7](https://www.w3.org/TR/owl2-primer/#Equality_and_Inequality_of_Individuals) · [Primer §4.8](https://www.w3.org/TR/owl2-primer/#Datatypes) · [OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/)

---

[← Previous · 6.2. When two catalogs say “drill”](06b-catalogs.md) · [Next · 8.1. Combine classes to select tools →](08-class-expressions.md)
