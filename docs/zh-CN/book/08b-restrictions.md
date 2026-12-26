# 8.2　“只在分站”和“至少有一个分站”

[English](../../en/book/08b-restrictions.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

<a name="p-5-2"></a>

管理员写道，“这件工具若有存放点，所有存放点都必须是分站。”能断定已经有分站存放它吗？先分别试着安排下面两种情况。

## 两个都守规矩的世界

```mermaid
flowchart LR
    r["只允许分站"] --> a["甲 · 尚无存放点"]
    r --> b["乙 · 已存放于东区分站"]
    a --> c["没有违规地点"]
    b --> c
```

甲确实没有存放点，因此找不出一个违规地点。乙有存放点，每个都合格。两种情况都满足 `only`。加上 `some` 才会排除甲。如果只是表里没填地点，就连甲和乙也分不清。

还可以问相反的问题。已知东区分站存放它，能证明所有地点都是分站吗？设想它还存放在一处明确不属于分站的服务点，就有了反例。只要没有其他公理排除这种可能，就不能得到这个全称结论。

## 向关系的另一端提问

| 限制 | 读成一句话 | 成立时能确定什么 |
| --- | --- | --- |
| `keptAt some Site` | 至少有一条关系通向 Site | 仅凭记录缺失，不能得出是否满足。若已断言该限制成立，仍可能不知道具体站点 |
| `keptAt only BranchSite` | 每一条这种关系的终点都属于 BranchSite | 若实际没有任何关系，这个条件也可以成立 |
| `keptAt value eastSite` | 至少有一条关系通向指定个体 eastSite | 一定有这个站点关系，也可能同时有别的 |
| `nextStep Self` | 对象与它自己存在这条边 | 只描述具有自环的成员，不能让所有对象都自动有此边 |

`only` 可以用于局部约束。假设你知道某工具唯一允许的目标是东区，把值域局部收紧为 `keptAt only {eastSite}`。这仍允许没有任何地点，需要 `some` 或 `value` 才要求存在。反过来，只告诉推理机“目前看见的地点都是东区”一般不足以自动推出这个 `only` 限制，因为之后可能还有其他地点。

把定义写在 RDF 中：

~~~turtle
lib:StoredTool owl:equivalentClass [
    a owl:Class ;
    owl:intersectionOf (
        lib:Tool
        [ a owl:Restriction ;
          owl:onProperty lib:keptAt ;
          owl:someValuesFrom lib:Site ]
    )
] .
~~~

对照第七章的电钻事实。常设存放点通过子属性推出存放关系。又知道东区是服务点，因此满足存在限制。最后由等价类的定义推到电钻是 StoredTool。如果把等价改成 `rdfs:subClassOf`，这个反推方向会消失。

<a name="task-08-b"></a>

**试一试 · 08-B**　只知道 `unlocatedTool` 是工具。完整案例能否推出它的存放点全是 `Site`？全是 `BranchSite` 呢？

<details>
<summary>需要一点提示</summary>

看第 7 章 `keptAt` 的值域，再看分站与服务点的子类方向。

</details>

<details>
<summary>核对判断与理由</summary>

所有地点都是服务点，能推出。因为值域适用于每一条 `keptAt` 边。是否全是分站仍未知，普通服务点可能存在。两者都不能证明一定有存放点。

</details>

### 自己换条件

下载 [restrictions.html](../../../examples/owl2/restrictions.html)（GitHub 文件页右上角的 Download raw file），用浏览器打开即可离线操作。先只选 `only`，再加 `some`，最后勾选“零个存放点”。每次先写预测，再看解释。不能下载时，下面也能练习。

<details>
<summary>纸上实验的结果</summary>

只选 `only` 时，存在性未知。再加 `some` 就能确定存在，但仍不知具体是哪一站。两者再与“零个存放点”并用会不一致。单独断言“零个存放点”时，`only` 成立而 `some` 的否定成立。

</details>

## 把一句话翻成限制，再反过来读

柜台说“这种工具只放分站”。先划出**从谁出发**、**沿哪条边**、**终点必须是什么**。在 `study/library.ttl` 末尾追加下段。方括号描述一个条件。`a` 把条件施加在一个工具上，没有改变整个 `keptAt` 属性的值域。

~~~turtle
lib:unlocatedTool a [
    a owl:Restriction ;
    owl:onProperty lib:keptAt ;
    owl:allValuesFrom lib:BranchSite
] .
~~~

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl unlocatedTool a StoredTool
~~~

| 依次改动副本，每步都运行上面的命令 | 结果 | 用哪种情况解释 |
| --- | --- | --- |
| 只加上面的限制 | UNKNOWN | 完全没放也守规矩，放在东区也守规矩 |
| 只将 `allValuesFrom` 改为 `someValuesFrom` | YES | 至少有一个分站，分站又是 Site |
| 保持 some，只将 StoredTool 定义处的 `owl:equivalentClass` 改为 `rdfs:subClassOf` | UNKNOWN | 满足条件的工具可以留在 StoredTool 类外 |

回到表格第二步，恢复 `owl:equivalentClass` 并保留 `someValuesFrom`。此时能确认存在地点，仍不能点名东区。用下条命令验证 UNKNOWN，随后删去追加段。如果题目要求“至少一处，而且每处都是分站”，两种限制需要一起用。

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl unlocatedTool keptAt eastSite
~~~

[Primer §5.2](https://www.w3.org/TR/owl2-primer/#Property_Restrictions) · [OWL 2 Manchester Syntax](https://www.w3.org/TR/owl2-manchester-syntax/)

---

[← 上一节 · 第八章 · 8.1　组合条件，哪些工具符合要求？](08-class-expressions.md) · [下一节 · 8.3　一条记录能证明恰好一个吗？ →](08c-cardinality.md)
