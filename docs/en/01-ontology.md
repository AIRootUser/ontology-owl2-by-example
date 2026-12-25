# 1. What an ontology models

[简体中文](../zh-CN/01-ontology.md) · [Contents](../../README.md)

A community tool library keeps a drill and a ladder at East Site. A spreadsheet can record both assets. An ontology supplies a vocabulary with explicit meanings. If the drill is a power tool and every power tool is a tool, a system that interprets those statements can conclude that the drill is also a tool.

Start by writing **competency questions**, the questions that your model should help answer. Record a representative answer before designing the vocabulary.

| Question | Expected answer | Modeling decision |
| --- | --- | --- |
| Which tools does East Site store? | Drill and ladder | Link each tool to its site and define the inverse relation |
| Is the drill a tool? | Yes | Make Power Tool a subclass of Tool |
| Does every submitted tool record show an asset code? | Yes for the base records | Define a SHACL rule for the submission |

A **class** describes a set, such as Tool. An **individual** is a particular entity, such as the drill with code T-101. An **object property** connects individuals, such as a drill and a site. A **data property** connects an individual to a value, such as the string `"T-101"`.

A taxonomy organizes concepts in a hierarchy. An ontology can also describe relations and state axioms about them. A knowledge graph can hold records that use the vocabulary. A relational database can still hold the original inventory.

**Exercise.** Would you represent T-102 as a class, an individual, or a literal? What about the ladder itself?

**Check.** The code is a string literal. The ladder is an individual that belongs to the Tool class.

[Next · Read and write RDF](02-rdf.md) · [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/)
