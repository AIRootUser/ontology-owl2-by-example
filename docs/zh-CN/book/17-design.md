# 17. 企业本体的边界、身份和公理

[English](../../en/book/17-design.md) · [学习路线](../../../README.zh-CN.md) · [案例运行手册](../../../examples/fulfillment/README.md#简体中文)

直接从本章开始时，先按[第 16 章](16-business.md)初始化 `stage4/`，再回来写本体。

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
| Warehouse 仓库 | 统一仓库编码，例如 EAST | 同名仓库在别的企业可能有另一套编码 |
| Customer 客户 | CRM 的 C17 | 同一客户的未来合同不会永远保持今天的条款 |

**为什么没有单独的合同类？** 本例中每个客户在当前快照只有一条适用于所有订单的有效拆单条款，布尔值放在客户上即可。如果 C17 同时给两个项目签了不同条款，原有设计就无法表示。此时引入 Contract 和 ContractTerm，订单行指向采用的合同版本，条款带生效区间。匹配出零份或两份适用合同时转复核。不要把两个布尔值都放回客户，再随便取一个。

## 动手建模，从业务句子走到第一份文件

打开第 16 章创建的 `stage4/model.ttl`，保留开头三行。`f:` 是本项目词汇的地址缩写，`owl:` 和 `rdfs:` 引用标准词汇。后面所有数据和查询都用同一个 `f:` 地址，哪怕只差末尾的 `#`，也会变成另一套词。下面分两次保存，每次都跑一遍。先别看完整模型。

**第一步，圈出业务里会重复出现的种类。** “东仓的 B12 是一个批次余额，关联商品 FILTER-B，有两箱在手。”明天会有另一个批次，所以 `StockLot` 是类。`lot/EAST/B12` 是类中的一个具体对象，由导入程序生成。若把 B12 建成类，每到一批货就得改一次词汇表。

**第二步，沿箭头追问终点。** 以后还要查 FILTER-B 的包装和批准规格，所以 `hasSKU` 指向有自己身份的对象。两箱里的 2 只参与比较和计算，所以 `onHand` 指向一个整数。F7 虽然看上去像字符串，却要让订单和多个商品同时指向它，它需要统一身份。纸上先写这几行，再给每个词选类型。

| 句子的起点 | 关联另一个对象 | 记录一个值 |
| --- | --- | --- |
| 订单行 | 客户、仓库、需求规格 | 需求件数 |
| 批次余额 | 仓库、SKU、推导出的适配规格 | 在手、预留、版本 |
| SKU | 批准规格 | 每包装件数 |
| 客户 | 本题无需再连其他对象 | 是否接受拆单 |

**第三步，声明词汇。** 按上表先自己写几行。展开后补齐，使用随书程序约定的名称。`a` 读作“属于”，末尾的句点结束一条声明。现在还没说哪些批次可以放行。

<details>
<summary>第一段，追加到 model.ttl 的词汇声明</summary>

~~~turtle
f:OrderLine a owl:Class .
f:Customer a owl:Class .
f:Warehouse a owl:Class .
f:Specification a owl:Class .
f:SKU a owl:Class .
f:StockLot a owl:Class .
f:Released a owl:Class .
f:Inspected a owl:Class .
f:Certified a owl:Class .
f:Quarantined a owl:Class .

f:forCustomer a owl:ObjectProperty .
f:atWarehouse a owl:ObjectProperty .
f:requiresSpec a owl:ObjectProperty .
f:hasSKU a owl:ObjectProperty .
f:approvedFor a owl:ObjectProperty .
f:matchesSpec a owl:ObjectProperty .

f:requested a owl:DatatypeProperty .
f:partialAllowed a owl:DatatypeProperty .
f:packSize a owl:DatatypeProperty .
f:onHand a owl:DatatypeProperty .
f:reserved a owl:DatatypeProperty .
f:revision a owl:DatatypeProperty .
~~~

</details>

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --draft --lang zh
~~~

预期 `REVIEW`，有证据的批次为 `0 → 0`。批次和数量都还在，程序却找不到两条必需的证明。这里先用标准数据隔离模型的问题。`--model` 选择本体文件，省略它会加载书里的成品。

## 从一张图推两条不同的结论

现在写出“验收通过或认证通过都足以放行”和“沿商品找到批准规格”这两条有方向的规则。批次余额与订单行不能是同一个东西。放行与隔离在同一快照也不能同时成立。先自己把它们写成公理，然后核对。

<details>
<summary>第二段，在声明后追加公理</summary>

~~~turtle
f:StockLot owl:disjointWith f:OrderLine .
f:Released rdfs:subClassOf f:StockLot .
f:Quarantined rdfs:subClassOf f:StockLot .
f:Inspected rdfs:subClassOf f:Released .
f:Certified rdfs:subClassOf f:Released .
f:Released owl:disjointWith f:Quarantined .
f:matchesSpec owl:propertyChainAxiom ( f:hasSKU f:approvedFor ) .
~~~

</details>

~~~sh
python examples/fulfillment/workshop.py model stage4
python examples/fulfillment/run.py --model stage4/model.ttl --draft --lang zh
~~~

先看 `PASS model`，再看 `0 → 2` 和 `PARTIAL`。检查器用陌生批号测试验收 P、认证 C、隔离 H 和缺少批准的商品。它检查本题词汇与关键推断，不能替代完整一致性检查。若看到 `DECLARE`，补对应声明。`TURTLE` 先检查报错行和上一行的句点、前缀及括号。`qa=C Released` 说明认证到放行的路径断了。可与[随书模型](../../../examples/fulfillment/model.ttl)逐行比较。

第一条证明沿着**类层级**走。B12 通过供应商认证，被标为 Certified。所有 Certified 都是 Released，于是 B12 已放行。这个约定由本案例的质量部门给出。若新供应商的证书只允许送检，就不能把它映射为 Certified。

第二条证明沿着**关系**走。B12 的商品是 FILTER-B，产品目录明确批准 FILTER-B 用于 F7。属性链让推理机得到 B12 matchesSpec F7。它没有说 B12 只能用于 F7，也没有让两种同规格的商品成为同一对象。把链倒过来写会要求先从批次出发找到一条 approvedFor 边，当前图没有这条前提。

两条结论互相独立。B13 适配但没有放行，B14 放行但缺少 F7 的适配证据。只测 B11、B12 这两个正例，即便实现忘了其中一个条件，也能在表面上通过验收。

**试着只改一个地方。** 在你的文件里把属性链临时改成 `( f:approvedFor f:hasSKU )`，再跑上面的两行。第一行应报 `matchesSpec`，第二行会退回 `REVIEW`。恢复顺序并复测。再想想，若把 `Certified` 与 `Released` 写成等价类，会额外断言什么？这会让只经过厂内验收的 B11 也被推成供应商认证，审计时就凭空多了一张证书。写每条公理时都要找一个不允许反推的样本。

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
