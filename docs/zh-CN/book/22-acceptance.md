# 22. 第四阶段项目 · 接入一个新供应商

[English](../../en/book/22-acceptance.md) · [学习路线](../../../README.zh-CN.md) · [案例运行手册](../../../examples/fulfillment/README.md#简体中文)

若从项目页直接进入，先按[运行手册](../../../examples/fulfillment/README.md#简体中文)完成第 16–18 章的三个检查点。

采购部门接入了一家新供应商。东仓多到一箱滤芯。客户 C42 不接受拆单，上一轮 SO-1043/10 因为只有 6 件可用而转人工。销售说“多了一箱，肯定够了吧？”请用自己的数据副本回答。先别翻答案。

## 项目简报

- 仓库新物料码是 M-D，产品团队确认统一 SKU 为 FILTER-D，已批准用于 F7。每箱 3 件，允许拆箱。
- 09:58 收到东仓 B15 余额，在手一箱，预留零箱，版本 1。此时尚在隔离。
- 09:59 质量负责人完成认证放行，版本变成 2。其他数据未变。两批导出均在教学时钟的有效期内。
- 保持原有订单、合同和仓库权限。每一步要记录结果、理由和证据。只在练习副本里模拟各部门更新，正式系统必须让各自的负责人发布新版本。

```mermaid
flowchart LR
    a["新增 B15"] --> b["物料映射缺失"]
    b --> c["补齐商品资料"]
    c --> d["已适配，仍待检"]
    d --> e["新批次确认放行"]
    e --> f["重新核算并审批"]
    f --> g["检查结余与回执"]
```

## 先交一份变更判断

先别写代码。在 `stage4/brief.md` 下面接着写。供应商、商品、批次和证书里，哪些需要在这次变更中有独立身份？哪一项变化才会使你修改 OWL？拿第 17 章的图，试着给新货画一条能通到 F7 的路径。

<details>
<summary>评审一次“要不要加类”</summary>

这一次新增的是 FILTER-D 和 EAST/B15 两个个体。现有商品关系、包装字段和放行规则足以回答问题。新增供应商的名字没有参与决策，先不引入供应商类。如果改成“只有指定供应商在指定日期签发、尚未撤销的证书有效”，证书就需要自己的编号、签发方、覆盖批次、有效期与撤销记录。让业务服务在指定时刻核实证据，才能把有效的放行事实交给图。单靠旧的 `CERTIFIED` 字符串会丢失证书过期这一反例。

</details>

开工前确认 `stage4/model.ttl` 和 `stage4/data/wms.csv` 都已完成。用第 17、18 章的检查命令分别拿到 `PASS model` 和 `PASS mapping`。接下来保留原始快照以及两份独立的变更快照，这样可以重放每个决定。

## 第一轮　先看接入失败

~~~sh
python examples/fulfillment/supplier.py stage4/held --data stage4/data
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/held --line SO-1043/10 --draft --lang zh
~~~

[准备脚本](../../../examples/fulfillment/supplier.py)创建新目录并加入一条仓库记录。第二条命令预期失败。记录错误码和批次，说明为什么此时不能继续沿用昨天的商品目录。若 `stage4/held` 已存在，请从上次停下的位置继续。重做整套作业时，从第 16 章初始化新目录，并在后续所有命令里替换 `stage4`。

## 第二轮　只补商品映射

打开 `stage4/held/catalog.csv`，根据表头和简报补一行。`stage4/held/manifest.json` 里 `rows` 下的 `catalog` 行数也要同步。此轮不要修改仓库状态。在运行前写下 B15 的规格匹配、放行和计入数量三项预期。

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/held --line SO-1043/10 --draft --out stage4/held-audit --lang zh
~~~

<details>
<summary>对照前两轮</summary>

第一轮应停止在 `UNMAPPED_STOCK lot/EAST/B15`。第二轮在目录末尾加入 `M-D,FILTER-D,F7,BOX,3`，清单中 catalog 改为 4。B15 的 matched 为 true，released 为 false，新增可用量为 0。C42 仍转人工。查看 `stage4/held-audit/trace.json` 中 WMS 第 6 条和目录第 4 条。若此时已经能满足整单，检查有没有绕过放行条件。

</details>

## 第三轮　让质量部门提供新证据

先复制已补齐映射的快照。下面的复制命令只运行一次，目标目录必须尚未存在。

~~~sh
python -c "import shutil; shutil.copytree('stage4/held', 'stage4/released')"
~~~

只编辑 `stage4/released/` 里的两个文件。把 `wms.csv` 最后一行改成 `EAST,B15,M-D,CERTIFIED,1,0,2`。把 `manifest.json` 中的 `batch` 改为 `F-0601-0959`，`as_of` 改为 `2026-06-01T09:59:00Z`。行数保持不变。打开 `stage4/held/wms.csv` 核对旧记录仍然是 HOLD。

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/released --line SO-1043/10 --draft --simulate approve --out stage4/released-audit --lang zh
python examples/fulfillment/workshop.py grade stage4
~~~

第二条命令直接检查你的本体、初始数据、待检和放行两份源文件。它重新运行推理、离线 Agent 和模拟预留，不依赖你保存的日志，也不调用语言模型。看到 `released/wms/6` 就查放行目录中仓库表的第六条数据。修好后直接重跑 `grade`，不用重建目录。保留 `stage4/held-audit/trace.json` 与 `stage4/released-audit/trace.json` 解释差异。

<details>
<summary>验收数字和反例</summary>

~~~text
PASS model | P,C released | H held | SKU -> T1
PASS mapping | 5 WMS rows | East and West B11 separated | sources preserved
PASS held | REVIEW | 6 | no draft
PASS released | FULL | 9 | 4+2+2 | B15 left 1 | receipts 1
~~~

现在东仓有 3 个合格批次，可用量 4 + 2 + 3 = 9，需求 8，缺口 0。整单条件满足，草案依次分配 4、2、2。批准后 B15 还剩 1 件，只有一张回执。如果你分配了 9 件，就把“能供多少”误当成了“客户要多少”。

加试分两步运行。先执行下面第一行，只在新副本 `stage4/other-spec/catalog.csv` 把 FILTER-D 的批准规格改成 F9，保存后执行第二行。

~~~sh
python -c "import shutil; shutil.copytree('stage4/released', 'stage4/other-spec')"
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/other-spec --line SO-1043/10 --draft --out stage4/other-audit --lang zh
~~~

B15 仍然放行，F7 证明消失，可用量回落到 6，C42 再次转复核。正式变更要给这种目录修订独立的版本。

</details>

## 脱离滤芯案例，再设计一次

一家维修服务商想派人上门。A 区工单需要高压维修资格，服务窗是 14:00–16:00。技师甲资质有效但 15:00 已有约。乙全程空闲，证书却在 15:30 到期。丙有覆盖全程的资格和空档，但只服务 B 区。请先写出对象、身份、来源系统、可推导的关系、需要计算的条件和最终动作，再判断能否自动派单。

<details>
<summary>换行业后仍能用的设计方法</summary>

工单行用工单号和行号定位，技师用人员编号，证书用签发机构和证书号，排班记录用班次号和版本。工单系统负责服务区和时间窗，资格库负责证书覆盖的技能，排班服务负责占用。可以沿“技师持有证书 → 证书覆盖技能”推导拥有相关资历的线索。再分别核验证书覆盖全窗、没有冲突、服务区匹配。三人各缺一项，转人工。让乙续证到 17:00 后重测，乙应成为候选。审批前再插入一条占用，预期旧方案失效。Agent 只能查证据和生成草案，最终占用由排班服务检查版本。若你只替换了名词却保留了库存加总公式，就漏掉了时间区间这一核心变化。

</details>

## 从教学案例走到企业交付

| 验收项 | 本次要交的材料 | 走向生产还要做什么 |
| --- | --- | --- |
| 业务定义 | 订单行粒度、单位、允许拆箱与拆单的区别 | 让商品、仓储和合同负责人分别签认 |
| 数据证据 | 两份快照的行数、来源标识、B15 的两个证明 | 为每个来源保存截止点、版本及不可变导出 |
| Agent 行为 | 一次只查合同、一次生成草案、一次权限拒绝 | 对真实角色做行级授权，复核工具日志和敏感字段 |
| 执行结果 | 正常批准、重复请求、版本冲突三组余额及回执 | 对接真实库存事务与持久化审批服务 |
| 变更发布 | 对照旧客户与新供应商的结果差异 | 先在只读环境重放历史订单，按版本比较建议变化 |

若发布后建议量异常上涨，先停止自动生成新草案，保留输入与回执。回到最后一组已验证的映射、本体、形状和策略，使用当前可信数据重新计算。已经提交的真实预留必须走库存服务的核销或释放流程，回退本体文件不会撤销交易。

**最后一道迁移题**　如果新供应商只允许整箱分配，9 件可用还能原样交付 8 件吗？

<details>
<summary>检查你是否真正掌握了需求边界</summary>

现有分配 4、2、2 会拆开 B15，违反新约定。可以尝试 B11 三件、B12 两件、B15 整箱三件，合计八件。为 SKU 增加分配步长，并让分配器搜索满足步长、库存和需求的组合。只改最后一行的四舍五入会漏掉可行解。当前程序约定允许拆箱，此题是下一次设计变更。

</details>

---

[← 上一节](21-approval.md) · [全书自测](coverage.md) · [开源项目精读](field-guide.md)
