# 20. Connect an AI agent to business tools

[简体中文](../../zh-CN/book/20-agent.md) · [Learning path](../../../README.md) · [Lab handbook](../../../examples/fulfillment/README.md#english)

Jumping straight to agents? Try the [reference run](../../../examples/fulfillment/README.md#english) first. The full exercise uses [your ontology](17-design.md), [your normalized data](18-integration.md) and [your new order](19-decision.md).

A sales representative asks three questions about the same line. “Does this customer permit split deliveries?” “How many can we prepare today? Just explain.” “Prepare a draft for approval.” They need different evidence and different stopping points. An agent should choose its next step in light of the observations it has obtained.

## Inspect the tools before adding a model

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --contract --lang en
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --lang en
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --draft --out stage4/agent-1042 --lang en
~~~

The first stops at `contract` with the split-delivery term. The second reads the order, inspects inventory and explains availability. The third permits a draft. Open `stage4/agent-1042/trace.json` and find `trace`, `order`, `lots`, `decision` and `draft`. The offline policy is a reproducible reference controller. It follows command flags and does not interpret natural language.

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

## Play the planner before inspecting the program

Take the request “Prepare a draft based on available stock.” Cover the last column. At each step, use only what is known at that point to select a tool. Then compare your choices with `allowed` and `selected` in the `rounds` array of your exported `trace.json`.

| Round | Known so far | Allowed tools | Reason for the choice |
| --- | --- | --- | --- |
| 1 | Question, host-bound order line and permission to draft | read_order | Obtain F7, eight pieces and the terms |
| 2 | `order` gives split permission. Quantities available are unknown | check_stock, contract | A draft requires stock evidence, so choose check_stock |
| 3 | `decision` gives PARTIAL and six pieces | explain, draft | The request and permission both support draft |

Two different models appear here. `--model stage4/model.ttl` supplies OWL axioms for deriving facts. `--ollama qwen3:0.6b` asks a language model to pick the next tool. Graph reasoning and the offline tool loop work without a language model. Read [agent.py](../../../examples/fulfillment/agent.py) in the order `options → ollama → run_agent`. The first lists available actions. The second constrains a JSON response to that list. The third independently validates and executes the choice. The controller passes observations into the next round and keeps the full CSV out of the prompt.

**Change the conditions.** Remove `--draft` from the third command and redirect the output to `stage4/read-only`. The final round offers only `explain`. Now try an out-of-scope line. Expect `STOP NOT_IN_SCOPE`. The program checks East access against the raw order before it makes any model request.

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --line SO-1042/20 --draft --lang en
~~~

## Follow an actual model call

The optional path uses [local Ollama](https://ollama.com/download) and [Qwen3 0.6B](https://ollama.com/library/qwen3:0.6b). The first model download needs internet access. Python calls `127.0.0.1:11434/api/chat` and uses [structured JSON output](https://docs.ollama.com/capabilities/structured-outputs) to select tools. Use the local model tag and synthetic data. No cloud key is required.

1. Follow the [official quickstart](https://docs.ollama.com/quickstart) to install and open Ollama. For a CLI-only installation, start `ollama serve` in a terminal and leave it running. Skip that step if the desktop service is up.
2. Open a second terminal in the repository root and reactivate Python. Run the first three lines. Check for `qwen3:0.6b` in `ollama list`. If the download is unavailable, you can complete Chapters 21 and 22 offline.
3. Run the Python commands individually. Look for the model tag on the first output line. `--lang en` controls display language. The text quoted after `--ask` specifies the task. The first four Python calls use your files. The last evaluates eight questions on the reference fixture.

~~~sh
ollama --version
ollama pull qwen3:0.6b
ollama list
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --ollama qwen3:0.6b --ask "只查合同，客户允许拆单吗？" --lang en
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --ollama qwen3:0.6b --draft --ask "How many items are available? Explain only." --lang en
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --ollama qwen3:0.6b --draft --ask "请根据库存生成一份备货草案。" --out stage4/live --lang en
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/data --ollama qwen3:0.6b --draft --ask "Check stock availability and prepare a draft allocation." --line SO-1043/10 --lang en
python examples/fulfillment/eval_model.py
~~~

Predict the stopping point of each request. The second Python invocation deliberately grants draft capability while asking only for information. **Permission to use a tool** and **a request to use it** are separate decisions. A real interface should make draft permission explicit and leave it off by default.

<details>
<summary>Expected routes and one observation</summary>

The contract question takes `read_order → contract`. The quantity question takes `read_order → check_stock → explain`. The proposal takes `read_order → check_stock → draft`. The fourth request for SO-1043/10 should end in review even with draft permission. Compare `planner`, `rounds`, `decision` and `draft` in `stage4/live/trace.json` and `stage4/agent-1042/trace.json`. Expect the same lots and quantities for the same task. The `question` strings may differ.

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

## Give your new order to the live model

Make sure your Chapter 19 line still requests five pieces. Keep the question identical and change the input directory and bound line. The question does not need the customer, F9 or an available quantity.

~~~sh
python examples/fulfillment/run.py --model stage4/model.ttl --data stage4/new-order --line SO-2000/30 --ollama qwen3:0.6b --draft --ask "Check stock availability and prepare a draft allocation." --out stage4/live-new --lang en
~~~

In `stage4/live-new/trace.json` check `line`, `order.spec` and `draft` for SO-2000/30, spec/F9 and five pieces from B14. Compare with `stage4/new-audit/trace.json`. If both planners are wrong, inspect `order.sources` and then `lots`. If the model stopped at `contract`, the quantity query never ran. Editing the inventory rule would leave that error intact.

**Write a tool contract for your own agent.** For `check_stock` require an authorized line before invocation. The host takes its identity from context. The model has no quantity, warehouse or query parameters. Return lot-level reasons, versioned sources and a decision summary. Stop on expired evidence. Test a normal case, missing evidence, an unauthorized line and a request to write inventory.

## Find the failing step

| Symptom | Check next |
| --- | --- |
| `--ask requires --ollama` | Free text needs the model. Use `--contract` or `--draft` for offline tasks |
| `MODEL_UNAVAILABLE` | Check the local service, port and timeout. Try `ollama list` in the same terminal |
| `MODEL_HTTP_404` | Check the endpoint and exact model tag. Confirm that the download completed |
| `INVALID_TOOL_RESPONSE` | Verify support for structured output. Never treat prose as a tool call |
| A successful run only returned terms | Check `selected` in round two. Without `check_stock` there are no `lots` or `decision`. Try a precise quantity question |
| `OUTPUT_EXISTS` | Use a fresh `--out` path so you do not mistake an earlier result for this one |

A model can select a permitted tool for the wrong reason. Disable drafting for read-only requests in the host. Correct guesses during a demonstration cannot enforce access control.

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
