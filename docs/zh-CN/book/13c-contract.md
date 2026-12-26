# 13.3　坏数据为什么通过了校验？

[English](../../en/book/13c-contract.md) · [学习路线](../../../README.zh-CN.md) · [术语表](reference.md) · [开源项目精读](field-guide.md)

导入五张单，报告显示全部通过。你删去 L3 的 `a :Loan` 再验一次，仍然通过。下一张按类型筛选的周报里，L3 却消失了。先暂停改约束，问一个更早的问题。**谁被送进了检查？**

## 两扇入口，一套要求

如果只有 `sh:targetClass :Loan`，在这张没有其他类型依据的原始图上，删掉类型后的 L3 不再是目标。校验器没有对它运行那些必填规则。先打开[完整形状](../../../examples/loans/shapes.ttl)，把最前面三条分开读。

~~~turtle
:LoanShape a sh:NodeShape ;
    sh:targetClass :Loan ;
    sh:targetSubjectsOf :tool, :borrower, :out, :back ;
    sh:class :Loan .
~~~

- 第一条目标声明接收被识别为 Loan 的节点。即便一张单只有类型、其他栏位全空，也能送进来。
- 第二条接收使用这四个业务谓词之一作为出边的主语。L3 还有借用人和时间，因此能从这个入口进来。多个目标合起来取并集。
- 到了 `sh:class` 才提出要求。进入的节点必须是 Loan 的实例。缺少类型且没有合适的子类路径时，报告指出 L3 本身有问题。

```mermaid
flowchart LR
    a["按类型选中"] --> c["目标节点并集"]
    b["按业务属性选中"] --> c
    c --> d["节点本身是 Loan 吗"]
    c --> e["逐条检查属性值"]
    d --> f["报告节点级问题"]
    e --> g["报告属性路径"]
```

这四个谓词在本例专供借用单使用。若预约也复用 `:tool`，新入口会把预约误送进来。可以分开提交图，或用可靠的批次清单给出目标。若整张单在传输中消失，两扇入口都无能为力，需要与来源单号清单对账。

## 读懂日期条件为什么放在借出时间上

以下是 `sh:property` 的一个值。检查某张单时，先沿 `:out` 取出借出时刻，与**同一张单**的每个 `:back` 比较。

~~~turtle
[ sh:path :out ; sh:minCount 1 ; sh:maxCount 1 ;
  sh:datatype xsd:dateTime ; sh:lessThanOrEquals :back ]
~~~

借出必须恰好一个时间。归还可以暂缺，至多一个。没有归还值时，没有可违反大小关系的值对。因此 L2 能通过。若时间相等，允许立即归还。若要求“已经关闭的单据必须填归还时刻”，需要再定义关闭状态及相应条件。这个形状没有做出那项承诺。

## 从一条业务约定写出第一份形状

“每张借用单都必须交一个工具标识。”先圈出对象范围，再圈出沿哪条关系找值。最后问三件事，有几个、是不是标识、指到的东西是不是工具。把下面内容另存为 `study/one.ttl`。

~~~turtle
@prefix : <https://example.org/loans#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .

:OneTool a sh:NodeShape ;
    sh:targetClass :Loan ;
    sh:property [
        sh:path :tool ; sh:minCount 1 ; sh:maxCount 1 ;
        sh:nodeKind sh:IRI ; sh:class :Tool
    ] .
~~~

~~~sh
pyshacl -s study/one.ttl study/loans.ttl
pyshacl -s study/shapes.ttl study/loans.ttl
~~~

先在未改的五张单上跑，两条都应显示 `Conforms: True`。现在只把 `study/loans.ttl` 的 `:L3 a :Loan ; :tool :T102 ;` 改为 `:L3 :tool :T102 ;`，保留后面的借用人、时间，重跑。简版仍通过，完整版出现 `ClassConstraintComponent`，焦点 L3。这里退出码 1 表示发现违规。若看到语法错误，先核对分号，校验还没开始。

恢复类型，再另起一行加入 `:L3 :tool :T103 .`。这次两份报告都应指出 L3、tool、MaxCount。删掉新增行，两份回到通过。另试只保留 `:Lin` 作为工具值，一个 IRI 能通过数量和节点类型，却过不了 Tool 的类检查。最后还原 T102。

## 报告如何指向修复位置

[检验程序](../../../examples/loans/check.py)每次重读原始图，只做一项改动，关闭额外预推理。定位一条结果时，先看 `sh:focusNode` 是哪张单，再看 `sh:resultPath` 指哪栏，最后读 `sh:sourceConstraintComponent`。下表省略组件名末尾的 `ConstraintComponent`。

| 单独做的改动 | 焦点 | 路径 | 组件或结果 |
| --- | --- | --- | --- |
| 删掉 L1 借出时间 | L1 | out | MinCount |
| L2 再指向 T103 | L2 | tool | MaxCount |
| L2 在借出前归还 | L2 | out | LessThanOrEquals |
| L2 借出即归还 | — | — | 通过 |
| 删去 L3 的类型 | L3 | 无 | Class |
| 用会员 Lin 替换 L3 的工具 | L3 | tool | Class |
| 把 L2 的借出时刻改成外观相同的普通字符串 | L2 | out | Datatype |
| 删掉 L1 的借用人 | L1 | borrower | MinCount |
| 给 L2 两个不同的归还时间 | L2 | back | MaxCount |
| 新增只有 Loan 类型的 L5 | L5 | tool、borrower、out | 三条 MinCount |
| L1 借用人改为有会员类型的空白节点 | L1 | borrower | NodeKind |

特别留意第三行。报告指向检查起点 out。两边哪一个时间填错了，还得回看原始单据。节点级的 Class 结果可以没有路径。用固定的错误文本做测试，很容易被验证器换语言或换版本影响。

~~~sh
python examples/loans/check.py
~~~

**自测**　同一份 Turtle 里把完全相同的工具三元组写两遍，能触发 MaxCount 吗？如果写两个不同 IRI，又声明它们代表同一实物呢？

<details>
<summary>核对结果与边界</summary>

完全相同的三元组在图中只有一份。原始图中两个不同的 IRI 是两个值节点，这里的校验会报数量过多。作出 OWL 身份断言本身不会改写原始 RDF 节点。要先做身份归一化，就明确约定规范化后的输入和来源追踪方式，并分别测试前后的数据。

还有一种变化值得试。上游若先用定义域推断出 Loan，缺少显式类型的输入可能在推理后通过。若交换约定要求来源自己给出类型，就保留原始输入，在指定的图上验证。对于允许子类的图，`sh:class` 也不能单独保证某条类型三元组逐字出现。

</details>

依据见 [SHACL 主语目标](https://www.w3.org/TR/shacl/#targetSubjectsOf)、[类约束](https://www.w3.org/TR/shacl/#ClassConstraintComponent)、[跨字段比较](https://www.w3.org/TR/shacl/#LessThanOrEqualsConstraintComponent)和[验证结果](https://www.w3.org/TR/shacl/#results-validation-result)。

---

[← 上一节 · 13.2　为什么两笔借用算出了四次？](13b-weekly.md) · [下一节 · 第十四章　观察推理结果，定位矛盾 →](14-protege.md)
