# 17. 企业本体的边界、身份和公理

[English](../../en/book/17-design.md) · [学习路线](../../../README.zh-CN.md) · [案例运行手册](../../../examples/fulfillment/README.md#简体中文)

设计会上，仓库说“滤芯 B12 可用”，产品经理说“FILTER-B 可用”，销售说“客户这单可用”。三句话的主语不同。把它们都做成一个 `available=true`，一旦换客户、换仓库或换时间，就很难解释到底哪一条需要改。

## 先找出变化速度不同的东西

拿一张纸，各画一个“产品目录”“订单”“仓储”“合同”的框。每个框只放自己能维护的事实。把跨框关系读成完整句子。下一张图中，B12 和订单行最终都指向 F7，因此它们能相遇。

```mermaid
flowchart LR
    line["订单行 SO-1042/10"] -->|requiresSpec| sp["规格 F7"]
    line -->|forCustomer| c["客户 C17"]
    line -->|atWarehouse| w["东仓"]
    lot["批次余额 EAST/B12"] -->|atWarehouse| w
    lot -->|hasSKU| sku["SKU FILTER-B"]
    sku -->|approvedFor| sp
    lot -.->|matchesSpec| sp
    lot -->|类型| q["Certified"]
    q -->|子类| r["Released"]
```

| 对象 | 本例中的身份 | 不能从它推出什么 |
| --- | --- | --- |
| OrderLine 订单行 | 订单号与行号。`line/SO-1042/10` | 同一订单的另一行可以由西仓履约 |
| Specification 规格 | 产品团队维护的要求，例如 F7 | 相同规格的 SKU 不必是同一种商品 |
| SKU 库存商品单元 | 统一商品编码，例如 FILTER-B | 仓库码 M-B 只在当前映射表中对应它 |
| StockLot 当前批次余额 | 仓库与批号，例如 `lot/EAST/B12` | 西仓的同名批次身份独立 |
| Customer 客户 | CRM 的 C17 | 同一客户的未来合同不会永远保持今天的条款 |

**为什么没有单独的合同类？** 本例中每个客户在当前快照只有一条适用于所有订单的有效拆单条款，布尔值放在客户上即可。如果 C17 同时给两个项目签了不同条款，原有设计就无法表示。此时引入 Contract 和 ContractTerm，订单行指向采用的合同版本，条款带生效区间。匹配出零份或两份适用合同时转复核。不要把两个布尔值都放回客户，再随便取一个。

## 从一张图推两条不同的结论

打开[业务本体](../../../examples/fulfillment/model.ttl)。下方节选使用其中的前缀。

~~~turtle
f:Inspected rdfs:subClassOf f:Released .
f:Certified rdfs:subClassOf f:Released .
f:Released owl:disjointWith f:Quarantined .
f:matchesSpec owl:propertyChainAxiom ( f:hasSKU f:approvedFor ) .
~~~

第一条证明沿着**类层级**走。B12 通过供应商认证，被标为 Certified。所有 Certified 都是 Released，于是 B12 已放行。这个约定由本案例的质量部门给出。若新供应商的证书只允许送检，就不能把它映射为 Certified。

第二条证明沿着**关系**走。B12 的商品是 FILTER-B，产品目录明确批准 FILTER-B 用于 F7。属性链让推理机得到 B12 matchesSpec F7。它没有说 B12 只能用于 F7，也没有让两种同规格的商品成为同一对象。把链倒过来写会要求先从批次出发找到一条 approvedFor 边，当前图没有这条前提。

两条结论互相独立。B13 适配但没有放行，B14 放行但缺少 F7 的适配证据。只测 B11、B12 这两个正例，即便实现忘了其中一个条件，也能在表面上通过验收。

## 什么时候该用 OWL，什么时候该用别的机制？

| 业务句子 | 放在哪里 | 原因 |
| --- | --- | --- |
| 所有已验收批次都属于放行批次 | OWL 子类 | 跨订单复用，能推出新的类型 |
| 每条余额必须带明确的版本号 | SHACL | 检查提交数据实际给了几个值 |
| 一箱两件，扣除预留后还有几件 | 查询结果上的数值计算 | 单位明确，计算过程可复核 |
| 库存不足且客户不接受部分交付 | 业务策略 | 条款可能变化，按指定快照作决定 |
| 同一件货不能被两个审批同时占用 | 库存服务事务 | 需要在写入时检查共享状态 |

OWL 的普通蕴涵具有单调性。增加事实不会自动撤销先前结论。今天已放行、明天被召回，如果在同一对象上简单追加 Quarantined，就撞上了互斥关系。本实验每批重建图。要查历史，可以把稳定的物理批次与带时间的余额观察分开，像[电池测量](10b-observations.md)那样让每个观察独立关联时间、版本和状态。

**设计评审题**　两个工厂合并后都出现 EAST/B12。原标识还够用吗？能否给“批号”声明 OWL 键，让系统自动去重？

<details>
<summary>核对身份边界</summary>

原键依赖单企业和统一仓库编码。先给仓库加企业或来源系统的命名范围，维护经审核的仓库对照，之后再生成批次 IRI。重复导入要在映射层检测。直接把批号设为 OWL 键可能推导出错误的身份相等，使两家工厂的证据混在一起。可用“同号、不同仓、不同余额”做反例。

</details>

回看[属性链与键](09-property-rules.md)和 [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/)。

---

[← 上一节](16-business.md) · [下一节 →](18-integration.md)
