# 19. 为什么有 21 件却只能先发 6 件

[English](../../en/book/19-decision.md) · [学习路线](../../../README.zh-CN.md) · [案例运行手册](../../../examples/fulfillment/README.md#简体中文)

一个危险的捷径是让模型直接把库存表按规格求和。即便算术正确，输入里也可能有两条重复余额、错误的箱规或未放行的批次。先把一次决定拆开，这样每一层都能给出自己的失败原因。

```mermaid
flowchart LR
    raw["原始图"] --> v{"SHACL 通过吗"}
    v -->|否| stop["停止并返回违规位置"]
    v -->|是| owl["物化放行与规格关系"]
    owl --> q["查询同仓批次和证据"]
    q --> calc["逐批换算并求和"]
    calc --> terms["按合同决定建议量"]
```

## 第一关　让坏数据暴露在推理之前

在[形状文件](../../../examples/fulfillment/shapes.ttl)中搜索 `LotContract`。沿着 B11 的 `reserved` 路径看，它要求一个非负整数，而且不能大于同一余额的 `onHand`。如果有人把预留从 3 改成 8，报告会指出 `lot/EAST/B11 reserved LessThanOrEqualsConstraintComponent`。这张单不能继续，因为输入已经自相矛盾。把负余额直接改成零会把源数据问题藏起来。

`sh:xone` 要求三个状态分支恰好一个成立。只给一个批次贴上“放行”总标签也不能通过，来源要说清是哪一种状态。OWL 的互斥公理能解释为什么放行和隔离冲突。源数据还需满足只有一个来源状态的交换约定。即使两种放行方式都能推出 Released，这份导出也不能同时报两种。

## 第二关　看查询为什么保留不能用的行

[查询文件](../../../examples/fulfillment/lots.rq)中的 `?line` 由宿主程序绑定为已授权的订单行。订单和批次共享同一个 `?warehouse` 变量，先排除西仓。规格从订单取得，再对每一批寻找两个证据。

~~~sparql
OPTIONAL { ?lot a f:Released . BIND(true AS ?releaseProof) }
OPTIONAL { ?lot f:matchesSpec ?spec . BIND(true AS ?specProof) }
~~~

`OPTIONAL` 的好处是找不到证据时，余额行还在。投影里的 `BOUND` 告诉我们对应的变量有没有绑定。若强制要求两条关系都匹配，最后也能算出 6 件，但销售追问“为什么跳过 B13”时就没有对应的记录了。

| 东仓批次 | 放行证据 | F7 适配证据 | 空闲件数 | 计入本次 |
| --- | --- | --- | ---: | ---: |
| B11 | 有 | 有 | 4 | 4 |
| B12 | 有 | 有 | 2 | 2 |
| B13 | 无 | 有 | 9 | 0 |
| B14 | 有 | 无 | 6 | 0 |

原始图里没有显式的 Released 和 matchesSpec。运行 OWL RL 规则后，两项证据齐全的批次从 **0 个变成 2 个**。实际库存没有增加。把 B14 排除，表示当前证据不能支持这笔分配。将来产品团队可以增加新的批准记录。普通查询里变量未绑定，不构成 OWL 的否定断言。

## 第三关　可用、可提议、已预留是三个问题

在[决策函数](../../../examples/fulfillment/pipeline.py)找到 `decide`。先求符合条件的空闲件数，再比较订单需求，最后读合同。

~~~sh
python examples/fulfillment/run.py --line SO-1042/10 --draft
python examples/fulfillment/run.py --line SO-1043/10 --draft
python examples/fulfillment/run.py --line SO-1044/10 --draft
~~~

| 订单行 | 需求 | 允许部分交付 | 可用 | 缺口 | 建议 | 仍待安排 | 结果 |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| SO-1042/10 | 8 | 是 | 6 | 2 | 6 | 2 | PARTIAL |
| SO-1043/10 | 8 | 否 | 6 | 2 | 0 | 8 | REVIEW |
| SO-1044/10 | 3 | 是 | 6 | 0 | 3 | 0 | FULL |

三条命令是同一快照下独立试算，不能把建议相加当成共可发 9 件。若要同时承诺多张订单，需要在库存服务里统筹分配和预留。无可用量时即使允许拆单也转复核。输入不完整则更早返回 STOP，此时没有可靠的数字可供报价。

**实验**　假设升级时误删了属性链，文件仍能解析，四个批次也都在。哪项结果先发生变化？

~~~sh
python examples/fulfillment/test_lab.py Lab.test_chain_is_necessary Lab.test_impossible_balance
~~~

<details>
<summary>核对两种失败</summary>

第一个测试在临时本体里删除链。放行结论仍在，所有批次都失去从 SKU 推出的适配证据。决策转为 REVIEW，不能生成草案。第二个测试故意让 B11 预留超过在手量，流程在 SHACL 处停止。两项测试均显示 ok，表示程序捕获了预期变化。若业务要求缺少这条关键公理时整批停服，应把第一项作为发布前的必过检查。

</details>

查阅 [SHACL](https://www.w3.org/TR/shacl/)、[SPARQL 1.1](https://www.w3.org/TR/sparql11-query/)和[规则物化的实现](field-guide.md#closure)。

---

[← 上一节](18-integration.md) · [下一节 →](20-agent.md)
