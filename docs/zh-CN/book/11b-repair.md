# 第二阶段过关　修好一份能打开的错误本体

[English](../../en/book/11b-repair.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [开源项目精读](field-guide.md)

借用库要把移动工作台纳入盘点。工作人员还想自动找出有维修单的工具。上一版模型可以打开，推理机也说整体一致。但建模人员试着登记第一台移动工作台时，本体立刻矛盾。已挂维修单的电钻也没出现在名单上。

**任务**　下载或复制[待修模型](../../../examples/model-clinic/starter.ttl)，另存为仓库根目录的 `mine.ttl`。保留原有实物、维修单和“工具与站点互斥”的约定。用通用公理修复两处问题。先用纸笔做也可以。

## 先签下七条验收条件

| 编号 | 模型必须支持的判断 |
| --- | --- |
| A | 工具和站点仍然互斥 |
| B | 移动工作台这个类允许有成员 |
| C | 每台移动工作台都是工具，并且至少位于一个站点 |
| D | 有单工具一定是工具，且关联至少一张维修单 |
| E | 任何满足上述两个条件的对象，都属于有单工具 |
| F | 根据给出的事实，电钻属于有单工具 |
| G | 锯是工具，关于它有没有维修单，两种可能都保留 |

先画两张小图。第一张图区分“属于哪个类”和“与谁有关”。第二张图把 D、E 的箭头各画一次。预测哪些检查会失败，再运行命令。使用[同一套 JDK 17 和 ROBOT](../../../examples/owl2/README.md#简体中文)，把路径换成本机的 jar 路径。

~~~sh
java -cp /path/to/robot.jar examples/model-clinic/CheckRepair.java mine.ttl
~~~

初始文件应报告 **B、C、E、F** 失败，进程返回非零。修复后重跑同一命令，整体检查与 A 至 G 应全部通过。也可以用 Protégé 加载副本，启动 HermiT，查看推理类层级中的 `owl:Nothing` 和电钻的推理类型。

```mermaid
flowchart TD
    a["能加载且符合 DL"] --> b{"整体有模型吗"}
    b -->|没有| c["先隔离矛盾事实"]
    b -->|有| d{"工作台能有实例吗"}
    d -->|不能| e["查看互斥的父类"]
    d -->|能| f["分别测试定义的两个方向"]
    f --> g["对照电钻与锯"]
```

## 第一轮　为什么一致的本体容不下第一台工作台？

原文把 MobileBench 声明为 Tool 的子类，又把它声明为 Site 的子类。试画一个满足所有公理的世界。电钻和锯都在工具圈内，站点圈和工具圈不相交。把工作台圈画成空集，所有公理都能满足。这里“整体一致”只保证至少存在一种这样的解释。

现在要求有一台工作台 b。它必须落在两个不相交的圈里，做不到。因此该类**不可满足**。还会出现一个容易被骗过的检查。对一个永远为空的类，说“它的所有成员都有地点”在逻辑上也成立。检查器先测 B，再允许 C 通过，防止用空类交差。

<details>
<summary>第一轮提示与修法</summary>

地点是工作台通过关系指向的另一个对象。保留工具这个父类，把站点放到存在限制的目标位置。

~~~turtle
:MobileBench a owl:Class ;
    rdfs:subClassOf :Tool,
        [ a owl:Restriction ; owl:onProperty :locatedAt ; owl:someValuesFrom :Site ] .
~~~

重跑后只应剩 E、F。公理允许地点暂时没有名字。要求提交时能查到具体站点编号，还需要数据校验。

</details>

## 第二轮　为什么写了条件仍分不出电钻？

把有单工具记作 T，把“是工具且有一张维修单”记作 C。原文只写了 T ⊆ C。考虑一种解释，让 T 为空，C 包含电钻。这满足了单向包含，却把电钻留在 T 外。这个反例足以说明分类无法推出。

<details>
<summary>第二轮提示、完整答案与反作弊测试</summary>

业务人员承诺两个方向都成立。把 TicketedTool 的 `rdfs:subClassOf` 改为 `owl:equivalentClass`，保留整个交集。也可以用两条方向相反的子类公理。对照[参考模型](../../../examples/model-clinic/solution.ttl)和[检查器](../../../examples/model-clinic/CheckRepair.java)。

试试只给电钻手填 TicketedTool。F 会通过，E 仍失败，因为另一件符合条件的工具可以留在类外。再比较锯的两种解释，一种有尚未记录的维修单，另一种确实没有。没有更多事实时两种解释都成立，G 同时检查正反两边均无法推出。

</details>

## 交卷前，做一次破坏性预测

在最初的副本末尾加一行 `:b a owl:NamedIndividual, :MobileBench .`。再把相同的一行加进修复后的副本。两个文件哪个会失去一致性？哪个能推出存在地点但给不出名称？

<details>
<summary>核对并决定是否进入第三阶段</summary>

原版由 b 同时属于互斥类而矛盾，检查器会在 A 之前停止。修复版允许一个未命名的站点，仍然一致。交付模型、两轮失败编号和两个反例。若说不清空类，回看[第 3 章](03-thinking-in-models.md)。若把条件箭头画反，回看[第 8.2 节](08b-restrictions.md)。通过后进入[第 12 章](12-capstone.md)，检验能否把逻辑结论转成可查的数据。

</details>

对照 [OWL 2 的推理问题定义](https://www.w3.org/TR/owl2-direct-semantics/#Inference_Problems)和[其他领域中的互斥调试](field-guide.md#repair)。

---

[← 上一节 · 第十一章　选择语义、语言子集和工具](11-semantics-tools.md) · [下一节 · 第十二章　先跑一遍，认识三种实验结果 →](12-capstone.md)
