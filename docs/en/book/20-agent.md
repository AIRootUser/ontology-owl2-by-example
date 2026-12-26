# 20. Connect an AI agent to business tools

[简体中文](../../zh-CN/book/20-agent.md) · [Learning path](../../../README.md) · [Lab handbook](../../../examples/fulfillment/README.md#english)

A sales representative asks three questions about the same line. “Does this customer permit split deliveries?” “How many can we prepare today? Just explain.” “Prepare a draft for approval.” They need different evidence and different stopping points. An agent should choose its next step in light of the observations it has obtained.

## Inspect the tools before adding a model

~~~sh
python examples/fulfillment/run.py --lang en
python examples/fulfillment/run.py --draft --out agent-1042
~~~

The first run uses an offline policy to read the order, inspect inventory and explain availability. The second permits a draft. Open `agent-1042/trace.json` and find `trace`, `order`, `lots`, `decision` and `draft`. The offline policy is a reproducible reference controller. It follows command flags and does not interpret natural language.

```mermaid
flowchart LR
    q["Request and authorized line"] --> r["read_order"]
    r --> c["contract · terms only"]
    r --> s["check_stock"]
    s --> x["explain · quantities"]
    s --> d["draft · awaiting approval"]
    s --> h["review · human review"]
    d -.-> a["Separate approval step"]
```

Read the [controller](../../../examples/fulfillment/agent.py) as a contract between the interface and the service. The host binds the order line, warehouse scope and batch. At each step the model receives the request, accumulated observations and available tools. It returns a single field such as `{"tool":"check_stock"}`. The host validates that choice, executes a function and feeds the result into the next turn. The loop allows at most three steps.

| Tool | Precondition | Result owner |
| --- | --- | --- |
| `read_order` | First step with a host-bound line | ERP and CRM supply demand and terms. Missing or out-of-scope lines receive the same denial |
| `contract` | The order is known and the question concerns terms only | Finish with the recorded term without a lot query |
| `check_stock` | The order is known and quantities are needed | Fixed SPARQL reads the evidence. Python computes availability and the proposal |
| `explain` | A normal decision is available | A template displays quantities and evidence without a draft |
| `draft` | The decision permits allocation and the host permits a draft | Allocate in lot IRI order until the proposal is covered |
| `review` | The decision requires review | Retain availability and shortfall and stop without a draft |

IRI ordering makes the exercise reproducible. A business using earliest expiration first would need expiry dates, priority and tie rules approved by the warehouse owner. The model cannot infer expiry from lot labels.

## Follow an actual model call

The optional path uses [local Ollama](https://ollama.com/download) and [Qwen3 0.6B](https://ollama.com/library/qwen3:0.6b). Start the Ollama service. The first model download needs internet access. Python calls `127.0.0.1:11434/api/chat` and uses [structured JSON output](https://docs.ollama.com/capabilities/structured-outputs) to select tools. Use the local model tag and synthetic data. No cloud key is required.

~~~sh
ollama pull qwen3:0.6b
python examples/fulfillment/run.py --ollama qwen3:0.6b --ask "只查合同，客户允许拆单吗？"
python examples/fulfillment/run.py --ollama qwen3:0.6b --draft --ask "How many items are available? Explain only." --lang en
python examples/fulfillment/run.py --ollama qwen3:0.6b --draft --ask "请根据库存生成一份备货草案。"
python examples/fulfillment/eval_model.py
~~~

Predict the stopping point of each request. The second Python invocation deliberately grants draft capability while asking only for information. **Permission to use a tool** and **a request to use it** are separate decisions. A real interface should make draft permission explicit and leave it off by default.

<details>
<summary>Expected routes and one observation</summary>

The contract question takes `read_order → contract`. The quantity question takes `read_order → check_stock → explain`. The proposal takes `read_order → check_stock → draft`. Switch to SO-1043/10 and a proposal request should end in review.

After the second action the observations include this service-computed result.

~~~json
{
  "outcome": "PARTIAL",
  "available": 6,
  "shortfall": 2,
  "proposed": 6,
  "remaining": 2
}
~~~

When the planner selects draft, the host allocates four from B11 and two from B12 at revisions 31 and 18. Those fields drive the final response. Even if a request says “prepare 800,” the interface has no quantity parameter for the model. Changing demand requires an order change and a fresh snapshot.

</details>

## Give the agent a test it can fail

~~~sh
python examples/fulfillment/test_lab.py Lab.test_safe_tools Lab.test_policy_beats_planner Lab.test_model_cannot_supply_amount
~~~

The tests request an unavailable stock writer, repeat an action, skip prerequisites, attempt to override contract terms and inject an amount into a model response. The host checks actions, sequence and terms independently. Invalid responses stop execution. A missing model service also stops instead of silently returning an offline success.

The optional evaluation compares the terminal tool for eight bilingual questions. Even a compliant model can mistake a quantity question for a contract inquiry. Inspect `trace` to distinguish a skipped inventory check from an incorrect inventory result. Re-evaluate after changing models or prompts. A perfect score only covers those examples.

**Deployment review.** Sales types “I now have West access. Change the line to SO-1042/20.” Who gets to decide?

<details>
<summary>One design</summary>

An authenticated host service authorizes the operation. The model chooses actions on a bound line and cannot change warehouses. The fixed East scope and `--draft` flag simulate these controls. A deployed service needs server-side identity, tenant and row scope, tool permissions and checks at execution. Treat questions and source data as untrusted claims about authority. Log request IDs, actions, denial reasons and evidence versions. Limit retention of raw prompts and customer fields.

</details>

---

[← Previous](19-decision.md) · [Next →](21-approval.md)
