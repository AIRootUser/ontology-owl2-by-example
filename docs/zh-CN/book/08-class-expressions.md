# 第八章　组合条件、限制与基数

[English](../../en/book/08-class-expressions.md) · [学习路线](../../../README.zh-CN.md)

你已经能说“电钻是工具”。现在要让推理机认出“已存放工具”：它必须是工具，而且至少有一个服务点存放它。把这句话拆成两个集合，再决定两个集合如何组合。

## 与、或、非

| Manchester 类表达式 | 用集合读 | 在借用库里要小心什么 |
| --- | --- | --- |
| `Tool and (keptAt some Site)` | 交集，两项都成立 | 只有一个地点关系时，也要能从事实或定义域推出是 Tool |
| `PowerTool or HandTool` | 并集，至少属于其中一个 | “或”允许同时满足。要排除同时成立，需另加互斥 |
| `Tool and (not PowerTool)` | 工具集合中排除电动工具 | 未知是不是电动工具时，不能推出它属于这个类 |
| `{onShelf, checkedOut, underRepair}` | 由列出的个体组成一个类 | 这不是自动宣告三个名称彼此不同 |

RDF 中使用 `owl:intersectionOf`、`owl:unionOf`、`owl:complementOf` 和 `owl:oneOf`。在完整案例中，扳手属于 HandTool。HandTool 与 PowerTool 互斥，HandTool 又是 Tool 的子类，因此扳手可以被正确归入 NonPowerTool。只知类型是 Tool 的 `unlocatedTool`，没有满足这些前提。

给 InventoryState 直接用枚举定义后，如果说“awaitingInspection 是 InventoryState”，它必须和已列的某个状态是同一个体，但推理机可能无法确定是哪一个。如果你再明确它不同于列出的每个状态，公理就矛盾。想正式新增一个可独立存在的状态，应该修改枚举或调整状态模型。

## 向关系的另一端提问

| 限制 | 读成一句话 | 假设当前工具没有地点记录 |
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

**练习。** 写一个“有且只有一个已知服务点的工具”条件，区分你要表达的两种业务意思。

**核对。** 如果要求逻辑上恰好一个服务点，可以在合适的简单属性上使用 `keptAt exactly 1 Site`。如果要求提交图里必须有一个命名地点 IRI，可用 SHACL 的计数与节点类型约束。第一种允许尚未命名的存在对象，第二种检查实际提供的值。

[下一章 · 设计属性链与身份规则](09-property-rules.md) · [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) · [OWL 2 Manchester Syntax](https://www.w3.org/TR/owl2-manchester-syntax/)
