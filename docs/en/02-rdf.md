# 2. Read and write RDF

[简体中文](../zh-CN/02-rdf.md) · [Contents](../../README.md)

An RDF triple has a subject, predicate, and object. Think of a labeled arrow from the subject to the object. Below, one arrow goes from the drill to East Site and another goes from the drill to a string value.

~~~turtle
@prefix lib: <https://example.org/tool-library#> .

lib:drill lib:keptAt lib:eastSite .
lib:drill lib:assetCode "T-101" .
~~~

Turtle is a way to write an RDF graph. The prefix abbreviates an IRI, so `lib:drill` expands to `https://example.org/tool-library#drill`. The IRI identifies the drill in this exercise. Labels make entities easier to read and can change without changing identity.

~~~turtle
@prefix lib: <https://example.org/tool-library#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

lib:drill a lib:PowerTool ;
    rdfs:label "drill"@en, "电钻"@zh ;
    lib:assetCode "T-101" .
~~~

Here `a` abbreviates `rdf:type`, a semicolon keeps the same subject, and a comma keeps both the subject and predicate. The labels are language-tagged literals. A blank node can represent an unnamed resource. You will encounter one as part of a class expression in the next chapter.

~~~mermaid
flowchart LR
    drill["lib:drill"] -->|rdf:type| power["lib:PowerTool"]
    drill -->|lib:keptAt| site["lib:eastSite"]
    drill -->|lib:assetCode| code["T-101"]
~~~

**Exercise.** Count the triples in the second snippet and add a French label.

**Check.** There are four triples before the addition. Add `"perceuse"@fr` to the comma-separated list to create a fifth.

[Next · Build your first OWL 2 model](03-owl.md) · [W3C RDF 1.1 Primer](https://www.w3.org/TR/rdf11-primer/) · [W3C Turtle](https://www.w3.org/TR/turtle/)
