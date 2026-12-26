# 第六章　把意思写成 RDF，再读懂 OWL

[English](../../en/book/06-rdf-to-owl.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

从这一章开始写文件。先看下面四句话。每一条可以用一根有方向的箭头画出来。我们会用借用库的原始小案例练手，然后进入较完整的 [OWL 2 案例](../../../examples/owl2/library.ttl)。

```mermaid
flowchart LR
    x["lib:drill"] -->|a| p["lib:PowerTool"]
    p -->|rdfs:subClassOf| t["lib:Tool"]
    x -->|lib:keptAt| e["lib:eastSite"]
    x -->|lib:assetCode| v["T-101"]
```

先按箭头读，再看代码。第二行的起点是类。最后一行的终点是一段文本。

~~~turtle
@prefix lib: <https://example.org/tool-library#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

lib:drill a lib:PowerTool .
lib:PowerTool rdfs:subClassOf lib:Tool .
lib:drill lib:keptAt lib:eastSite .
lib:drill lib:assetCode "T-101" .
~~~

一条三元组由主语、谓语和宾语组成。在 Turtle 里，`a` 展开为 `rdf:type`。第一行事实说的是个体的类型，第二行说的是两个类的包含关系。RDF 允许把类也当成可以指认的资源，所以“电动工具”可以作为第二条的主语。解释其关系含义时，仍要区分实例与类的层级。

第三条的宾语是资源，第四条的宾语是字面值。下列三种写法表达不同的对象：

- `lib:eastSite` 是资源的 IRI 简写，可以继续作为别的三元组的主语。
- `"东区"@zh` 是附带语言标记的字面量，常用于标签。
- `12` 是 Turtle 里的整数字面量写法，意思与字符串 `"12"` 不同。

## 前缀、IRI 和可读名称

`lib:` 只是当前文件中的缩写。同一文件把它改成 `ex:`，同时改所有使用处，展开后的 IRI 可以完全不变。反之，两个文件都写 `lib:Tool`，如果前缀对应的完整地址不同，两个类也不同。复制代码前先看前缀。

如果你要把“东区”作为一个可继续描述的服务点，就给它一个 IRI。给界面显示名字时，可以附上中英文 `rdfs:label`。对结构内部临时用的节点，可以用**空白节点**。它在这份 RDF 图里能与别的节点相连，但没有给外部数据使用的全局名字。连续出现两次独立的 `[ ... ]` 会引入两个空白节点，不能把它们当作一个现成的命名资源。

~~~
lib:drill → keptAt → lib:eastSite
lib:drill → assetCode → "T-101"
lib:eastSite → label → "东区"@zh
~~~

## 看懂分号和列表

Turtle 允许用分号复用主语、用逗号复用主语与谓语。下面只有一个主语，但有三条三元组。两种语言的标签分别是一条。

~~~turtle
lib:drill a lib:PowerTool ;
    rdfs:label "Drill"@en, "电钻"@zh .
~~~

括号表示一个 RDF 列表。后面表达“同时满足若干条件”或“沿若干属性走一条链”时，我们会用括号。属性链中列表顺序影响意义，交集的成员顺序则不改变集合含义。

<a name="p-1-2"></a>

## 同一条 OWL 公理可以有多种写法

| 写法 | 表达“电动工具是工具的子类” | 常见用途 |
| --- | --- | --- |
| Turtle | `lib:PowerTool rdfs:subClassOf lib:Tool .` | 阅读和交换 RDF 图 |
| OWL Functional-Style | `SubClassOf(lib:PowerTool lib:Tool)` | 对照规范，直观看公理方向与参数 |
| Manchester | 在 `Class: lib:PowerTool` 下写 `SubClassOf: lib:Tool` | 在本体编辑器里读写类和限制 |
| RDF/XML | 用 XML 表示带 `rdfs:subClassOf` 关系的 RDF 图 | OWL 2 规定支持的交换语法 |
| OWL/XML | 用 OWL 自身的 XML 元素表示 `SubClassOf` 结构 | 表达 OWL 的结构化交换格式 |

在 RDF 中表示一个 OWL 表达式时，往往需要多条三元组。比如“至少有一个存放点”要写出限制节点、用到哪条属性，以及对象属于哪个类。推理工具理解的是这些节点合在一起所表达的意思。只用 RDF 解析器读文件可以拿到它们；需要 OWL 语义时，再交给支持对应表达式的推理机。

**练习。** 给 T-102 补上“是工具”和“存放于东区”，然后判断能否从 `lib:Tool` 读出它属于“电动工具”。

<details>
<summary>需要一点提示</summary>

用 `a` 表达类型，用 `keptAt` 连接两个资源。再检查类层级的箭头朝哪边。

</details>

<details>
<summary>核对答案</summary>

可以写 `lib:ladder a lib:Tool ; lib:keptAt lib:eastSite .`。从“属于工具”本身推不出“属于电动工具”，因为已知子类公理的方向是电动工具到工具。至于“已存放工具”这一类，能否推出取决于是否加载了对应的定义。

</details>

## 下一章开始，先展开一次前缀

小案例把 `lib:drill` 写作 `https://example.org/tool-library#drill`，完整案例写作 `https://example.org/ontology-course/library#drill`。短写相同，IRI 不同。两套案例独立运行，名字相像无法建立身份等价。复制代码时先对齐文件开头的 `@prefix`。

[Primer §1.2](https://www.w3.org/TR/owl2-primer/#OWL_Syntaxes) · [RDF 1.1 Concepts](https://www.w3.org/TR/rdf11-concepts/) · [Turtle](https://www.w3.org/TR/turtle/)

---

[← 上一节 · 第五章　从一个问题做到一套可验收的本体](05-design-method.md) · [下一节 · 6.2　同叫“电钻”，为什么不能合并？ →](06b-catalogs.md)
