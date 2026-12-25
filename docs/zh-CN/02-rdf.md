# 2. 读写 RDF

[English](../en/02-rdf.md) · [目录](../../README.zh-CN.md)

RDF 三元组由主语、谓语和宾语组成。可以把它想象成从主语指向宾语的一条带标签的箭头。下面第一条从电钻指向东区服务点，第二条从电钻指向一个字符串值。

~~~turtle
@prefix lib: <https://example.org/tool-library#> .

lib:drill lib:keptAt lib:eastSite .
lib:drill lib:assetCode "T-101" .
~~~

Turtle 是书写 RDF 图的一种格式。前缀可以缩写 IRI，`lib:drill` 展开后是 `https://example.org/tool-library#drill`。这个 IRI 在练习中标识电钻。标签方便人读，更换标签也不会改变对象的身份。

~~~turtle
@prefix lib: <https://example.org/tool-library#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

lib:drill a lib:PowerTool ;
    rdfs:label "drill"@en, "电钻"@zh ;
    lib:assetCode "T-101" .
~~~

`a` 是 `rdf:type` 的简写。分号沿用主语，逗号沿用主语和谓语。标签是带语言标记的字面量。空白节点可以表示未命名的资源，下一章会用到它来表示类表达式。

~~~mermaid
flowchart LR
    drill["lib:drill"] -->|rdf:type| power["lib:PowerTool"]
    drill -->|lib:keptAt| site["lib:eastSite"]
    drill -->|lib:assetCode| code["T-101"]
~~~

**练习。** 数一数第二段有几条三元组，再为电钻添加一个法语标签。

**核对。** 原来有四条。在逗号分隔的标签列表中添加 `"perceuse"@fr`，得到第五条。

[下一章 · 搭建第一个 OWL 2 模型](03-owl.md) · [W3C RDF 1.1 入门](https://www.w3.org/TR/rdf11-primer/) · [W3C Turtle 规范](https://www.w3.org/TR/turtle/)
