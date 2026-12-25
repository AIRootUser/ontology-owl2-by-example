# 7. Write your first OWL axioms

[简体中文](../../zh-CN/book/07-core-owl.md) · [Learning path](../../../README.md)

Keep [library.ttl](../../../examples/owl2/library.ttl) open. Snippets from this stage use its prefixes. Tools, assets, and sites have the characteristics given by the axioms and assertions you load. The reasoner cannot learn those characteristics from the spelling of a name.

## Subclasses, equivalence, and disjointness

~~~turtle
lib:Tool rdfs:subClassOf lib:Asset ;
    owl:disjointWith lib:Site .
lib:PowerTool rdfs:subClassOf lib:Tool .
lib:drill a lib:PowerTool .
~~~

Follow the type and then two subclass links. The drill is a Tool and an Asset. The path does not run backward. A network router can be an Asset without being a Tool. Use `owl:equivalentClass` when the two classes really have the same members. A shared label alone gives no such guarantee across organizations.

Disjointness rules out the overlap. If someone assigns the drill to Site, the drill is now required to be in two classes that cannot share a member. This makes the ontology inconsistent. A disjointness rule by itself does not make an arbitrary individual choose one of the classes. Many pairs of classes legitimately overlap.

## Subproperties and inverses

~~~turtle
lib:normallyKeptAt rdfs:subPropertyOf lib:keptAt .
lib:keptAt owl:inverseOf lib:stores .
lib:drill lib:normallyKeptAt lib:eastSite .
~~~

The subproperty axiom entails `lib:drill lib:keptAt lib:eastSite`. The inverse axiom then entails `lib:eastSite lib:stores lib:drill`. A subproperty keeps the direction and generalizes the relation. An inverse changes direction. “Kept there” alone does not establish “normally kept there.” If two property names really express the same relation, `owl:equivalentProperty` states inclusion in both directions. Subproperty and equivalent-property axioms are also available for data properties.

## Domain and range can supply types

Give `keptAt` a domain of Tool and a range of Site. If someone adds “Q is kept at P” without declaring either type, the reasoner infers the types from the relation. An incorrect link might simply yield unexpected types. It causes a contradiction when other axioms forbid those types.

Two separate domain axioms mean **both** domains apply. Declaring Tool and Loan as domains for one property classifies a subject using that property as both. To allow either, describe a union or use distinct properties according to the meaning you intend. The same applies to multiple ranges. If a submission must explicitly provide correct types, validate its graph and decide whether to include inferences before validation.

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

## Choose the literal form that carries the meaning

The leading zeros in asset code `"001"` can be significant. The number 1 expresses a numeric value instead. A data property range can use `xsd:string`, `xsd:integer`, or other data ranges. A range constrains the possible values of a property. Parse the incoming text according to the source conventions separately. An explicit typed literal can be written as `"12"^^xsd:integer`. A language label uses a tag such as `@en`.

**Exercise.** Add a `keptAt` link from an untyped `lib:spare` to East Site. Which types follow? What if the spare was already asserted to be a Site?

**Answer.** The domain yields Tool. Power Tool needs more evidence. With existing Site membership, the Tool–Site disjointness leaves no interpretation satisfying all the assertions.

[Next · Define classes using combinations and restrictions](08-class-expressions.md) · [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) · [OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/)
