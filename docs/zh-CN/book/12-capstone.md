# 第十二章　把本体用起来：新增北区服务点

[English](../../en/book/12-capstone.md) · [学习路线](../../../README.zh-CN.md)

现在你可以把本体一路做到交付。目标是让图谱自动发现北区负责人覆盖的工具、查出短期借用，并对录入错误有明确的反馈。先把问题和预期结果看完，再尝试建模。正文末尾有参考答案。

## 第一步　从一次更小的实验开始

先跑[快速实验](../../../README.zh-CN.md#跑一次实验)，观察同一个 SPARQL 查询在推理前查到零条，推理后查到两条。然后查看缺资产编号时 SHACL 的报告。若你对查询和形状还不熟，走一遍[查询与校验练习](../05-query-validation.md)。这一步使用小模型，方便看懂执行顺序。

再打开扩展的 [OWL 2 DL 案例](../../../examples/owl2/library.ttl)。它使用自己的命名空间，单独打开即可。[运行说明](../../../examples/owl2/README.md)提供了 DL Profile 和 HermiT 的验证方法。也可按 [Protégé 操作步骤](../06-protege.md)打开这个单文件，直接启动推理机，无需再追加原快速实验的实例。

## 第二步　写预期，不急于写公理

| 能力问题 | 已知输入 | 正确结果 |
| --- | --- | --- |
| 北区负责人阿米娜覆盖哪些新设备？ | 阿米娜管理北区，电锯平时存放在北区 | 推出阿米娜覆盖电锯 |
| 电锯是不是已存放工具？ | 电锯是电动工具，平时存放在北区，北区是服务点 | 推出电锯属于 StoredTool |
| 计划 6 小时的一笔电锯借用是不是短期借用？ | 给出借用对象和已经归一化的小时数 | 推出该借用属于 ShortLoan |
| 未填写存放点的工具是否处于未存放状态？ | 只知道它是 Tool | 正反两面都不确定 |
| 同一电锯是否可以有两个互不相同的常设存放点？ | 加入北区与东区彼此不同的断言，录入两个常设存放点 | 扩展本体不一致 |

建模时问自己“我是不是因为希望结果正确，又把结果抄进了输入？”这里只提交已确认的原始事实，让推理机自己计算衍生结论。若把所有派生类型和关系都手工写进输入，就无法验证公理真的足够。

## 第三步　运行、追踪、修改

将 `examples/owl2/library.ttl` 复制到练习目录，命名为 `north.ttl`。根据上表追加北区事实，保留文件开头的前缀声明。想直接核对结果，可以先复制本章“参考建模与核对”里的 Turtle 片段，追加到文件末尾。以下命令都在练习目录中执行。

先检查一致性并分类，再用 SPARQL 匹配 `lib:amina lib:coversTool ?tool`。如果环境不提供 SPARQL 蕴涵，就在包含推理结果的图上查询。保留原始事实可以让你在修改公理后重新计算结果。

用[同一版 ROBOT](../../../examples/owl2/README.md#简体中文)把推理结果写到新文件。把以下查询保存为 `north.rq`，然后把命令里的 `/path/to/robot.jar` 改成下载的文件路径。

~~~sparql
PREFIX lib: <https://example.org/ontology-course/library#>
SELECT ?tool WHERE { lib:amina lib:coversTool ?tool . }
~~~

~~~sh
java -jar /path/to/robot.jar reason --reasoner hermit --input north.ttl \
  --axiom-generators "ClassAssertion PropertyAssertion" --include-indirect true \
  --output north-inferred.ttl query --query north.rq north.csv
~~~

`north.csv` 应得到一行 `https://example.org/ontology-course/library#saw`。如果对未推理的 `north.ttl` 直接运行这条查询，就没有匹配行。

## 第四步　分别制造一个逻辑冲突和一次校验失败

先追加 `lib:saw lib:normallyKeptAt lib:eastSite .`，重跑上面的命令。预期推理机报告本体不一致。对照第九章解释是哪三个前提同时造成冲突，然后撤掉刚才添加的三元组。

再从[快速实验](../../../examples/tool-library/shapes.ttl)复制 `shapes.ttl` 到练习目录，把第一行改成 `@prefix lib: <https://example.org/ontology-course/library#> .`，把 `sh:targetClass lib:Tool` 改成 `sh:targetNode lib:saw`。这次只检查电锯。使用快速实验的 Python 环境运行下面的命令，确认得到 `Conforms: True`。

~~~sh
pyshacl -s shapes.ttl north.ttl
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

## 迁移题　换一个领域还会做吗？

换成课程管理。在纸上建模“选课”这件事。区分课程、一次开课和一条报名记录。为“报名的人是谁”“课程一定有一个已登记教师吗”“某学生是否未报名”分别写出需要的事实和机制。画出一个会使错误模型暴露的例子，比如同一门课在两个学期由不同教师开设。先把能力问题和预期答案写下来，再决定哪些条件应写 OWL、哪些交给 SHACL 或业务查询。

[Primer 内容在本仓库中的对应章节](coverage.md) · [返回学习路线](../../../README.zh-CN.md)
