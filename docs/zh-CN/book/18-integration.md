# 18. 从四份业务导出到可追溯的图

[English](../../en/book/18-integration.md) · [学习路线](../../../README.zh-CN.md) · [案例运行手册](../../../examples/fulfillment/README.md#简体中文)

销售对建议里的两件替代货有疑问。仓库明明只剩一箱，为什么系统说两件？这一章从结果倒查到两份导出文件。你会发现，能读出一个数和能解释这个数，依赖的材料很不一样。

## 第一步　确认这四张表能不能放在一起

读[快照清单](../../../examples/fulfillment/data/manifest.json)。教学时钟固定在 2026 年 6 月 1 日 10:00 UTC，批次 F-0601-0955 的业务时刻是 09:55 UTC。四份导出由上游按同一截止点准备。实验要求批次完整、记录数吻合，快照不能来自未来，年龄最多 15 分钟。15 分钟是本例约定，实际值应由业务方根据库存变化速度制定。

| 来源与粒度 | 连接方式 | 本例如何处理异常 |
| --- | --- | --- |
| [ERP](../../../examples/fulfillment/data/erp.csv) 每条未履约订单行一行 | order + line 定位需求，customer 连合同 | 重复键拒收，未知客户交给形状检查 |
| [CRM](../../../examples/fulfillment/data/crm.csv) 每客户一条当前条款 | customer 连到 partial_allowed | 只接受明确的 true 或 false，未知条款停止 |
| [商品目录](../../../examples/fulfillment/data/catalog.csv) 每仓库物料码一条映射 | wms_code 连 SKU、规格、包装 | 拒绝歧义映射和单位冲突 |
| [WMS](../../../examples/fulfillment/data/wms.csv) 每仓每批一条余额 | warehouse + lot 标识余额，wms_code 查商品 | 未知物料或质量码停止，不默默跳过 |

这个数据集允许同一个订单号出现两次，因为行号不同。它也允许 B11 出现两次，因为仓库不同。相反，同仓同批出现两条余额就必须先查明原因。若来源实际按库位切分，需要先核实库位是否互斥、预留是批次级还是库位级。直接相加可能重复扣掉共享的预留。

## 第二步　跟着 B12 穿过映射

~~~text
EAST,B12,M-B,CERTIFIED,2,1,18
M-B,FILTER-B,F7,BOX,2
~~~

第一行来自 WMS，第二行来自目录。按字段名把它们连起来。`M-B` 识别的是仓库里的物料编码，`FILTER-B` 是统一 SKU，`F7` 是获批的目标规格。WMS 行末的 18 是版本，目录行末的 2 才是每箱件数。

```mermaid
flowchart LR
    a["仓库第 2 行"] --> l["EAST/B12"]
    l -->|物料码 M-B| sku["FILTER-B"]
    b["目录第 2 行"] --> sku
    sku --> p["每箱 2 件"]
    sku --> s["批准用于 F7"]
    l --> v["在手 2 箱 · 已预留 1 箱"]
    v --> n["空闲 2 件"]
    p --> n
```

运行以下命令。输出目录必须是新目录，避免覆盖上一份证据。默认不写文件。

~~~sh
python examples/fulfillment/run.py --draft --out audit-1042
~~~

依次查看三个文件。用编辑器搜索 IRI 的末尾即可，三元组排列顺序不影响结果。

1. `raw.ttl` 的 `lot/EAST/B12` 指向 `sku/FILTER-B`。余额节点通过 `prov:wasDerivedFrom` 指向 `source/F-0601-0955/WMS/2`，商品节点指向 `source/F-0601-0955/CATALOG/2`。这里从 1 开始数数据记录，不含表头。
2. `proofs.ttl` 只导出本例关注的放行与规格匹配结论。核对 B12 的两条新事实，再回到[本体](../../../examples/fulfillment/model.ttl)找出让它们成立的公理。文件保存结论，没有保存完整推导树。
3. `trace.json` 中的 `lots` 保留两个来源、数量、包装和版本，`order.sources` 保留订单与条款来源。还原计算得到 (2 − 1) × 2 = 2 件。

**谁可以看这些文件？** 本地管理员导出的原图与推断节选包含整个合成批次，含西仓。送给模型的是授权订单及东仓的工具返回值。接企业数据时要分开管理调试工件和用户答复，尤其不要把整批原图当作销售附件。行序号也只在冻结的导出文件内有意义，正式系统应保留源主键、导出版本和不可变快照。

## 第三步　故意让证据过期

~~~sh
python examples/fulfillment/run.py --now 2026-06-01T10:10:01Z
~~~

这条命令预期以非零状态停止并显示 `STALE_OR_FUTURE`。同一批次在 10:10:00 恰好 15 分钟，仍可进入流程。超时一秒，程序既不回答零库存，也不回退到上一次的草案。先获取新批次。

**自测**　上游把一行旧库存换成另一行，记录总数没变，清单能发现吗？如果 CRM 实际只更新到昨天，又该怎么做？

<details>
<summary>答案与接入真实系统的做法</summary>

数量检查抓不住等量替换。上游需要按源系统提供截止点、主键清单或内容校验值，核对每份导出的完整性。用时间上能对齐的版本重放，不能只取各表最后一次同步时间。条款有效期必须覆盖决策时点。无法证明时停止自动建议，并让负责人处理。样例信任上游给出的统一清单。

若数据来自数据库，可把[映射代码](../../../examples/fulfillment/pipeline.py)中的主键模板、列到属性映射和连接条件与 [W3C R2RML](https://www.w3.org/TR/r2rml/) 对照。这里直接读取 CSV。来源关系采用 [PROV-O](https://www.w3.org/TR/prov-o/#wasDerivedFrom)。

</details>

---

[← 上一节](17-design.md) · [下一节 →](19-decision.md)
