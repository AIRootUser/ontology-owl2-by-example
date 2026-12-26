# 第二阶段过关　修好一份能打开的错误本体

[English](../../en/book/11b-repair.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [开源项目精读](field-guide.md)

借用库要把移动工作台纳入盘点。工作人员还想自动找出有维修单的工具。上一版模型可以打开，推理机也说整体一致。但建模人员试着登记第一台移动工作台时，本体立刻矛盾。已挂维修单的电钻也没出现在名单上。

**任务**　打开[第 6 章](06-rdf-to-owl.md#desk)生成的 `study/repair.ttl`，它是[待修模型](../../../examples/model-clinic/starter.ttl)的副本。保留原有实物、维修单和“工具与站点互斥”的约定。用通用公理修复两处问题。先用纸笔做也可以。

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

先画两张小图。第一张图区分“属于哪个类”和“与谁有关”。第二张图把 D、E 的箭头各画一次。预测哪些检查会失败，再运行命令。按[第 7 章](07-core-owl.md#probe)准备 JDK 17 与 `study/robot.jar`，从仓库根目录运行。

~~~sh
java -cp study/robot.jar examples/model-clinic/CheckRepair.java study/repair.ttl
~~~

初始文件应报告 **B、C、E、F** 失败，进程返回非零。修复后重跑同一命令，整体检查与 A 至 G 应全部通过。

```mermaid
flowchart TD
    a["能加载且符合 DL"] --> b{"整体有模型吗"}
    b -->|没有| c["先隔离矛盾事实"]
    b -->|有| d{"工作台能有实例吗"}
    d -->|不能| e["查看互斥的父类"]
    d -->|能| f["分别测试定义的两个方向"]
    f --> g["对照电钻与锯"]
```

<a name="gui-repair"></a>

## 用 Protégé 区分“这个类必须为空”和“本体不一致”

1. 按[桌面版图解](14-protege.md#open)安装，用 **File → Open…** 打开尚未修改的 `study/repair.ttl`。截图用的是内容相同的 `starter.ttl`。确认上方是 `clinic`，按[启动步骤](14-protege.md#reasoner)运行 HermiT 并勾选 **Show Inferences**。
2. 进 **Entities → Classes**。在左侧 **Class hierarchy** 标题下方靠右的位置，把 **Asserted** 换成 **Inferred**，展开 `owl:Thing → owl:Nothing`，点 `MobileBench`。只看到 `owl:Thing` 时，点名字左边的小三角。
3. 对照右下角。**SubClass Of** 有两个父类，**Equivalent To** 里多出推理得到的 `owl:Nothing`。前者告诉你登记一台工作台要满足哪些要求，后者告诉你这些要求无法同时满足。底栏仍是 **Reasoner active**，因为还没有任何事实要求存在一台工作台。

![推理类树中 MobileBench 位于 owl:Nothing 下，右侧显示 Site 和 Tool 两个父类](../../../examples/protege/bench.png)

在 **Entities → Individuals → drill** 记下 **Types**，顺便确认右边是 `hasTicket job7`。做下面两轮修改时，用文本编辑器保存副本，每轮用 **File → Open…** 重新打开，问是否复用当前窗口时选 **No**。在新窗口启动 HermiT，避免读到旧结果。

## 每轮只替换一段，保留失败证据

先定位 `:MobileBench a owl:Class` 到句号为止的整段。第一轮用下文的修法**替换原段**。若只把正确段落追加在末尾，原有的错误父类仍然生效。第二轮只改 `:TicketedTool` 下面的一个谓词。每轮保存后重跑上方命令，把以 `FAIL` 开头的字母抄下来。

| 版本 | 失败 | 下一步先查什么 |
| --- | --- | --- |
| 起点 | B C E F | 能不能有一台真实工作台 |
| 换掉错误父类 | E F | 条件足够时能不能自动归类 |
| 改定义方向 | 无 | 留意 G，锯的未知是否保留 |

前两轮结尾的 `AssertionError: Review` 是验收反馈。若一项字母都没打印，先看是否是 Turtle 解析失败、前缀错了或模型已经不一致。这里用的是 `:` 和 `clinic#`，不能直接粘贴借用库的 `lib:`。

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

<details>
<summary>用同一个个体复核两次修改</summary>

第一轮后，推理树中 `MobileBench` 应回到 `Tool` 下，电钻仍缺少 `TicketedTool`。第二轮后，再点 `drill`。下图使用参考文件 `solution.ttl`。原有的 `Tool` 和 `hasTicket job7` 没变，新增的推理类型是 `TicketedTool`。若它是你手填的，回头查 E。再点 `saw`，面板没有列出该类型，正反两面是否都推不出仍要看 G。

![参考解中电钻保留 hasTicket job7，浅黄色的 TicketedTool 来自推理](../../../examples/protege/ticket.png)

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
