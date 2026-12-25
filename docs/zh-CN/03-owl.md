# 3. 搭建第一个 OWL 2 模型

[English](../en/03-owl.md) · [目录](../../README.zh-CN.md)

对照打开 [ontology.ttl](../../examples/tool-library/ontology.ttl) 和 [data.ttl](../../examples/tool-library/data.ttl)。前者定义词汇和公理，后者记录具体对象的事实。本练习可以把两个文件加载到同一张图中。

| OWL 或 RDFS 术语 | 在案例中的含义 |
| --- | --- |
| `rdfs:subClassOf` | 每件电动工具都是工具 |
| `owl:inverseOf` | 电钻存放在东区服务点，则东区服务点存放着这把电钻 |
| `rdfs:domain` 和 `rdfs:range` | `keptAt` 的主语属于工具类，宾语属于服务点类 |
| `owl:equivalentClass` | 类定义可以双向推导 |
| `owl:disjointWith` | 同一个体不能同时属于工具类和服务点类 |

「已存放工具」由两个类取交集，一边是工具，另一边是至少有一条 `keptAt` 关系指向某个服务点的对象。用 Manchester 语法写出这个表达式：

~~~text
Tool and (keptAt some Site)
~~~

数据中的电钻满足这两个条件。它是电动工具，因此也是工具。它关联的东区服务点属于服务点类。推理机因此可以推出这把电钻属于「已存放工具」。反过来，断言一个对象属于「已存放工具」，也意味着它是工具并存放在某个服务点，即使文件里没有给出这个服务点的名字。

定义域和值域都可以推出类型。假设有人录入 `lib:ladder lib:keptAt lib:drill`。值域推出电钻是服务点，子类关系又推出电钻是工具。因为两个类互斥，合并后的本体不一致。如果去掉互斥公理，这两个类型可以同时成立。

**练习。** 如果把「已存放工具」上的 `owl:equivalentClass` 改成 `rdfs:subClassOf`，原来的数据还能推出电钻属于「已存放工具」吗？

**核对。** 该限制将成为「已存放工具」成员的必要条件。满足限制本身就不足以推出类成员资格。

[下一章 · 在信息不完整时推理](04-reasoning.md) · [W3C OWL 2 结构规范](https://www.w3.org/TR/owl2-syntax/)
