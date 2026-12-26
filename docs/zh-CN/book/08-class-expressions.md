# 第八章 · 8.1　组合条件，哪些工具符合要求？

[English](../../en/book/08-class-expressions.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

<a name="p-5-1"></a>

维修员想把肯定不带电的工具装进一个箱子。系统只告诉你扳手是手动工具，另有一件 `unlocatedTool` 只知道它是工具。两件都没有直接写上“非电动”。能把哪一件装箱？

## 先用两个问题筛选

沿用[完整案例](../../../examples/owl2/library.ttl)。这里的“非电动工具”要求一件东西是工具，而且可以证明它不属于电动工具类。图中每条箭头都给出一份证据。

```mermaid
flowchart LR
    w["扳手"] -->|属于| h["手动工具"]
    h -->|子类| t["工具"]
    h -->|互斥| p["电动工具"]
    u["未分类的工具"] -->|属于| t
```

扳手沿子类关系满足第一项，沿互斥关系满足第二项。另一件工具只有第一项。设想它是一台电钻，仍然符合所有已知条件。所以不能靠查不到电源信息就把它装箱。

## 与、或、非

读表时，把 `and` 当作两道都要过的门，把 `or` 当作至少过一道，把 `not` 当作对原条件取补。下一节把“存放在某处”拆开讲。

| Manchester 类表达式 | 用集合读 | 在借用库里要小心什么 |
| --- | --- | --- |
| `Tool and (keptAt some Site)` | 交集，两项都成立 | 只有一个地点关系时，也要能从事实或定义域推出是 Tool |
| `PowerTool or HandTool` | 并集，至少属于其中一个 | “或”允许同时满足。要排除同时成立，需另加互斥 |
| `Tool and (not PowerTool)` | 工具集合中排除电动工具 | 未知是不是电动工具时，不能推出它属于这个类 |

在 Turtle 中，这三个构造分别是 `owl:intersectionOf`、`owl:unionOf` 和 `owl:complementOf`。

<a name="task-08-a"></a>

**试一试 · 08-A**　把“手动工具与电动工具互斥”撤掉，其他事实不变，扳手还能确定装箱吗？

<details>
<summary>需要一点提示</summary>

设想一种既能手摇又能用电的设备。

</details>

<details>
<summary>核对判断与理由</summary>

无法确定。手动工具仍属于工具，但允许同时是电动工具。失去的证据是排除电动的那一步。

</details>

## 在副本里造出第三种答案

用[第 7 章的探针](07-core-owl.md#probe)。每次改动前保留一份原文，做完恢复 `study/library.ttl`。以下三次都问同一个类。先给每件工具写两列证据，“是 Tool”和“能排除 PowerTool”。

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl wrench a NonPowerTool
java -cp study/robot.jar examples/Probe.java study/library.ttl drill a NonPowerTool
java -cp study/robot.jar examples/Probe.java study/library.ttl unlocatedTool a NonPowerTool
~~~

扳手 YES，电钻 NO，未分类工具 UNKNOWN。电钻已经是 PowerTool，所以它不可能在补集里。未分类工具可以落在圈内也可以在圈外。试在文件末尾**只追加**这一句，重跑最后一条。

~~~turtle
lib:unlocatedTool a lib:HandTool .
~~~

答案变成 YES。现在把刚加的 `HandTool` 换成 `PowerTool`，答案变成 NO。若两行都留下，互斥条件就被违反。删掉实验行。再想一层，如果把定义中 `Tool` 这个条件删掉，连已知与 Tool 互斥的服务点也会符合“非电动”。这就是限定讨论范围的作用。

[Primer §5.1](https://www.w3.org/TR/owl2-primer/#Complex_Classes)

---

[← 上一节 · 第七章　建立类层级，连接事实，辨认身份](07-core-owl.md) · [下一节 · 8.2　“只在分站”和“至少有一个分站” →](08b-restrictions.md)
