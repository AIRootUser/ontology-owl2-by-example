# 6. Write the meaning as RDF

[简体中文](../../zh-CN/book/06-rdf-to-owl.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

It's time to write a file. Start with four statements you can draw as arrows. This uses the original small tool library, and the next chapter introduces the expanded [OWL 2 example](../../../examples/owl2/library.ttl).

```mermaid
flowchart LR
    x["lib:drill"] -->|a| p["lib:PowerTool"]
    p -->|rdfs:subClassOf| t["lib:Tool"]
    x -->|lib:keptAt| e["lib:eastSite"]
    x -->|lib:assetCode| v["T-101"]
```

Trace each arrow before reading the code. The second starts at a class. The last ends in text.

~~~turtle
@prefix lib: <https://example.org/tool-library#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

lib:drill a lib:PowerTool .
lib:PowerTool rdfs:subClassOf lib:Tool .
lib:drill lib:keptAt lib:eastSite .
lib:drill lib:assetCode "T-101" .
~~~

In an RDF triple, the arrow starts at the subject, follows the predicate, and ends at the object. Turtle's `a` is short for `rdf:type`. The first statement types an individual. The second describes a relationship between two classes. It is legal in RDF to use Power Tool as a subject because the class has an identifier too. Interpreting the statements still requires distinguishing a member from a subclass.

The last two objects have different forms. `lib:eastSite` stands for a resource IRI, so another statement can use it as a subject. `"East Site"@en` is a literal with a language tag. `12` in Turtle denotes an integer and differs from the string `"12"`.

## Prefixes, IRIs, and display names

A prefix is a local abbreviation. If you rename `lib:` to `ex:` everywhere in a file and preserve its expansion, the full identifiers remain the same. If two files use `lib:Tool` with different namespace values, they denote different resources. Check the prefix before copying a snippet between examples.

Give East Site an IRI if you want other files to refer to that place. Use `rdfs:label` for names people can read. A **blank node** is available for a resource without a global name. Two separate occurrences of `[ ... ]` introduce two separate blank nodes. Inside OWL-in-RDF they are often used to assemble expressions.

~~~
lib:drill → keptAt → lib:eastSite
lib:drill → assetCode → "T-101"
lib:eastSite → label → "East Site"@en
~~~

## Read the abbreviations

A semicolon repeats the current subject. A comma repeats the current subject and predicate. This excerpt has one subject and three triples, including one for each language label.

~~~turtle
lib:drill a lib:PowerTool ;
    rdfs:label "Drill"@en, "电钻"@zh .
~~~

Parentheses represent an RDF list. In later chapters lists assemble the pieces of an intersection or the steps of a property chain. The order of a chain determines which relation you travel first. The order of ingredients in a class intersection does not change what belongs to it.

<a name="p-1-2"></a>

## The same OWL axiom in different syntaxes

| Syntax | How it expresses the subclass relation | Typical use |
| --- | --- | --- |
| Turtle | `lib:PowerTool rdfs:subClassOf lib:Tool .` | Read or exchange an RDF graph |
| OWL Functional-Style | `SubClassOf(lib:PowerTool lib:Tool)` | Read a specification or see axiom structure |
| Manchester | `SubClassOf: lib:Tool` in the frame `Class: lib:PowerTool` | Read and edit classes and restrictions |
| RDF/XML | XML serialization of the RDF graph containing `rdfs:subClassOf` | Required exchange syntax for conformant OWL 2 tools |
| OWL/XML | OWL-specific XML elements representing the `SubClassOf` axiom | Structured OWL exchange |

An OWL expression often occupies several RDF triples. A restriction can encode the node that represents the restriction, the property under consideration, and the class of possible fillers. A parser can load these triples into a graph. A reasoner that supports their OWL meaning can draw conclusions from them as a unit.

**Exercise.** State that the ladder is a tool kept at East Site. Decide whether this tells you that it is a power tool.

<details>
<summary>Show a hint</summary>

Use `a` for membership and `keptAt` between resources. Then check the direction of the class hierarchy.

</details>

<details>
<summary>Worked answer</summary>

Write `lib:ladder a lib:Tool ; lib:keptAt lib:eastSite .`. The subclass axiom we supplied goes from Power Tool to Tool. It cannot classify the ladder as a power tool. Classification as a Stored Tool depends on whether you loaded its definition.

</details>

## Expand the prefix before changing examples

The small lab expands `lib:drill` to `https://example.org/tool-library#drill`. The full example expands it to `https://example.org/ontology-course/library#drill`. These are different IRIs. The labs run separately. Similar names alone establish no identity. Check `@prefix` before copying statements.

[Primer §1.2](https://www.w3.org/TR/owl2-primer/#OWL_Syntaxes) · [RDF 1.1 Concepts](https://www.w3.org/TR/rdf11-concepts/) · [Turtle](https://www.w3.org/TR/turtle/)

---

[← Previous · 5. Design an ontology you can test](05-design-method.md) · [Next · 6.2. When two catalogs say “drill” →](06b-catalogs.md)
