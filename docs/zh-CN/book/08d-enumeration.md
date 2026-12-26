# 8.4　枚举列出了几个不同的状态？

[English](../../en/book/08d-enumeration.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

<a name="p-5-4"></a>

借用库的盘点表只提供“在架、借出、维修”三个选项。我们想让推理机知道状态范围。先看[完整案例](../../../examples/owl2/library.ttl)里这一小段。

~~~turtle
lib:InventoryState a owl:Class ;
    owl:equivalentClass [
        a owl:Class ;
        owl:oneOf ( lib:onShelf lib:checkedOut lib:underRepair )
    ] .
~~~

```mermaid
flowchart LR
    s["盘点状态"] -->|候选| a["在架"]
    s -->|候选| b["借出"]
    s -->|候选| c["维修"]
```

图中的线表示类成员，读作“这三个名字指向的对象，合起来正好是所有盘点状态”。用 Manchester 写就是 `{onShelf, checkedOut, underRepair}`。列出三个名字给出了三个候选，但要保证它们各不相同，仍需两两不同的证据，例如 `owl:AllDifferent`。这项定义也没有要求每件工具必须填写状态。

## 有人提交了“待检”

只声明 `awaitingInspection` 属于盘点状态时，它必须与某个已有候选指向同一对象，但暂时无法确定是哪一个。若业务要增加一个独立状态，就要更新原来的枚举定义。若只是检查提交值有没有用规定的三个标识，可用 SHACL 的 `sh:in` 检查给定数据图。

<a name="task-08-d"></a>

**试一试 · 08-D**　待检状态与在架、借出都不同，还能推出什么？再要求它不同于维修状态会怎样？

<details>
<summary>需要一点提示</summary>

从候选名单中逐个划去不允许的对象。

</details>

<details>
<summary>核对判断与理由</summary>

第一步只剩维修，必须同一。第二步排除了全部候选，与“待检属于盘点状态”矛盾。回顾四节，交并补选集合，限制看边的终点，基数数不同对象，枚举给出完整候选。

</details>

## 逐行排除，别把最后一步提前

在 `study/library.ttl` 末尾**每次只加一行**。每加一行就保存并运行同一条命令。

~~~turtle
lib:awaitingInspection a owl:NamedIndividual, lib:InventoryState .
lib:awaitingInspection owl:differentFrom lib:onShelf, lib:checkedOut .
lib:awaitingInspection owl:differentFrom lib:underRepair .
~~~

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl awaitingInspection same underRepair
~~~

预期依次是 UNKNOWN、YES、INCONSISTENT。如果第一步就报错，检查是否一次粘了三行。如果第二步仍未知，检查用的是 `differentFrom` 还是仅仅给它起了新名字。撤掉三行。若要真的引入第四个独立状态，应修改原列表并更新 `AllDifferent`。再追加一个更长的等价枚举会让新旧定义同时生效，原来的三个候选仍然限制着这个类。

[Primer §5.4](https://www.w3.org/TR/owl2-primer/#Enumeration_of_Individuals)

---

[← 上一节 · 8.3　一条记录能证明恰好一个吗？](08c-cardinality.md) · [下一节 · 第九章　让属性自己参与推理 →](09-property-rules.md)
