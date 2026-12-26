# 10. Datatypes, annotations, and ontology versions

[简体中文](../../zh-CN/book/10-datatypes-metadata.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

The library wants to classify loans planned for 1 through 24 whole hours as short loans. Decide who supplies the duration, how units are normalized, and whether the upper endpoint is included. OWL can classify an individual from that normalized value. Compute the elapsed time from two timestamps in the data pipeline or source system.

<a name="p-7"></a>

## Values, data ranges, and restrictions on individuals

```mermaid
flowchart LR
    h["Planned hours"] --> a["12 hours"]
    h --> b["25 hours"]
    a --> c["A qualifying value exists"]
    b --> d["This value lies outside"]
    c --> e["ShortLoan follows"]
    d --> f["Could another value qualify?"]
```

A datatype gives you a set of values such as the integers. A facet selects values from that set. Applied together, `minInclusive 1` and `maxInclusive 24` keep the integer endpoints. Using an exclusive facet removes the respective endpoint.

~~~turtle
lib:ShortDurationHours a rdfs:Datatype ;
    owl:equivalentClass [
        a rdfs:Datatype ;
        owl:onDatatype xsd:integer ;
        owl:withRestrictions ( [ xsd:minInclusive 1 ] [ xsd:maxInclusive 24 ] )
    ] .
~~~

This definition contains integer values. Short Loan contains individual loan events. The sample defines it as `Loan and (durationHours some ShortDurationHours)`. The value 12 falls in the range, so loan 17 is a Short Loan. The value 25 does not put loan 18 in that class. Since the sample does not make duration functional, that record on its own also fails to prove that loan 18 is outside the class. It might have another duration value.

| Requirement | How to express it |
| --- | --- |
| Use a value within an interval | A datatype restriction with facets supported by the base datatype |
| Allow exactly three status-code values | `DataOneOf` enumerates values. `ObjectOneOf` enumerates individuals |
| Constrain every recorded duration to a range | A data property `only` restriction. Add an existence condition if needed |
| Require a specific value, such as 24 | A data property `value` restriction |
| Allow at most one duration | A functional data property. This constrains values, which can have different lexical forms |
| Require a supplied integer between 1 and 24 | Validate the submission graph's presence, datatype, and boundaries with SHACL or in the application |

You can also take intersections, unions, and complements of data ranges. “1 through 24 or 48 through 72” names a union of two intervals. Check that your tool supports the datatypes and facets involved. Validate units and representations before running a reasoner, particularly when the original file supplies `"12"` as a string.

<a name="p-8-1"></a>

## Document the entity, the axiom, or the whole ontology

An entity annotation may carry a label, synonym, or definition for a reader. An axiom annotation can record the source or rationale for one modeling decision. An ontology annotation describes the whole ontology, for example its title, maintainer, or version description.

In the [sample](../../../examples/owl2/library.ttl), an `owl:Axiom` node points to the source, property, and target of the subclass statement and carries a `sourceNote`. The actual subclass triple stays in the graph. Under Direct Semantics, removing the note does not change class membership. To make a policy affect reasoning, express its logical content as an axiom where appropriate.

<a name="p-8-3"></a>

## Keep declarations, identifiers, and imports separate

- An **entity declaration** specifies the role of an IRI, such as class, named individual, object property, data property, annotation property, or datatype. A declaration of a class supplies no member. Clear declarations also give editors and parsers the intended category.
- An **ontology IRI** identifies an ontology. A **version IRI** identifies one version. Renaming a file need not change either. In the sample, `owl:versionInfo "1.0"` is a label for readers, and `owl:versionIRI` identifies the version.
- A **prefix** abbreviates an IRI. Referencing an external name or adding its prefix does not load that organization's axioms.
- **`owl:imports`** brings axioms from another ontology and its transitive imports into scope. To reproduce results, pin the dependency version and use a local catalog to map its version IRI to a controlled file. Check what is loaded before reasoning.
- **Compatibility metadata** such as `owl:priorVersion`, `owl:backwardCompatibleWith`, and `owl:incompatibleWith` records maintainer claims about versions. Confirm the actual behavior with regression questions, queries, and validation.

**Exercise.** A maintainer removes the disjointness of Tool and Site and marks the release backward-compatible. What test would you run?

<details>
<summary>Show a hint</summary>

Try putting one individual in both formerly disjoint classes in each version.

</details>

<details>
<summary>Check your reasoning</summary>

The old release is inconsistent if an individual is asserted to belong to both classes. The new release may accept it. Run the counterexample on both and inspect whether downstream queries or validation relied on that disjointness.

</details>

<a name="p-8-2"></a>

### Does renaming a file change the dependency?

Two teams may abbreviate the same IRI with `tools:` and `lib:`. Both still refer to the same name. Conversely, with an unchanged file name and prefix, a new import version could introduce a disjointness axiom. Record the ontology IRI, version IRI and the file actually loaded. Compare versions using the overlap test above.

## How can the same 25-hour record lead to three answers?

Start with `study/library.ttl`. For each row return to the original file and repeat one question.

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl loan18 a ShortLoan
~~~

| Edit for loan18 | Answer | Deciding evidence |
| --- | --- | --- |
| Keep 25 | UNKNOWN | Another value is still possible |
| Replace 25 with 24 | YES | The upper endpoint is included |
| Keep 25 and append `lib:loan18 lib:durationHours 1 .` | YES | One qualifying value suffices |
| Keep 25 and append only `lib:durationHours a owl:FunctionalProperty .` | NO | A different qualifying value is impossible |

Combining the last two edits makes the ontology inconsistent. Before declaring functionality ask whether planned and actual hours have been mixed in one field. Writing `"24"` raises another issue. A string conflicts with the property's integer range. Use integer `24` and restore the original file.

[Primer §7](https://www.w3.org/TR/owl2-primer/#Advanced_Use_of_Datatypes) · [Primer §8.1](https://www.w3.org/TR/owl2-primer/#Annotating_Axioms_and_Entities) · [Primer §8.2](https://www.w3.org/TR/owl2-primer/#Ontology_Management) · [Primer §8.3](https://www.w3.org/TR/owl2-primer/#Entity_Declarations) · [OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/)

---

[← Previous · 9. Design property chains and identity rules](09-property-rules.md) · [Next · 10.2. Reuse a model for observations →](10b-observations.md)
