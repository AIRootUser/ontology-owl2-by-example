# 术语表与延伸阅读

[English](../../en/book/reference.md) · [学习路线](../../../README.zh-CN.md)

| 术语 | English | 在案例中的含义 |
| --- | --- | --- |
| 本体 | Ontology | 工具借用库的词汇及关于它的形式化陈述 |
| 国际化资源标识符 | IRI | `lib:drill` 这类简写背后的完整标识符 |
| 三元组 | Triple | 由主语、谓语、宾语构成的 RDF 陈述 |
| 类 / 个体 | Class / individual | 工具是类，具体的电钻是个体 |
| 对象属性 / 数据属性 | Object property / data property | `keptAt` 连接资源，`assetCode` 把资源连接到字面量 |
| 公理 / 蕴涵 | Axiom / entailment | 本体中的陈述，以及公理成立时必然成立的结论 |
| 推理机 | Reasoner | 计算推论或检查一致性的软件 |
| 形状 | Shape | 描述校验条件的 SHACL 资源 |
| 类表达式 | Class expression | 一组对象的描述，如「至少存放在一个服务点的工具」 |
| 显式断言 / 推断 | Asserted / inferred | 直接写出的事实，以及从加载的公理推出的事实 |
| 开放世界假设 | Open-world assumption | 未记录的命题可能仍有正反两种解释 |
| 可满足性 / 一致性 | Satisfiability / consistency | 一个类能否有成员，以及整套公理能否共同成立 |
| 属性链 | Property chain | 沿「管理服务点」「存放工具」走两步，可推出负责范围 |
| 限定基数 | Qualified cardinality | 对某个指定类内、彼此不同的关系对象计数 |
| 键 | Key | 共享键值可推出指定类的两个命名个体相同 |
| 导入闭包 | Import closure | 当前本体及它直接、间接导入的本体 |
| 语言子集 | Profile | 对 OWL 2 表达构造做限制的子集，例如 EL、QL、RL |
| 焦点节点 | Focus node | 一个 SHACL 形状当前检验的节点 |
| 概念体系 | Concept scheme | 整理一组受控概念的词表，可与别的词表建立映射 |
| 观测 | Observation | 一次产生特定结果的测量或判断，保留对象、性质和时间 |
| 解映射 | Solution mapping | 查询变量与具体 RDF 项的一组绑定，多组绑定可能投影成相同的行 |
| 校验目标 | Target | 选出应当接受某个形状检查的节点 |
| 回归测试 | Regression test | 改动后重新验证原本成立的预期行为 |

[七个项目精读与本地练习](field-guide.md)

<a name="p-12"></a>

## 建议阅读顺序

1. 先理解 RDF 数据模型和 Turtle 写法。 [RDF 1.1 入门](https://www.w3.org/TR/rdf11-primer/) · [Turtle 规范](https://www.w3.org/TR/turtle/)
2. 阅读 OWL 入门，再用概览检索各项规范。 [OWL 2 Primer 第二版](https://www.w3.org/TR/owl2-primer/) · [OWL 2 文档概览](https://www.w3.org/TR/owl2-overview/)
3. 查阅公理的准确含义，以及各语言子集允许哪些构造。 [OWL 2 结构规范](https://www.w3.org/TR/owl2-syntax/) · [直接语义](https://www.w3.org/TR/owl2-direct-semantics/) · [基于 RDF 的语义](https://www.w3.org/TR/owl2-rdf-based-semantics/) · [OWL 2 Profiles](https://www.w3.org/TR/owl2-profiles/)
4. 继续练习图模式查询和数据校验。 [SPARQL 1.1 查询语言](https://www.w3.org/TR/sparql11-query/) · [SHACL](https://www.w3.org/TR/shacl/)

## 其他动手材料

- 有课件和练习的通识课程。 [Ontologies 101](https://github.com/OHSUBD2K/BDK14-Ontologies-101)
- 使用生物学示例的 Protégé 教程。 [Gene Ontology Protégé tutorial](https://github.com/geneontology/protege-tutorial)
- 可在浏览器体验的零售案例，覆盖 RDF 到 SHACL。 [Ontology Basics](https://github.com/rongali-naidu/ontology-basics)
