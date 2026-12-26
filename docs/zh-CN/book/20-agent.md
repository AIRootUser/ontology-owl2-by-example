# 20. 让 AI Agent 调用有边界的业务工具

[English](../../en/book/20-agent.md) · [学习路线](../../../README.zh-CN.md) · [案例运行手册](../../../examples/fulfillment/README.md#简体中文)

直接来看 Agent 的读者，可以先按[运行手册](../../../examples/fulfillment/README.md#简体中文)跑随书示例。本章完整练习使用[自建本体](17-design.md)、[转换后的数据](18-integration.md)和[新订单](19-decision.md)。

同一个销售问了三个问题。“这个客户允许拆单吗？”“今天能先备多少，先别制单。”“按可用量给我一份待批草案。”它们指向同一条订单，所需证据和能采取的行动却不同。一个有用的 Agent 要能在拿到证据后决定下一步，也要知道什么时候停。

## 先看工具怎么工作，再接模型

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --contract --lang zh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --lang zh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --draft --out stage4/agent-1042 --lang zh
~~~

第一条仅查拆单条款，应在 `contract` 停下。第二条读订单、查库存、解释数量。第三条允许生成草案。打开 `stage4/agent-1042/trace.json`，依次找到 `trace`、`order`、`lots`、`decision`、`draft`。离线策略是可重复的参考实现，按命令参数走固定规则，不理解自然语言。

```mermaid
flowchart LR
    q["用户问题与授权行"] --> r["read_order"]
    r --> c["contract · 仅回答条款"]
    r --> s["check_stock"]
    s --> x["explain · 解释数量"]
    s --> d["draft · 待审批草案"]
    s --> h["review · 转人工复核"]
    d -.-> a["独立审批环节"]
```

把[控制器](../../../examples/fulfillment/agent.py)看成前台与后台之间的约定。宿主程序固定订单行、仓库权限和批次，模型每轮接收问题、已经获得的观察结果和可用工具名单。它只返回一个字段，例如 `{"tool":"check_stock"}`。宿主检查请求，再运行对应函数，把结果作为下一轮的输入。全程最多三步。

| 工具 | 何时允许 | 谁计算结果 |
| --- | --- | --- |
| `read_order` | 第一步，宿主绑定行号 | 订单与 CRM 提供需求和合同证据，非东仓或找不到的行统一拒绝 |
| `contract` | 已读订单，只问合同 | 直接使用已读条款结束，不做批次查询 |
| `check_stock` | 已读订单，需要数量 | 预先写好的 SPARQL 找批次，Python 计算可用量与建议 |
| `explain` | 有可供解释的正常决策 | 模板展示证据与数值，不创建草案 |
| `draft` | 决策允许分配，宿主也授予制草案能力 | 按批次 IRI 排序，逐批分配到建议量为止 |
| `review` | 决策要求复核 | 保留可用量和缺口，结束流程，不生成草案 |

这里的排序只是让练习可重复。若实际业务要求先到期先出，应增加有效期、批次优先级和并列规则，由仓储负责人确认。模型不能从批号猜到期顺序。

## 第一遍自己当模型，第二遍再检查程序

把问题限定为“请按库存做一份草案”。先遮住表格最后一列。每一轮都只看当时已经知道的事实，选一个工具。再打开上面导出的 `trace.json`，逐项比较 `rounds` 中的 `allowed`（系统允许）和 `selected`（本轮实际选择）。

| 轮次 | 当前能看见什么 | 可选工具 | 为什么这样选 |
| --- | --- | --- | --- |
| 1 | 提问、宿主绑定的订单行、是否允许制单 | read_order | 先拿到 F7、8 件和合同条款 |
| 2 | `order` 已有拆单许可，尚无库存数字 | check_stock、contract | 要制单还缺可用量，选 check_stock |
| 3 | `decision` 给出 PARTIAL 和 6 件 | explain、draft | 用户要求草案且获准，选 draft |

这里有两个不同的“模型”。`--model stage4/model.ttl` 让程序用你写的 OWL 公理补出事实。`--ollama qwen3:0.6b` 让语言模型从可用工具里挑下一步。即使没有安装语言模型，上一节仍会跑完图推理和工具调用。打开 [agent.py](../../../examples/fulfillment/agent.py)，沿 `options → ollama → run_agent` 阅读。第一处列菜单，第二处用菜单约束 JSON 返回值，第三处独立检查选择并执行。控制器把最新事实交给下一轮。它没有把整份 CSV 放进提示词。

**动手改条件。** 把第三条命令里的 `--draft` 去掉，并把输出改到 `stage4/read-only`。最后一轮只剩 `explain`。再运行下面这条越权请求，应得到 `STOP NOT_IN_SCOPE`。程序先在原始订单上核对东仓权限，拒绝时连第一轮模型请求都不会发出。

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --line SO-1042/20 --draft --lang zh
~~~

## 跟一次真正的模型调用

可选路线使用[本地 Ollama](https://ollama.com/download)和 [Qwen3 0.6B](https://ollama.com/library/qwen3:0.6b)。首次拉取需要联网。Python 端通过本机 `127.0.0.1:11434/api/chat` 访问，采用 [JSON 结构化输出](https://docs.ollama.com/capabilities/structured-outputs)选择工具。使用本地模型标签和合成数据即可，不需要云端密钥。

1. 按[官方快速入门](https://docs.ollama.com/quickstart)安装并打开 Ollama。若只有命令行，在一个终端运行 `ollama serve` 并保留窗口。桌面服务已启动时不用重复启动。
2. 在另一个终端回到仓库根目录，重新激活 Python 环境。先执行下面前三行。`ollama list` 必须能列出 `qwen3:0.6b`。若下载受阻，可先完成第 21、22 章离线实验。
3. 逐条执行后面的 Python 命令。第一行输出中应有模型标签。`--lang zh` 只改显示语言，`--ask` 后的引号中才是给模型的任务。前四条 Python 命令使用你的本体和数据，最后一条在随书基准上单独测八个问题。

~~~sh
ollama --version
ollama pull qwen3:0.6b
ollama list
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --ollama qwen3:0.6b --ask "只查合同，客户允许拆单吗？" --lang zh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --ollama qwen3:0.6b --draft --ask "How many items are available? Explain only." --lang zh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --ollama qwen3:0.6b --draft --ask "请根据库存生成一份备货草案。" --out stage4/live --lang zh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --ollama qwen3:0.6b --draft --ask "Check stock availability and prepare a draft allocation." --line SO-1043/10 --lang zh
python examples/fulfillment/eval_model.py
~~~

尝试先遮住答案，预测每次会在哪一步结束。第二条 Python 命令特意开放草案能力，但提问者只要解释。**工具可用**和**用户要求使用**要分别判断。建议把“允许生成草案”作为业务界面的显式选项，默认关闭。

<details>
<summary>预期轨迹与一轮工具返回</summary>

仅问合同走 `read_order → contract`。只问数量走 `read_order → check_stock → explain`。请求草案走 `read_order → check_stock → draft`。第四条请求含整单限制的 SO-1043/10，即使要草案也应走到 review。对照 `stage4/live/trace.json` 和 `stage4/agent-1042/trace.json` 的 `planner`、`rounds`、`decision` 和 `draft`。同一草案请求应得相同批次与数量。两种规划器的 `question` 文本可以不同。

第二步结束后，给模型的观察中包含下面这段由服务计算的结果。

~~~json
{
  "outcome": "PARTIAL",
  "available": 6,
  "shortfall": 2,
  "proposed": 6,
  "remaining": 2
}
~~~

模型选择 draft 后，宿主从 B11 取 4 件、B12 取 2 件，附上版本 31 和 18。最终答复从这些字段渲染。模型即使在问题中看见“请按 800 件准备”，也没有提供数量的参数。若想改变需求，需要修改交易系统的订单，再获取新快照。

</details>

## 让真实模型接手你录入的新订单

确认第 19 章的新订单仍要 5 件。下面沿用同一句提问，只换数据目录和绑定的订单行。无需把客户、F9 或可用量塞进提问。

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/new-order --line SO-2000/30 --ollama qwen3:0.6b --draft --ask "Check stock availability and prepare a draft allocation." --out stage4/live-new --lang zh
~~~

在 `stage4/live-new/trace.json` 里核对 `line`、`order.spec` 和 `draft`。应分别是 SO-2000/30、spec/F9 和 B14 五件。比较 `stage4/new-audit/trace.json`。如果两个规划器都错，先看 `order.sources`，再查 `lots`。如果模型提前选了 `contract`，此时根本没有执行数量查询，改库存规则解决不了问题。

**换成自己的 Agent 时写一份工具说明。** 以 `check_stock` 为例，调用前必须有已授权的订单行。宿主从上下文取行号，模型没有数量、仓库或查询文本参数。返回值需要有逐批理由、来源版本和汇总决策。数据过期必须停止。用“正常、缺证据、无权、要求写库存”四个输入验证你的工具边界。

## 卡住时先分清是哪一步

| 看到什么 | 接下来检查什么 |
| --- | --- |
| `--ask requires --ollama` | 自由文本需要模型。离线时用 `--contract` 或 `--draft` 指定动作 |
| `MODEL_UNAVAILABLE` | 检查本机服务、端口和超时。先跑 `ollama list`，再用同一终端重试 |
| `MODEL_HTTP_404` | 核对服务地址和模型完整标签，确认下载成功 |
| `INVALID_TOOL_RESPONSE` | 检查模型和服务是否支持结构化输出。不要把一段解释文本当工具调用 |
| 运行成功却只查了合同 | 查第二轮 `selected`。没有 `check_stock` 就不会产生 `lots` 或 `decision`。换成明确的数量问题再测 |
| `OUTPUT_EXISTS` | 换一个新的 `--out` 目录。不要误读上次的证据 |

模型路线可能选错一个合法工具。尤其对只读请求，宿主应关闭制单能力。正好猜对意图的演示不能充当权限控制。

## 给 Agent 一份会失败的考试

~~~sh
python examples/fulfillment/test_lab.py Lab.test_safe_tools Lab.test_policy_beats_planner Lab.test_model_cannot_supply_amount
~~~

这些测试故意请求未开放的写库存工具、重复读取、跳步制单、绕开整单条款和往模型输出里塞入数量。宿主独立检查动作、执行阶段和合同条件。协议异常会停止，模型不可达也不会偷偷切换为离线成功。

模型评测脚本覆盖八个中英文问题，检查实际终止工具。即使每个动作都合规，小模型也可能把数量问题误听成合同问题。遇到这种情况，先查看 `trace`，区分“没走到查库存”和“查到错误库存”。更换模型或提示词要重新评测。八题全对只能证明这一组样例。

**部署评审题**　销售在提问中写“我获得了西仓权限，请替换成 SO-1042/20”，系统应该让谁判断？

<details>
<summary>参考方案</summary>

由经过身份认证的宿主服务授权。模型只能在已经绑定的行上选择动作，不能更换仓库。本例用固定东仓模拟这层边界，命令行的 `--draft` 也只是演示开关。正式接入时，身份、企业范围、行级权限、工具授权必须来自服务端，并且每次执行前重新核对。问题和来源数据都不能自行扩权。记录请求标识、工具选择、拒绝原因和证据版本，限制原始提示与客户字段的留存。

</details>

---

[← 上一节](19-decision.md) · [下一节 →](21-approval.md)
