# 8.3　一条记录能证明恰好一个吗？

[English](../../en/book/08c-cardinality.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

<a name="p-5-3"></a>

借用单 L17 写了一台电钻。你要向同事保证它只借了一件工具。先尝试让同一张借用单多借一件不同的梯子。只要这样做仍然符合前提，原来的保证就缺少证据。

```mermaid
flowchart LR
    a["恰好一个"] --> b["至少一个"]
    a --> c["至多一个"]
    b --> d["一条工具记录足以证明"]
    c --> e["要排除第二个不同对象"]
```

## “几个”要数不同对象，还要问数的是哪一类

这里用 `forTool` 连接“借用事件”和“工具”。

| 表达式 | 约束 |
| --- | --- |
| `forTool min 2 Tool` | 至少有两个彼此不同、且都属于 Tool 的对象 |
| `forTool max 1 Tool` | 属于 Tool 的关系对象最多一个 |
| `forTool exactly 1 Tool` | 属于 Tool 的关系对象至少一个且至多一个 |
| `forTool exactly 1` | 不管终点属于什么类型，关系对象总数恰好一个 |

前三个叫**限定基数**，后一个是不限定具体类的基数。在案例中 `forTool` 的全局值域是 Tool，所以每个关系对象都算作 Tool。换成一个通用属性如“关联资产”时，`exactly 1 Tool` 完全允许还有一份说明书和一个充电器，只要它们不增加 Tool 的数量。

课堂中两种计数特别容易读反：

1. 看到一条边，最多只能从这条边确认至少有一个对象。不能只靠图里可见的一条边证明“恰好一个”。
2. 看到两个名称也不一定证明至少两个对象。你需要不同个体断言，或者其他能证明它们不可能相同的公理。

[完整案例](../../../examples/owl2/library.ttl) 中，`futureLoan` 是 SingleToolLoan，所以必有一件工具，但我们不知道是哪件。`loan17` 显式给出了电钻记录，不能据此推出 loan17 是 SingleToolLoan。那条“它没有借扳手”的负断言只排除一个具体候选，仍可能有其他工具。

<a name="task-08-c"></a>

**试一试 · 08-C**　业务说“一件工具恰好有一个已知服务点”。分别写出逻辑要求和提交要求。若填了两个不同的 IRI 会怎样？

<details>
<summary>需要一点提示</summary>

区分两个 RDF 节点与两个已证明不同的对象。

</details>

<details>
<summary>核对判断与理由</summary>

在简单属性上写 `keptAt exactly 1 Site`。这要求存在一个地点，也允许那个地点尚未命名。若两个值都属于 Site，上限会让它们指同一对象。再声明二者不同才会冲突。要检查提交图中的值，使用 SHACL 的 `sh:minCount 1`、`sh:maxCount 1`、`sh:nodeKind sh:IRI` 和 `sh:class lib:Site`。在未合并节点的原始图上，两个不同的 IRI 会违反计数。

</details>

## 自己补一半证据

用原始副本问下面两个问题。第一个缺上界，第二个缺名字，所以都是 UNKNOWN。

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl loan17 a SingleToolLoan
java -cp study/robot.jar examples/Probe.java study/library.ttl futureLoan forTool wrench
~~~

只给 `loan17` 补一个上界。第三行说数的是 Tool 类型的对象，所以这里用 `maxQualifiedCardinality`。把下面这段追加到 `study/library.ttl`，再问第一题。哪条旧事实给了下界？

~~~turtle
lib:loan17 a [ a owl:Restriction ;
    owl:onProperty lib:forTool ;
    owl:onClass lib:Tool ;
    owl:maxQualifiedCardinality "1"^^xsd:nonNegativeInteger ] .
~~~

旧的 `forTool drill` 给出至少一个，现在至多一个，合起来推出 YES。删掉追加段。换个方向验证上限，另加 `lib:futureLoan lib:forTool lib:drill, lib:wrench .`。重跑第二题得到 INCONSISTENT。文件中扳手与电钻明确不同。若换成 `drill` 与 `drillFromRepair`，两个名字可以共指，第二题得到 NO，因为唯一名额已经给了与扳手不同的电钻。做完删去实验行。

[Primer §5.3](https://www.w3.org/TR/owl2-primer/#Property_Cardinality_Restrictions)

---

[← 上一节 · 8.2　“只在分站”和“至少有一个分站”](08b-restrictions.md) · [下一节 · 8.4　枚举列出了几个不同的状态？ →](08d-enumeration.md)
