# 第九章　让属性自己参与推理

[English](../../en/book/09-property-rules.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

<a name="p-6-1"></a>

**先判断**　小周管理东区，东区存放电钻。若只知道这两条边，能不能直接得出小周负责电钻？先把猜想写在纸上，到属性链一节再核对。

到了这一章，你可以把属性看成取自整个业务的一组方向明确的边。高级属性公理是在描述“某类边出现时，哪些别的边必须存在、哪些不允许存在”。

## 先用小反例检查属性特征

| 特征 | 给定事实时怎样推 | 借用库中的例子与边界 |
| --- | --- | --- |
| 逆属性 `owl:inverseOf` | 从 A —P→ B 推出 B —Q→ A | “电钻存放在东区”推出“东区存放着电钻”。也可在表达式内部使用 `inverse stores` |
| 对称 `owl:SymmetricProperty` | 从 A —P→ B 推出 B —P→ A | 站点相邻可对称；“管理站点”通常不对称 |
| 非对称 `owl:AsymmetricProperty` | 一旦 A —P→ B，B —P→ A 不允许成立 | 严格先于可以非对称。连向自己也不可能 |
| 传递 `owl:TransitiveProperty` | A —P→ B 且 B —P→ C，推出 A —P→ C | 地区层级中的“属于上级地区”可以传递；站点相邻通常不能 |
| 自反 `owl:ReflexiveProperty` | 对每个领域个体，A —P→ A | “与自身或某邻点有关”可用。范围是整个论域，无论 A 是否已声明为站点 |
| 非自反 `owl:IrreflexiveProperty` | 排除 A —P→ A | 站点不能与自己相邻。非自反仍允许不同站点互相相邻 |
| 功能性 `owl:FunctionalProperty` | A 的两个 P 对象必须是同一个体或同一值 | 一件工具最多有一个常设存放点。允许暂时没有点 |
| 逆功能性 `owl:InverseFunctionalProperty` | 两个主语若指向同一个 P 对象，二者必须相同 | 若建模“占用同一个独占柜格”，才考虑使用。只适用于对象属性 |
| 属性互斥 `owl:propertyDisjointWith` | 同一对有序对象不能同时通过 P 和 Q 连接 | “获准进某服务点”和“被禁止进入该点”可在同一时点设为互斥 |

自反是全局公理。若只想表达“每个站点都在可联系范围内包含自身”，可使用 `Site SubClassOf reachableFrom Self`，而不是把属性声明成全局自反。局部 `Self` 及多种上表的特征受 OWL 2 DL 对简单属性的限制，见下一节。

<a name="p-6-2"></a>

## 属性链让不同种类的边协同工作

```mermaid
flowchart LR
    j["jo"] -->|managesSite| e["eastSite"]
    e -->|stores| d["drill"]
    j -.->|coversTool| d
```

虚线要靠链公理才成立。删掉链，只保留两条实线，完全可以让 `coversTool` 为空。若把第二条实线误写成 `drill → keptAt → eastSite`，就需要逆属性公理先补出 `stores`。

~~~turtle
lib:coversTool owl:propertyChainAxiom ( lib:managesSite lib:stores ) .
~~~

如果 Jo 管理东区，东区存放电钻，就能推出 Jo 覆盖这把电钻。把输入列表反过来，连接的起点、终点和中间对象全部变了。此例先用逆属性得到“东区存放电钻”，再把它接到“Jo 管理东区”后面。这个链条里没有写“电钻目前能借”，因此无法推出可借状态。

功能性、限定基数、自反性中的 `Self` 等构造有不同的使用限制。OWL 2 DL 对用于基数、`Self`、功能性、逆功能性、非对称、非自反及互斥等位置的对象属性要求**简单属性**。常见错误是对传递属性或链条的目标属性写基数。例如不要对 `coversTool` 直接加 `max 1`。如果每位负责人只能登记一件“主责工具”，可以新建一条有独立业务含义的简单关系，对它定义上限；如果限制是对查询汇总的数据质量规则，用查询或校验表达。复杂属性层级还需要满足规范的正则性条件，因此应检查整个模型的 DL profile。

<a name="p-6-3"></a>

## 键会推出相等，数据库唯一约束会拒绝重复

~~~turtle
lib:Asset owl:hasKey ( lib:issuerCode lib:assetCode ) .
~~~

东区资产系统与维修系统分别给电钻起了名字。两个名字都被识别为 Asset，两者共享相同的发行方和编号，推理机可以推出它们指向同一个体。西区的扳手也可以使用编号 T-101，因为发行方不同。案例显式声明扳手与电钻不同。

在直接语义下，键针对指定类的命名个体。复合键要求每个键属性上都有一个共同的值，对象属性键共同值的命名限制还要满足。键本身不会要求每笔记录真的填满，也不会让键属性自动变成功能属性。“找出所有重复提交”应以业务的唯一性规则在数据管道中另外校验。采用键之前，先看历史编号是否会复用，以及资产发行方的标识是否稳定。

**练习。** 给电钻第二条常设存放关系指向西区。文件已写明东西两站不同，推理会发生什么？删去 `differentFrom` 后，单独看这条功能属性和两个断言呢？

<details>
<summary>需要一点提示</summary>

画出两个常设地点，分别问它们能否合并、是否必须不同。

</details>

<details>
<summary>核对判断与理由</summary>

已知站点不同时本体不一致。仅看功能属性和两个断言时，东西区会被强制解释为同一地点。OWL 并不会在两行中任意选一个，也不存在“最后一次记录胜出”。

</details>

**动手核对**　打开[数据](../../../examples/owl2/library.ttl)，依次找到 `jo`、`drill`、`drillFromRepair`。按[实验步骤](../../../examples/owl2/README.md#简体中文)，在 [CheckLibrary.java](../../../examples/owl2/CheckLibrary.java) 中对照 `Property chain`、`Keys use both fields` 和 `Two known distinct sites` 三条检查。

## 为什么没有存放记录的维修档案也被查到了？

在 `study/library.ttl` 的原始副本上运行三问。先用手指沿管理、存放两条边走一次，再想想换成同一物品的另一个名字会怎样。

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl jo coversTool drill
java -cp study/robot.jar examples/Probe.java study/library.ttl drill same drillFromRepair
java -cp study/robot.jar examples/Probe.java study/library.ttl jo coversTool drillFromRepair
~~~

三项都是 YES。第一项依赖地点相接，第二项依赖 Asset 的复合键。第三项把两条证明接起来，同一件物品换用维修系统的名字，覆盖关系仍成立。现在**只把 drillFromRepair 那一段**的发行方由 `"east"` 改为 `"north"`。结果变成 YES、UNKNOWN、UNKNOWN。失去共同值只能拆掉一条证明，发行方不同本身还不足以证明物品不同。恢复原值。

再做一次独立检查。原文还有 `eastSite adjacentTo westSite`，并声明相邻关系不可自反。即使删除东西站的 `differentFrom`，合并两站仍会推出自己与自己相邻。给电钻加第二个常设地点的冲突依旧存在。要单独研究功能性，必须同时隔离这条相邻事实，留意前一行的分号。

[Primer §6.1](https://www.w3.org/TR/owl2-primer/#Property_Characteristics) · [Primer §6.2](https://www.w3.org/TR/owl2-primer/#Property_Chains) · [Primer §6.3](https://www.w3.org/TR/owl2-primer/#Keys) · [OWL 2 Direct Semantics](https://www.w3.org/TR/owl2-direct-semantics/)

---

[← 上一节 · 8.4　枚举列出了几个不同的状态？](08d-enumeration.md) · [下一节 · 第十章　数据类型、注释和本体版本 →](10-datatypes-metadata.md)
