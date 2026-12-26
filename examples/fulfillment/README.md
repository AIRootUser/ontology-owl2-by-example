# 企业备件履约 · Enterprise parts fulfillment

[简体中文](#简体中文) · [English](#english)

## 简体中文

**想自己做一套？** 先按下方说明装好依赖。以下命令展示每一步的检查入口，两步之间需要完成对应章节的编辑。已有 `stage4/` 时跳过初始化。所有练习只使用可信的本地本体和合成数据。

| 顺序 | 需要做的事 | 在仓库根目录执行 |
| --- | --- | --- |
| [16](../../docs/zh-CN/book/16-business.md) | 写业务问题，准备目录 | `python examples/fulfillment/workshop.py init stage4` |
| [17](../../docs/zh-CN/book/17-design.md) | 在前缀下写类、关系和公理 | `python examples/fulfillment/workshop.py model stage4` |
| [18](../../docs/zh-CN/book/18-integration.md) | 写转换脚本并生成仓库表 | `python examples/fulfillment/workshop.py mapping stage4` |
| [19](../../docs/zh-CN/book/19-decision.md)–[21](../../docs/zh-CN/book/21-approval.md) | 用自己的文件决策，按第 20 章选接本地模型 | `python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --draft --lang zh` |
| [22](../../docs/zh-CN/book/22-acceptance.md) | 保留 held 与 released 两份快照再验收 | `python examples/fulfillment/workshop.py grade stage4` |

**想先跑参考案例？** 下面的短命令使用随书文件。省略 `--model` 或 `--data` 会分别使用随书本体或数据。离线只问合同可用 `--contract`。查看 `trace.json` 中的 `rounds` 可以逐轮核对允许的工具与实际选择。

销售想知道东仓能先为 SO-1042/10 准备多少件 F7 滤芯。读[第 16 章](../../docs/zh-CN/book/16-business.md)先手算，再核对程序。案例只用合成导出文件，默认不联网。用 Python 3.12 按[首页](../../README.zh-CN.md#跑一次实验)安装依赖，在仓库根目录运行。

~~~sh
python examples/fulfillment/run.py --draft --simulate race
python examples/fulfillment/test_lab.py
~~~

**先看三行**　推理前后符合条件的批次从 0 个变成 2 个。PARTIAL 表示可用 6 件、缺口 2 件。STALE_DRAFT 表示审批时 B12 版本已变，模拟预留全部回滚，B11 仍有 4 件，B12 剩 1 件。去掉 `--simulate race` 就只生成内存草案。去掉 `--draft` 则只解释结果。

| 想试什么 | 在 `run.py` 后添加的参数 |
| --- | --- |
| 比较不接受拆单的客户 | `--line SO-1043/10 --draft` |
| 库存足够的订单 | `--line SO-1044/10 --draft` |
| 观察重复提交，同一回执只计一次 | `--draft --simulate retry` |
| 导出原图、推断节选、工具轨迹到新目录 | `--out audit-demo` |
| 检验越权拒绝或过期停止，预期非零退出 | `--line SO-1042/20` 或 `--now 2026-06-01T10:11:00Z` |

[第 20 章](../../docs/zh-CN/book/20-agent.md)演示用本地 Ollama 代替固定策略。先启动 Ollama，拉取模型后再执行下方命令。模型评测独立于离线测试。只有模型路线接受自由文本。模型只选工具，服务端计算数量。所有预留均在内存 SQLite 模拟。

~~~sh
ollama pull qwen3:0.6b
python examples/fulfillment/run.py --ollama qwen3:0.6b --draft --ask "请根据库存生成一份备货草案。"
python examples/fulfillment/eval_model.py
~~~

练习入口见[第 22 章](../../docs/zh-CN/book/22-acceptance.md)。请使用合成数据。`--out` 是管理员调试导出，含全批数据和提问文本，请勿提交本地输出。固定仓库、时钟和审批开关用于教学，接入真实系统需替换为受控的身份、数据和交易服务。

## English

**Build your own version.** Install the dependencies below first. Complete the chapter edits between these checkpoints. Skip initialization if you already have a `stage4/` folder. Use only trusted local ontologies and synthetic data.

| Chapter | Work to complete | Run from the repository root |
| --- | --- | --- |
| [16](../../docs/en/book/16-business.md) | Scope the question and initialize a folder | `python examples/fulfillment/workshop.py init stage4` |
| [17](../../docs/en/book/17-design.md) | Write classes, properties and axioms below the prefixes | `python examples/fulfillment/workshop.py model stage4` |
| [18](../../docs/en/book/18-integration.md) | Write the adapter and generate the warehouse table | `python examples/fulfillment/workshop.py mapping stage4` |
| [19](../../docs/en/book/19-decision.md)–[21](../../docs/en/book/21-approval.md) | Make decisions on your files. Optionally connect a local model in Chapter 20 | `python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --draft --lang en` |
| [22](../../docs/en/book/22-acceptance.md) | Preserve both held and released snapshots for grading | `python examples/fulfillment/workshop.py grade stage4` |

**Try the reference first.** The short commands below use the supplied files. Omitting `--model` or `--data` selects the reference ontology or dataset respectively. Use `--contract` to check terms offline. Inspect `rounds` in `trace.json` to compare allowed tools and selections.

How many F7 filters can East propose for SO-1042/10? Solve [Chapter 16](../../docs/en/book/16-business.md) on paper first. The default path uses synthetic exports and works offline. Follow the [Python 3.12 setup](../../README.md#try-the-lab), then run from the repository root.

~~~sh
python examples/fulfillment/run.py --draft --simulate race --lang en
python examples/fulfillment/test_lab.py
~~~

**Read three results.** Inference changes the number of qualifying lots from zero to two. PARTIAL means six available and a shortage of two. STALE_DRAFT means B12 changed before approval. The attempted reservation rolls back, leaving four units on B11 and one on B12. Remove `--simulate race` for a draft only. Omit `--draft` as well for an explanation.

| Experiment | Flags after `run.py --lang en` |
| --- | --- |
| A customer requiring a complete delivery | `--line SO-1043/10 --draft` |
| Sufficient inventory | `--line SO-1044/10 --draft` |
| Retry the same reservation for one receipt | `--draft --simulate retry` |
| Export raw facts, selected inferences and the trace to a new directory | `--out audit-demo` |
| Denied scope or stale data, expected nonzero exit | `--line SO-1042/20` or `--now 2026-06-01T10:11:00Z` |

[Chapter 20](../../docs/en/book/20-agent.md) replaces the fixed planner with local Ollama. Start Ollama and pull the model first. Model evaluation is separate from offline tests. Only the model path accepts free text. The model selects tools while the host computes quantities. All reservations run in disposable in-memory SQLite.

~~~sh
ollama pull qwen3:0.6b
python examples/fulfillment/run.py --ollama qwen3:0.6b --draft --ask "Check stock availability and prepare a draft allocation." --lang en
python examples/fulfillment/eval_model.py
~~~

Start the assignment in [Chapter 22](../../docs/en/book/22-acceptance.md). Use synthetic records only. Administrator exports from `--out` include the full batch and prompt. Keep local outputs out of version control. Replace the fixed scope, clock and simulated approval with real authorization, data and transaction services before any deployment.

## 文件导航 · Files

| 层 / Layer | 文件 / Files |
| --- | --- |
| 来源与快照 / Exports | [ERP](data/erp.csv) · [CRM](data/crm.csv) · [WMS](data/wms.csv) · [Catalog](data/catalog.csv) · [Manifest](data/manifest.json) |
| 语义与检查 / Semantics | [OWL](model.ttl) · [SHACL](shapes.ttl) · [SPARQL](lots.rq) |
| 服务 / Services | [Mapping and policy](pipeline.py) · [Agent](agent.py) · [Reservation](ledger.py) · [CLI](run.py) |
| 验收 / Tests | [Offline](test_lab.py) · [Local model](eval_model.py) · [Supplier exercise](supplier.py) |
| 作业 / Checkpoints | [Workshop](workshop.py) |
