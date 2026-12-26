# 第十五章　结课项目 · 为北区建模并验收

[English](../../en/book/15-north-site.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [按主题查阅](coverage.md)

<a name="p-13"></a>

这是一次从已知事实出发的独立建模。请交付 `north.ttl`、查询、校验形状和一张实际结果表。先读五个能力问题，试着只写输入，完成后再展开参考答案。

## 第一步　确认材料与环境

使用 [OWL 2 DL 案例](../../../examples/owl2/library.ttl)。不要混入西区练习副本。先按[第 14 章的命令行路线](14-protege.md#cli)准备 JDK 17 和 ROBOT，再激活[第 12 章的 Python 环境](12-capstone.md)。想用 Protégé 对照，请先完成第三步的事实录入，再看[图形界面复核](#gui-north)。

```mermaid
flowchart LR
    a["amina"] -->|managesSite| n["northSite"]
    s["saw"] -->|normallyKeptAt| n
    l["loanNorth"] -->|forTool| s
    l -->|durationHours| h["6"]
    a -.->|coversTool| s
```

实线由你录入。虚线必须由公理导出。北区与东区不同，北区资产由 `north` 发行，电锯编号是 `T-301`。

## 第二步　写预期，不急于写公理

| 能力问题 | 已知输入 | 正确结果 |
| --- | --- | --- |
| 北区负责人阿米娜覆盖哪些新设备？ | 阿米娜管理北区，电锯平时存放在北区 | 推出阿米娜覆盖电锯 |
| 电锯是不是已存放工具？ | 电锯是电动工具，平时存放在北区，北区是服务点 | 推出电锯属于 StoredTool |
| 计划 6 小时的一笔电锯借用是不是短期借用？ | 给出借用对象和已经归一化的小时数 | 推出该借用属于 ShortLoan |
| 未填写存放点的工具是否处于未存放状态？ | 只知道它是 Tool | 正反两面都不确定 |
| 同一电锯是否可以有两个互不相同的常设存放点？ | 加入北区与东区彼此不同的断言，录入两个常设存放点 | 扩展本体不一致 |

建模时问自己“我是不是因为希望结果正确，又把结果抄进了输入？”这里只提交已确认的原始事实，让推理机自己计算衍生结论。若把所有派生类型和关系都手工写进输入，就无法验证公理真的足够。

<details>
<summary>需要一点提示</summary>

先列出分站、负责人、电锯和借用四个名字。检查原文件中的定义域、子属性和属性链，把能推出来的结论留给推理机。

</details>

## 第三步　运行、追踪、修改

按[第 6 章](06-rdf-to-owl.md#desk)执行过 `python examples/practice.py init` 后，打开它准备的独立副本 `study/north.ttl`。根据上表追加北区事实，保留文件开头的前缀声明。想直接核对结果，可以先复制本章“参考建模与核对”里的 Turtle 片段，追加到文件末尾。下面所有命令从仓库根目录执行，`study/` 是练习目录。

先检查一致性并分类，再用 SPARQL 匹配 `lib:amina lib:coversTool ?tool`。如果环境不提供 SPARQL 蕴涵，就在包含推理结果的图上查询。保留原始事实可以让你在修改公理后重新计算结果。

用[同一版 ROBOT](../../../examples/owl2/README.md#简体中文)把推理结果写到新文件。按[第 7 章](07-core-owl.md#probe)放好 `study/robot.jar`。把以下查询保存为 `study/north.rq`。先查原图，再导出推理图和结果。

~~~sparql
PREFIX lib: <https://example.org/ontology-course/library#>
SELECT ?tool WHERE { lib:amina lib:coversTool ?tool . }
~~~

~~~sh
python examples/practice.py query study/north.ttl study/north.rq
java -jar study/robot.jar reason --reasoner hermit --input study/north.ttl --axiom-generators "ClassAssertion PropertyAssertion" --include-indirect true --output study/north-inferred.ttl query --query study/north.rq study/north.csv
~~~

`north.csv` 应得到一行 `https://example.org/ontology-course/library#saw`。如果对未推理的 `north.ttl` 直接运行这条查询，就没有匹配行。

### 复核另外两项分类

在引入冲突之前，把下面的内容保存为 `study/types.rq`。用下一组命令的第一行查询刚才生成的结果图。应返回两行。它们说明电锯满足已存放工具定义，借用满足短期定义。

~~~sparql
PREFIX lib: <https://example.org/ontology-course/library#>
SELECT ?item ?type WHERE {
    VALUES (?item ?type) {
        (lib:saw lib:StoredTool)
        (lib:loanNorth lib:ShortLoan)
    }
    ?item a ?type .
}
~~~

~~~sh
java -jar study/robot.jar query --input study/north-inferred.ttl --query study/types.rq study/types.csv
java -cp study/robot.jar examples/Probe.java study/north.ttl unlocatedTool a StoredTool
~~~

`VALUES` 只列出要检查的两对候选。最后的 `?item a ?type` 才逐对向图取证。删掉这一行，两对会无条件返回，原图上也会冒出假阳性。第 4 问用第二行直接复核原文件中的 `unlocatedTool`，应得到 UNKNOWN。

<a name="gui-north"></a>

### 用 Protégé 追查电锯为什么归阿米娜负责

在引入第二个常设点之前，用 **File → Open…** 打开已经追加北区事实的 **`study/north.ttl`**。标题栏中的本体名仍是 `library`，看路径末尾的文件名。原版 `library.ttl` 没有北区事实，导出的 `north-inferred.ttl` 又已经写入了结论。按[第 14 章](14-protege.md#gui)切到短名显示，启动 HermiT 并勾选 **Show Inferences**。

进 **Entities → Individuals**，点 `amina`。右下方有两条不同来历的关系。你只填了 `managesSite northSite`，推理机补出了 `coversTool saw`。这也解释了为什么在原始文件中直接匹配第二条关系会得到零行。

![amina 的原始管理关系和推理出的 coversTool saw 同时显示](../../../examples/protege/amina.png)

点 **coversTool saw** 那行的 **?**。把解释窗口中的五行按箭头顺序重排一遍。先从 `saw normallyKeptAt northSite` 出发，用子属性公理得到 `saw keptAt northSite`。用逆属性把方向翻过来，得到 `northSite stores saw`。这时才能从 `amina managesSite northSite` 接着往前走，经由属性链得到 `amina coversTool saw`。若只看见两个箭头都指向北区，先检查这一步翻转。

![推理解释列出两条事实、子属性、逆属性和属性链公理](../../../examples/protege/chain.png)

<details>
<summary>继续在同一窗口复核电锯、借用单和未知地点</summary>

关闭解释框。点 `saw`，比较右边的常设关系和一般关系，以及左边的 `PowerTool` 和 `StoredTool`。再点 `loanNorth`，确认数字 6 在借用单的 **Data property assertions** 下，`ShortLoan` 也出现在借用单上。不要在电锯上找借用时长。

![电锯从常设存放点推得 keptAt 和 StoredTool](../../../examples/protege/saw.png)

![loanNorth 指向电锯，时长 6 小时，推理类型是 ShortLoan](../../../examples/protege/loan.png)

最后点 `unlocatedTool`。这里只列出 `Tool`，没有列出 `StoredTool`。面板留白不能证明否定，回到上面的探针核对 `UNKNOWN`。界面可以帮你定位推导，提交用的 CSV 仍须按第三步导出。

</details>

## 第四步　分别制造一个逻辑冲突和一次校验失败

先追加 `lib:saw lib:normallyKeptAt lib:eastSite .`，重新执行第三步里读取 `north.ttl` 的 `reason --reasoner hermit` 命令。旧的 `north-inferred.ttl` 不会随输入自动刷新。预期推理机报告本体不一致。对照第九章解释是哪三个前提同时造成冲突，然后撤掉刚才添加的三元组。

再打开[快速实验形状](../../../examples/tool-library/shapes.ttl)的独立副本 `study/north-shapes.ttl`，把第一行改成 `@prefix lib: <https://example.org/ontology-course/library#> .`，把 `sh:targetClass lib:Tool` 改成 `sh:targetNode lib:saw`。这次只检查电锯。使用快速实验的 Python 环境运行下面的命令，确认得到 `Conforms: True`。

~~~sh
pyshacl -s study/north-shapes.ttl study/north.ttl
~~~

把电锯记录末尾的 `lib:issuerCode "north" ;` 改为 `lib:issuerCode "north" .`，再删除下一行资产编号。这样 Turtle 语法仍然正确。分别重跑 ROBOT 和 pySHACL，看看哪一个能指出缺少编号。

<details>
<summary>参考建模与核对</summary>

把下面的原始事实追加到扩展案例副本。

~~~turtle
lib:northSite a owl:NamedIndividual, lib:BranchSite ;
    owl:differentFrom lib:eastSite .
lib:amina a owl:NamedIndividual ;
    lib:managesSite lib:northSite .
lib:saw a owl:NamedIndividual, lib:PowerTool ;
    lib:normallyKeptAt lib:northSite ;
    lib:issuerCode "north" ;
    lib:assetCode "T-301" .
lib:loanNorth a owl:NamedIndividual ;
    lib:forTool lib:saw ;
    lib:durationHours 6 .
~~~

1. `normallyKeptAt` 传递到其上位属性 `keptAt`，再由逆关系推出北区存放电锯。沿 `managesSite` 与 `stores` 的链得到 `coversTool`。
2. 电锯是 Tool，北区是 Site，符合 StoredTool 定义。
3. `forTool` 的定义域推出 `loanNorth` 是 Loan，6 位于闭区间 1 至 24，符合 ShortLoan 定义。
4. 添加 `lib:saw lib:normallyKeptAt lib:eastSite .` 后，功能性要求北区和东区相同，显式差异要求它们不同，一致性检查失败。
5. 删去第二条地点后再删掉编号，模型依旧可以一致。键没有要求编号存在，提交用的 SHACL 形状才会报告缺少编号。

</details>

## 第五步　交给别人复算

恢复电锯的编号和分号，确认只剩一个常设点。把两条导出命令再跑一遍，留下干净的 CSV。下方命令另起临时目录，从**本次提交的事实**重新推理并执行你写的查询，不读取旧 CSV。输入为 `study/north.ttl`、`study/north.rq`、`study/types.rq`、`study/north-shapes.ttl` 和 `study/robot.jar`。最后应出现 `PASS North`。

~~~sh
python examples/practice.py north
~~~

| 要保留的证据 | 预期 | 偏离时首先检查 |
| --- | --- | --- |
| 直接查两条查询 | 都是 0 行 | 是否把答案写回原图或读了旧推理文件 |
| 推理再查 | saw 一行，分类两行 | 沿 amina → northSite ← saw 逐个核对完整 IRI，再检查时长是否为整数 |
| 把管理关系拿掉 | 覆盖结果消失，分类仍两行 | 若还有结果，检查查询是否真正匹配负责关系 |
| 单独把 6 改为 25 | 覆盖仍在，只查到 StoredTool | ShortLoan 未命中，在开放世界下仍不能推出它的否定 |
| 分别缺号、多号、错类型 | saw 的 assetCode 分别触发 MinCount、MaxCount、Datatype | 若全部通过，先检查形状的命名空间与目标 |
| 加第二个不同常设点，随后撤回 | 先不一致，再恢复 | 这是第四步的手动冲突实验，要另存记录 |

验收器按本题给定的名字、列名和原始事实核对。若要接入第三家分站，先替换问题里的负责人、站点、物品和发行方，重画新的预期表，尤其确认跨站重号是否允许。只有这些决定做完，才值得把同一套方法搬到[下一阶段的企业数据](16-business.md)。

**选做，检查练习环境。** 若想判断是自己的作业还是环境有问题，可在仓库根目录运行 `python examples/test_practice.py`。[七项回归测试](../../../examples/test_practice.py)会在临时目录用书中的代码块重建样例，覆盖第一张图、维修单改派、西区可选列、并列周报、规则扩展、推理探针及北区验收。没有 `study/robot.jar` 时两项 Java 相关测试会标记为跳过。看到 `skipped` 就不能当作全套通过。

## 迁移题　换一个领域还会做吗？

换成课程管理。在纸上建模“选课”这件事。区分课程、一次开课和一条报名记录。为“报名的人是谁”“课程一定有一个已登记教师吗”“某学生是否未报名”分别写出需要的事实和机制。画出一个会使错误模型暴露的例子，比如同一门课在两个学期由不同教师开设。先把能力问题和预期答案写下来，再决定哪些条件应写 OWL、哪些交给 SHACL 或业务查询。

<details>
<summary>迁移题与交付自查</summary>

同一门课有春秋两次开课，教师分别是甲、乙。每条报名关联学生和某次开课。查教师时先定位开课，否则会把两个学期的教师混起来。提交时的必填教师交给 SHACL，认定未报名需要核实相应学期的完整名单或明确的否定证据。

- **完成**　北区查询一行，分类查询两行，保留原始输入和两份输出。
- **能解释**　分别重现两地点冲突与缺编号违规，解释为何前者由推理机发现，后者由形状发现。
- **能迁移**　用课程例子写一个新的反例。若只能复述电钻例子，回到第 5 章重画事件。

</details>

[Primer §13](https://www.w3.org/TR/owl2-primer/#Appendix:_The_Complete_Sample_Ontology)

**第三阶段过关**　把[周报的两次故障记录](14b-regression.md)和北区的交付放在一起。任选一处错误，说清它改变的是逻辑结论、查询行还是提交资格。再从[开源项目精读](field-guide.md)中选择一个新领域重做一次。

---

[← 上一节 · 14.2　一次改动会让哪些答案失效？](14b-regression.md) · [结课复习 · 逐项自测](coverage.md) · [下一节 · 企业备件履约 →](16-business.md)
