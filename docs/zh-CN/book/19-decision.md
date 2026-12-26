# 19. 为什么有 21 件却只能先发 6 件

[English](../../en/book/19-decision.md) · [学习路线](../../../README.zh-CN.md) · [案例运行手册](../../../examples/fulfillment/README.md#简体中文)

本章修改的是[第 18 章](18-integration.md)生成的练习表。请先确认 `stage4/import_stock.py` 可以恢复数据。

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

### 在自己的数据里制造一次故障

只改生成的 `stage4/data/wms.csv`，找到 `EAST,B11,M-A,INSPECTED,7,3,31`，把倒数第二列 3 临时改成 8，保存。西仓 B11 和原始 `stock.csv` 都保持不动。

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --draft --lang zh
~~~

预期非零退出。把错误从左往右读。`STOP SHACL` 表示原图没过关，`lot/EAST/B11` 给出对象，`reserved` 定位到列，`LessThanOrEqualsConstraintComponent` 说明预留量违反了“不超过在手量”的比较。此时没有可解释的库存结论。打开形状文件，找 `sh:path f:reserved`，再找同一组方括号里的 `sh:lessThanOrEquals f:onHand`。下面从完好的旧表重新生成，恢复后应重新得到 6 件。

~~~sh
python stage4/import_stock.py
python examples/fulfillment/workshop.py mapping stage4
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --draft --lang zh
~~~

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

### 跟着一个变量走一遍

在第 18 章导出的 `trace.json` 里找到 `lots` 数组。用 B13 代入查询，先在纸上填空。程序把 `?line` 固定为 SO-1042/10，第一行图模式就把 `?warehouse` 和 `?spec` 固定为 EAST、F7。余额图模式接纳东仓 B13。它通过 M-A 对应的商品获批用于 F7，所以第二个可选块能绑定 `?specProof`。第一个块找不到放行证明。于是 `matched=true`、`released=false`、`eligible=false`、`free=9`。把最后两个量分开存，才能解释“有货却没算”。

**自己算一次 B14。** 在 `proofs.ttl` 搜到它的 `matchesSpec`，为什么 `trace.json` 仍然显示 `matched=false`？

<details>
<summary>检查你有没有在查询中途换掉规格</summary>

图上那条边指向 F9。可选块用的是订单已绑定的 F7。换成一个新变量 `?anySpec` 就会把“满足客户要求”偷换成“有过任意批准”，可用量会从 6 虚增至 12。用 B14 做回归用例，既要看规格值，也要看最后的总数。

</details>

## 第三关　可用、可提议、已预留是三个问题

在[决策函数](../../../examples/fulfillment/pipeline.py)找到 `decide`。先求符合条件的空闲件数，再比较订单需求，最后读合同。

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --line SO-1042/10 --draft --lang zh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --line SO-1043/10 --draft --lang zh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --line SO-1044/10 --draft --lang zh
~~~

| 订单行 | 需求 | 允许部分交付 | 可用 | 缺口 | 建议 | 仍待安排 | 结果 |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| SO-1042/10 | 8 | 是 | 6 | 2 | 6 | 2 | PARTIAL |
| SO-1043/10 | 8 | 否 | 6 | 2 | 0 | 8 | REVIEW |
| SO-1044/10 | 3 | 是 | 6 | 0 | 3 | 0 | FULL |

**决策顺序**　先把所有 `eligible=true` 的 `free` 相加。可用量达到需求，按需求数建议。否则，只有“还有货”和“客户接受拆单”同时成立，才按可用量建议。其余转人工，建议为 0。最后分别算 `max(0, 需求 − 可用)` 和 `需求 − 建议`。拿第二行复算，你应能解释为什么缺口为 2，待安排却为 8。

三条命令是同一快照下独立试算，不能把建议相加当成共可发 9 件。若要同时承诺多张订单，需要在库存服务里统筹分配和预留。无可用量时即使允许拆单也转复核。输入不完整则更早返回 STOP，此时没有可靠的数字可供报价。

## 不用参考订单，给新客户算一次

换一条从未出现过的订单。客户 C88 要 5 件 F9，不接受拆单。先想想以前被排除的哪个批次会变得有用。复制一份已通过检查的基础数据，这样不影响第 22 章验收。

~~~sh
python -c "import shutil; shutil.copytree('stage4/data', 'stage4/new-order')"
~~~

只改 `stage4/new-order/` 下的文件。用纯文本编辑器保留表头和英文半角逗号。每次在文件末尾另起一行。

1. `crm.csv` 追加 `C88,false`。用小写布尔值，未知条款要回源核对。
2. `erp.csv` 追加 `SO-2000,30,C88,EAST,F9,5`。这里的行号 30 是业务编号，和 CSV 中第几行无关。
3. `manifest.json` 将 `rows` 中的 `erp` 改为 5、`crm` 改为 3。另取批号 `F-0601-0956` 和截止点 `2026-06-01T09:56:00Z`。本练习假设其余两表在这一分钟内没有变化。生产环境应由来源系统证明这一点。

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/new-order --line SO-2000/30 --draft --out stage4/new-audit --lang zh
~~~

<details>
<summary>核对新订单，判断自己是否接入了正确数据</summary>

只有 B14 计入，`FULL`，可用 6，建议 5。核对 `stage4/new-audit/trace.json` 的 `order.sources` 指向新批次的 ERP 第 5 条与 CRM 第 3 条，草案只取 B14 五件。把需求在这份练习副本里改为 7，再用新的输出目录重试，应为 `REVIEW`、缺口 1、待安排 7。恢复到 5 再继续。

`ROW_COUNT` 先核对清单。`forCustomer ClassConstraintComponent` 检查 C88 的拼写以及是否真的导入 CRM。`NOT_IN_SCOPE` 先核对 `--data`、`--line` 和仓库。练习验收器 `mapping` 固定按原始样本对账，新客户实验用 `run.py` 验证。

</details>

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
