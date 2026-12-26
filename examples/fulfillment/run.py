"""Run the bilingual order lab. The default planner and all data stay offline."""
import argparse
import json
from functools import partial
from pathlib import Path

from rdflib import Graph, RDF

from agent import offline, ollama, run_agent
from ledger import simulate
from pipeline import CLOCK, F, HERE, Stop, expand, ingest, inspect_lots, inspect_order, validate_raw


def show(state, lang):
    def t(zh, en):
        return zh if lang == "zh" else en

    order = state["order"]
    print(f'{state["batch"]} @ {state["as_of"]} | {state["planner"]} | ' + " → ".join(state["trace"]))
    print(f'{order["line"]} | {order["warehouse"]} | {order["spec"]} | '
          + t("需求 ", "requested ") + str(order["requested"])
          + t(" | 允许拆单 ", " | partial delivery allowed ") + str(order["partial_allowed"]))
    print(" + ".join(order["sources"]))
    if "decision" not in state:
        print(t("只查了订单与合同，未评估库存。", "Order and contract only. Stock was not evaluated."))
        return
    result = state["decision"]
    for row in state["lots"]:
        label = t("计入", "count") if row["eligible"] else ", ".join(
            reason for passed, reason in [(row["released"], t("未证明放行", "release unproven")),
                                          (row["matched"], t("未证明适配", "match unproven"))] if not passed)
        print(f'{row["lot"]} | ({row["on_hand"]} - {row["reserved"]}) × {row["pack"]} = '
              f'{row["free"]} | {label} | ' + " + ".join(row["sources"]))
    print(t("有充分证据的批次，推理前后 ", "Qualified lots before/after inference ")
          + f'{state["raw_qualified"]} → {sum(row["eligible"] for row in state["lots"])}')
    print(result["outcome"], t("可用", "available"), result["available"],
          t("缺口", "shortfall"), result["shortfall"], t("建议", "proposed"), result["proposed"],
          t("仍待安排", "remaining"), result["remaining"])
    if "draft" in state:
        print(t("待审批草案", "Draft for approval"), json.dumps(state["draft"]))
    if "simulation" in state:
        print(t("仅本地模拟", "Local simulation only"), json.dumps(state["simulation"]))
    print(t("未向真实系统写入。", "No external writes."))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--line", default="SO-1042/10")
    cli.add_argument("--data", type=Path, default=HERE / "data")
    cli.add_argument("--model", type=Path, default=HERE / "model.ttl", help="trusted local OWL vocabulary in Turtle")
    cli.add_argument("--now", default=CLOCK, help="ISO 8601 with UTC offset")
    cli.add_argument("--lang", choices=("zh", "en"), default="zh")
    cli.add_argument("--draft", action="store_true", help="allow a draft, never a live reservation")
    cli.add_argument("--contract", action="store_true", help="offline contract lookup only")
    cli.add_argument("--simulate", choices=("approve", "retry", "race"))
    cli.add_argument("--ollama", metavar="LOCAL_MODEL")
    cli.add_argument("--ask", help="free-text task for a local Ollama planner")
    cli.add_argument("--out", type=Path, help="new directory for the diagnostic artifacts")
    args = cli.parse_args()
    if args.contract and (args.draft or args.ollama or args.ask):
        cli.error("--contract is offline only and cannot be combined with --draft, --ollama or --ask")
    if args.ask and not args.ollama:
        cli.error("--ask requires --ollama")
    if args.simulate and not args.draft:
        cli.error("--simulate requires --draft")
    try:
        manifest, raw = ingest(args.data, args.now)
        validate_raw(raw)
        # Reject an out-of-scope line before inference or the first model request.
        inspect_order(raw, args.line)
        graph = expand(raw, args.model)
        planner = (partial(ollama, model=args.ollama) if args.ollama
                   else partial(offline, contract_only=args.contract))
        question = "Check the contract only." if args.contract else args.ask
        state = run_agent(graph, manifest, args.line, args.draft, planner, question)
        state["planner"] = args.ollama or "offline"
        if "decision" in state:
            state["raw_qualified"] = sum(r["eligible"] for r in inspect_lots(raw, state["order"]))
        if args.simulate:
            if "draft" not in state:
                raise Stop("NO_VALID_DRAFT")
            state["simulation"] = simulate(state, args.simulate)
        if args.out:
            args.out.mkdir(parents=True, exist_ok=False)
            raw.serialize(args.out / "raw.ttl", format="turtle")
            proofs = Graph()
            proofs.bind("f", F)
            for lot in raw.subjects(RDF.type, F.StockLot):
                for triple in graph.triples((lot, None, None)):
                    if triple[1] == F.matchesSpec or triple[1:] == (RDF.type, F.Released):
                        proofs.add(triple)
            proofs.serialize(args.out / "proofs.ttl", format="turtle")
            (args.out / "trace.json").write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n",
                                                 encoding="utf-8")
        show(state, args.lang)
    except FileExistsError:
        raise SystemExit(f"STOP OUTPUT_EXISTS {args.out}") from None
    except (Stop, OSError, KeyError, ValueError, TypeError) as exc:
        raise SystemExit(f"STOP {exc}") from None


if __name__ == "__main__":
    main()
