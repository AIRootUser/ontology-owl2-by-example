# Glossary and reading list

[简体中文](../../zh-CN/book/reference.md) · [Learning path](../../../README.md)

| Term | 中文 | Meaning in the lab |
| --- | --- | --- |
| Ontology | 本体 | The vocabulary and formal statements about the tool library |
| IRI | 国际化资源标识符 | The full identifier behind a name such as `lib:drill` |
| Triple | 三元组 | An RDF statement with subject, predicate, and object |
| Class / individual | 类 / 个体 | Tool is a class, and the drill is an individual |
| Object property / data property | 对象属性 / 数据属性 | `keptAt` connects resources, and `assetCode` links a resource to a literal |
| Axiom / entailment | 公理 / 蕴涵 | A statement in the ontology and a consequence that must hold if the axioms hold |
| Reasoner | 推理机 | Software that computes consequences or checks consistency |
| Shape | 形状 | A SHACL resource that describes validation conditions |
| Class expression | 类表达式 | A description of a set, such as tools kept at some site |
| Asserted / inferred | 显式断言 / 推断 | A stated fact and a fact that follows from the loaded axioms |
| Open-world assumption | 开放世界假设 | A missing statement may leave both possibilities open |
| Satisfiability / consistency | 可满足性 / 一致性 | Whether a class can have an instance, and whether the whole ontology can have a model |
| Property chain | 属性链 | A path such as manages Site then stores Tool, which entails a coverage relation |
| Qualified cardinality | 限定基数 | A count of distinct fillers of a specified class |
| Key | 键 | Shared key values can entail identity for named instances of a class |
| Import closure | 导入闭包 | The ontology together with its direct and transitive imports |
| Profile | 语言子集 | A restricted group of OWL 2 constructs such as EL, QL, or RL |
| Focus node | 焦点节点 | The node a SHACL shape evaluates |
| Concept scheme | 概念体系 | A set of concepts organized for a vocabulary and available for mapping |
| Observation | 观测 | An act of measuring or determining a property of a feature |
| Solution mapping | 解映射 | One binding of query variables to RDF terms. Different bindings can project to equal rows |
| Target | 校验目标 | Selects nodes to be checked against a shape |
| Regression test | 回归测试 | Checks previously expected behavior after a change |

[Seven guided source readings with local exercises](field-guide.md)

<a name="p-12"></a>

## Read in this order

1. Start with the RDF data model and the Turtle notation. [RDF 1.1 Primer](https://www.w3.org/TR/rdf11-primer/) · [Turtle](https://www.w3.org/TR/turtle/)
2. Read the OWL introduction, then use the overview as an index to the specification suite. [OWL 2 Primer (Second Edition)](https://www.w3.org/TR/owl2-primer/) · [OWL 2 Document Overview](https://www.w3.org/TR/owl2-overview/)
3. Look up the exact meaning of axioms and which features a profile permits. [OWL 2 Structural Specification](https://www.w3.org/TR/owl2-syntax/) · [Direct Semantics](https://www.w3.org/TR/owl2-direct-semantics/) · [RDF-Based Semantics](https://www.w3.org/TR/owl2-rdf-based-semantics/) · [OWL 2 Profiles](https://www.w3.org/TR/owl2-profiles/)
4. Work through graph patterns and validation constraints. [SPARQL 1.1 Query Language](https://www.w3.org/TR/sparql11-query/) · [SHACL](https://www.w3.org/TR/shacl/)

## Other hands-on material

- A broader introductory course with slides and exercises. [Ontologies 101](https://github.com/OHSUBD2K/BDK14-Ontologies-101)
- A Protégé course with biological examples. [Gene Ontology Protégé tutorial](https://github.com/geneontology/protege-tutorial)
- A browser-based retail example covering RDF through SHACL. [Ontology Basics](https://github.com/rongali-naidu/ontology-basics)
