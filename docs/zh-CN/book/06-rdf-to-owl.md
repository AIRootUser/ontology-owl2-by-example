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

`lib:` 只是当前文件中的缩写。同一文件把它改成 `ex:`，同时改所有使用处，展开后的 IRI 可以完全不变。反之，两个文件都写 `lib:Tool`，如果前缀对应的完整地址不同，展开后是两个不同的 IRI。普通 RDF 匹配不会自动连起来。两个类是否恰好拥有相同成员，还要看公理。复制代码前先看前缀。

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

<a name="desk"></a>

## 第一次落盘，先看工具读到了什么

1. 在 GitHub 仓库首页选择 **Code → Download ZIP**，解压。用编辑器打开能同时看到 `requirements.txt` 和 `examples` 的那一层文件夹。在这里开终端。下文的命令都从这一层运行。
2. 按[首页安装步骤](../../../README.zh-CN.md#跑一次实验)创建并激活 Python 3.12 环境。Windows PowerShell 只执行对应的激活行。新开终端时重新激活即可。运行下方第一组命令，路径应包含 `.venv`，最后出现 `Ready`。
3. 在新建的 `study` 目录里用纯文本编辑器创建 `first.ttl`，保存为 UTF-8。复制本章**第一段**，包括两行前缀，别复制围栏。按上题补上梯子的两条事实，保存，再运行第二组命令。

~~~sh
python -c "import sys; print(sys.executable)"
python examples/practice.py init
~~~

~~~sh
python examples/practice.py rdf study/first.ttl
~~~

**先故意出错一次。** 只填电钻时，会看到两条 `Missing` 和展开后的完整地址。把地点写成 `"eastSite"` 会同时出现一条多出和一条缺少。对比引号与尖括号，修好后应看到下面三行。检查按图比较，允许调整顺序、缩写和添加显示标签。

~~~text
PASS 6 triples / 六条事实正确
raw / 原始 drill a Tool = False ladder a PowerTool = False
RL / 规则扩展 drill a Tool = True ladder a PowerTool = False
~~~

两条前缀只是缩写声明。四条原始事实加梯子的两条得到六条。`raw` 看你写了什么，`RL` 在内存中按规则补事实，文件不变。后者能从子类推出电钻是工具。梯子两次都是 `False`，表示图里没找到那条断言，不能用它证明梯子一定不带电。若自己提前填了推论，核对器会报 `Extra`，因为这次要观察推理发生在哪里。

后面都在 `study/` 练习。`init` 只补缺少的副本。想重做某题，先把那一份改名留档，再运行 `init`。`first.ttl` 由你自己写，复制的材料中没有它。遇到找不到文件，先查是否另存为了 `.ttl.txt`，再确认终端仍在仓库根目录。

## 把纸背的维修单带进来

取出[第 5 章的交接单](05-design-method.md)。现在为三张单补上开单时刻。新建 `study/tickets.ttl`，先自己写。用 `:concerns` 连接单与实物，`:opened` 写开单时刻，`:model` 连接实物和型号。这里冒号前留空也是一种前缀。带 `^^` 的写法给引号里的内容标明数据类型。先照抄日期的格式，[第 10 章](10-datatypes-metadata.md)再讨论值的范围。

<details>
<summary>核对完整输入，保留给第 13.2 节</summary>

~~~turtle
@prefix : <https://example.org/repairs#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

:S1 :model :M8 .
:S2 :model :M8 .
:W1 :concerns :S1 ; :opened "2026-06-01T09:00:00Z"^^xsd:dateTime .
:W2 :concerns :S1 ; :opened "2026-06-04T14:00:00Z"^^xsd:dateTime .
:W3 :concerns :S2 ; :opened "2026-06-02T10:00:00Z"^^xsd:dateTime .
~~~

顺着 W2 找 S1，再找 M8。检查 W2 的日期是否还连在 W2 上。若连在 S1 上，W1 的周一和 W2 的周四就分不清了。这里用独立的命名空间，暂时只录事实。下一个阶段会用[实际查询](13b-weekly.md#tickets)检验你在纸上预测的变化。

</details>

## 下一章开始，先展开一次前缀

小案例把 `lib:drill` 写作 `https://example.org/tool-library#drill`，完整案例写作 `https://example.org/ontology-course/library#drill`。短写相同，IRI 不同。两套案例独立运行，名字相像无法建立身份等价。复制代码时先对齐文件开头的 `@prefix`。

[Primer §1.2](https://www.w3.org/TR/owl2-primer/#OWL_Syntaxes) · [RDF 1.1 Concepts](https://www.w3.org/TR/rdf11-concepts/) · [Turtle](https://www.w3.org/TR/turtle/)

---

[← 上一节 · 第五章　从一个问题做到一套可验收的本体](05-design-method.md) · [下一节 · 6.2　同叫“电钻”，为什么不能合并？ →](06b-catalogs.md)
