# 14.2　一次改动会让哪些答案失效？

[English](../../en/book/14b-regression.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [开源项目精读](field-guide.md)

你接手了周报。有人希望把周日最后一秒也包括进来，顺手改了比较符。另一位同事认为按类型找单据已经足够，删掉一条目标声明。两次改动都能正常解析。怎样在下一次报表发出前，证明它们改变了答案？

## 先留一份可重复的基准

按[首页](../../../README.zh-CN.md#跑一次实验)安装依赖。在仓库根目录运行下方命令。脚本只读磁盘上的样例，每一组校验都在独立图中改变事实。查询部分有意逐步加单，观察答案怎样变化。

~~~sh
python examples/loans/check.py
~~~

应看到 12 个形状场景、1 个连接计数对照和 6 个周报场景，最后是 `All loan checks passed.`。注意 `PASS L3 missing type (False | …)` 的两层意思。False 表示数据未通过形状，PASS 表示程序正确拦住了它。时间尾部的 `+00:00` 和 `Z` 都表示 UTC。

```mermaid
flowchart LR
    a["固定数据和预期"] --> b["运行原版"]
    b --> c["只改一个条件"]
    c --> d["定位第一条不同的结果"]
    d --> e["保留能揭示差异的最小样例"]
    e --> f["修复后重跑所有场景"]
```

## 实验一　多算一张单，为什么多出一件工具？

打开[第 6 章](06-rdf-to-owl.md#desk)生成的[周报](../../../examples/loans/weekly.rq)副本 `study/weekly.rq`。只把时间上界的 `<` 改成 `<=`。先写下可能多出来的单号，再运行。

~~~sh
python examples/loans/check.py --query study/weekly.rq
~~~

<details>
<summary>检查第一处差异</summary>

第一处失败是 `FAIL week`。原来 T102 只有 L3 一次，现在下一周的 L4 也进来了，整组达到门槛。结果多出 T102、2、6 月 8 日零点、L4、小林。保留 L3 和 L4 就能重现这个差异。周日最后一秒本就在原区间内，恢复严格上界。用下一周零点作为排除边界还可以覆盖带小数的最后一秒。

</details>

## 实验二　一次漏检为什么让测试失败？

打开[形状](../../../examples/loans/shapes.ttl)副本 `study/shapes.ttl`。只删除以 `sh:targetSubjectsOf` 开始的那一整行。

~~~sh
python examples/loans/check.py --shapes study/shapes.ttl
~~~

<details>
<summary>解读预期与实测</summary>

第一处差异是 `FAIL L3 missing type`。测试期待焦点 L3、没有路径、Class 约束失败。实际得到通过和空结果列表。L3 连目标集合都没进，不能靠再加一个必填字段解决。把那行恢复。再看只剩类型的 L5，它由另一个入口发现，同时缺工具、借用人和借出时间。

</details>

## 独立作业　只看数据和要求重写

合上参考答案。拿[原始快照](../../../examples/loans/loans.ttl)和[形状约定](13c-contract.md)独立重写两份文件。查询接口固定为 `?tool ?count ?latest ?loan ?who` 五列，按实物 IRI、借用单 IRI 升序排列，次数为整数，时间保留原数据类型。工具和借用人都要求一个 IRI，分别指向 Tool 和 Member。借出和归还均用 dateTime。时间窗口和并列规则见[周报题](13b-weekly.md)。

**从空文件开始。** 新建 `study/report.rq` 与 `study/contract.ttl`。不要覆盖实验一、二的副本。按下面的顺序做，每一步都可以看到中间结果。

| 写到哪一步 | 先问自己 | 可观察的结果 |
| --- | --- | --- |
| 只匹配单、工具和时间，按时间过滤 | 为什么 L4 不属于本周 | L1、L2、L3，共三张 |
| 只按工具分组，加 COUNT 和 MAX | 标签会不会改变计数 | T101 两次、T102 一次 |
| 加门槛，再把整段放入外层花括号 | 回表时共用了哪些变量 | 工具和最新时刻同时相等，取回 L2、小林 |
| 从第 13.3 节的单条形状开始 | 哪些单根本进不来 | 删类型的 L3 暴露目标遗漏 |
| 补全目标、类型、借用人及两个时间 | 不填归还时间会怎样 | L2 仍应通过，逆序时间要被拦住 |

第一条命令读自己的五张单，第二条用自己的形状检查它们。两步独立运行。下面原有的联合测试再把你的两个文件放到更多快照中验证。若联合测试报列名错误，检查最终 SELECT 的别名与顺序。结果一样但排序不同，也会影响按行比较。

~~~sh
python examples/practice.py query study/loans.ttl study/report.rq
pyshacl -s study/contract.ttl study/loans.ttl
~~~

~~~sh
python examples/loans/check.py --query study/report.rq --shapes study/contract.ttl
~~~

交一张变更记录，写清 **输入版本、只改了什么、第一条变化、保留的反例、恢复后结果**。程序比较行为，允许不同写法。有限样例不能证明任何输入上都正确。再自己造一个能击穿错误实现的样例。

<details>
<summary>加试与答案</summary>

一种坏实现把“本周使用次数”写成“本周不同借用人数”。让同一个人连续借同一件工具两次，次数应为二，人数为一。测试最后一组用 T103 覆盖了它。再加一个新例子，可以让两件工具的最后借用都发生在同一秒，但借用人不同，专门检查回查单据时是否误按时间单独连接。试着解释哪几行会错配。

</details>

## 在结课项目里沿用这套检查

验收[北区项目](15-north-site.md)时，分别保存推理结论、查询行和校验报告。依赖升级后，先用原始数据重跑，再引入新数据。若查询少一行，先比较显式事实和推理产物，然后检查匹配条件。若报告突然没有违规，先统计检查对象。需要把违规查询接入构建时，参考 [ROBOT 的做法](field-guide.md#verify)。

---

[← 上一节 · 第十四章　观察推理结果，定位矛盾](14-protege.md) · [下一节 · 第十五章　结课项目 · 为北区建模并验收 →](15-north-site.md)
