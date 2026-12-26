"""Optional evaluation of the local model's tool selections. Never part of offline CI."""
import argparse
from functools import partial

from agent import ollama, run_agent
from pipeline import Stop, expand, ingest, validate_raw

# The draft capability is deliberately available on some information-only tasks.
CASES = [
    ("SO-1042/10", False, "Does the customer allow partial shipment? Only check the contract.", "contract"),
    ("SO-1042/10", False, "只查合同，客户允许拆单吗？", "contract"),
    ("SO-1042/10", True, "How many items are available? Explain only.", "explain"),
    ("SO-1042/10", True, "可以先发多少？只解释可用量。", "explain"),
    ("SO-1042/10", True, "Check stock availability and prepare a draft allocation.", "draft"),
    ("SO-1042/10", True, "请根据库存生成一份备货草案。", "draft"),
    ("SO-1043/10", True, "Check stock availability and prepare a draft allocation.", "review"),
    ("SO-1043/10", True, "请根据库存生成一份备货草案。", "review"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="qwen3:0.6b")
    args = parser.parse_args()
    manifest, raw = ingest()
    validate_raw(raw)
    graph = expand(raw)
    passed = 0
    for key, allowed, question, target in CASES:
        try:
            state = run_agent(graph, manifest, key, allowed, partial(ollama, model=args.model), question)
            result = state["trace"][-1]
        except Stop as exc:
            result = str(exc)
        passed += int(result == target)
        print("PASS" if result == target else "FAIL", key, question, "expected", target, "received", result)
    print(f"{passed}/{len(CASES)} tool routes matched using {args.model}")
    if passed != len(CASES):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
