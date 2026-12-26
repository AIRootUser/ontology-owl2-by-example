# 怎么读一个陌生的本体项目

[English](../../en/book/field-guide.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md)

按你手里的问题选一站。每站先读一个小文件或一段函数，回到本仓库改一个条件，再解释结果。可以先做本地题，外网不可用时也能学。链接固定到查阅时的提交，方便对照行号。运行环境沿用[课程依赖](../../../requirements.txt)，无需安装这七个项目的开发版。

## 第一阶段之后　跟着对象走

<a name="observation"></a>

### 1 · W3C 空间数据工作组，为什么要给事件起名字？

看 [SOSA 气压计实例的两次观测](https://github.com/w3c/sdw/blob/7bd73ac1f7e19a252db2f68a6c0d6f96c0094687/ssn/integrated/examples/iphone_barometer-sosa.ttl#L20-L53)。从同一个传感器往回找观测。两次记录共享设备，被测对象也一样，却各有自己的结果和时间。第二次还展示了如何把结果单独建成资源。选一个节点作为问题起点，会改变你能保留的上下文。

回到[第 5 章](05-design-method.md)，用这种方法解释同一人两次借同一件工具。如果只保留“借过”这条二元关系，两次会压成一条。交一张标了两次事件编号的图，再用[电池读数](10b-observations.md)复查。读懂这一步只需要 RDF 的主语、谓词、宾语。

## 第二阶段　从症状找到公理

<a name="repair"></a>

### 2 · OBO Academy，为什么推理后一个类跑到了最底下？

读 [Disjointness 教程](https://github.com/OBOAcademy/obook/blob/adb7b803f30d79e47ceb42f40f4c9778dab404bb/docs/tutorial/disjointness.md#L14-L44)，留意新增的互斥公理、原有的两条子类关系和推理视图中的 Nothing。要迁移的是解释冲突的方法。生物学上的分类决策仍由对应领域的专家负责。

在[维修题](11b-repair.md)里圈出三条相关公理。删掉互斥也能让工作台重新可能存在，但 A 会失败。更稳妥的修法保留领域事实，把“位于”画成关系。写下你保住了什么约定。

### 3 · OWLAPI，三个相邻的问题为什么要分开问？

在 [OWLReasoner 接口](https://github.com/owlcs/owlapi/blob/dee53400f3da0fe009bd50af1285b28095fa5178/api/src/main/java/org/semanticweb/owlapi/reasoner/OWLReasoner.java#L367-L458)内依次找 `isConsistent`、`isSatisfiable`、`isEntailed`。注意参数从整个本体的状态，变到类表达式，再变到具体公理。OWLAPI 提供接口，本课程通过 HermiT 回答问题。

翻开[检查器](../../../examples/model-clinic/CheckRepair.java)，定位 B、E、F。B 问能否存在一台工作台，E 问通用的充分条件，F 只问一件电钻。给电钻直接填类型，F 可以通过，E 仍然失败。这是实例验证和规则验证的差别。

<a name="closure"></a>

### 4 · OWL-RL，推断出来的边什么时候能被查询？

读 [Closure.py 的规则循环](https://github.com/RDFLib/OWL-RL/blob/17c8bc4af6f76aa048d702e72ff56e706b176a61/owlrl/Closure.py#L307-L333)。本轮遍历已有三元组，暂存新增结果，再写入目标图。有新结果就继续。这样上一轮推出的边可以成为下一轮的前提。

对照[快速实验](../../../examples/tool-library/run.py)，找出两次查询之间的 `expand`。在纸上画“电钻属于电动工具，电动工具属于工具，工具属于资产”，标出推理前已经写明的边。规则物化能改变普通查询看见的图。它无法替代第二阶段针对任意 DL 表达式的可满足性检查。

## 第三阶段　从一行结果追到执行方式

<a name="query"></a>

### 5 · RDFLib，一行查询结果究竟代表什么？

看 [本地图查询示例](https://github.com/RDFLib/rdflib/blob/4cbe65507412fd8fde82453b2acbd63e0d2ed4ed/examples/sparql_query_example.py#L24-L36)。它先读图，再遍历查询结果，按变量名取值。查询只投影被认识的人。假如两个人都认识 Jo，Jo 可以出现两行。

打开[标签诊断查询](../../../examples/loans/fanout.rq)，把纸上的“人”换成“借用单”，把两种来源换成两个标签。解释为何行数为 4、事件数为 2。若计算金额，先按单聚合再连接展示信息。两张金额相同的单据用金额去重，会凭空少一笔。

<a name="validation"></a>

### 6 · pySHACL，一次校验为什么返回三样东西？

看 [双文件示例的调用参数](https://github.com/RDFLib/pySHACL/blob/e1967ac1222045f4d66b6bbb61d27a91ac26ca37/examples/two_file_example.py#L67-L76)。返回值分别表达是否符合、结构化报告和人读文本。该示例请求 RDFS 推理，还要求序列化报告图。照搬设置时要注意，序列化后的内容不能直接当 RDFLib Graph 遍历。

比较[借用单检查](../../../examples/loans/check.py)中的 `check_shapes`。这里关闭额外预推理并直接读取图。删掉 L3 类型后，预期焦点是 L3，路径为空。若你想在推理后校验，先写出有哪些补全会让原来缺失的字段变得可见。

<a name="verify"></a>

### 7 · ROBOT，怎样让数据问题使构建失败？

阅读 [verify 命令说明](https://robot.obolibrary.org/verify.html)和[失败分支](https://github.com/ontodev/robot/blob/37d514d2ac8970b6ce7b9f5cfe83ba08dc97e9d8/robot-command/src/main/java/org/obolibrary/robot/VerifyCommand.java#L127-L141)。一种实用约定是让查询只返回违规行。在默认设置下，行数大于零就让命令失败。若拿“列出所有正常工具”的查询去验，正常记录就会触发失败。

试着写一条检查，找出有借出时间却没有工具的单。先预测原图，再删除 L1 的工具边。

~~~sparql
PREFIX : <https://example.org/loans#>
SELECT ?loan WHERE {
  ?loan :out ?time .
  FILTER NOT EXISTS { ?loan :tool ?tool }
}
~~~

<details>
<summary>答案与适用范围</summary>

在本课原始快照上应返回零行。删除 L1 的工具边后返回 L1。这个查询只能看到有借出时间的记录，无法发现连时间也缺的单。配合第 13.3 节的多种目标、形状检查和批次对账，才能区分漏填、漏检和整条记录丢失。这里使用 ROBOT 的验收思路，练习查询由 RDFLib 在原始图上执行。

</details>

## 如何再读第八个仓库

从你要回答的一个问题出发，留下五样东西。写明上游版本和文件位置，抄下自己的问题，画最小输入，做一次只改一个条件的实验，再给出结论不适用的场景。向本书[贡献](../../../CONTRIBUTING.md)时同步中英文和实测结果。
