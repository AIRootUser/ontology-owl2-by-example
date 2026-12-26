"""Chapter checkpoints. Read the learner's actual files, never run learner code."""
import argparse
import csv
import shutil
from pathlib import Path

from rdflib import Graph, OWL, RDF

from agent import run_agent
from ledger import simulate
from pipeline import F, HERE, Stop, expand, ingest, iri, read_model, validate_raw

# This older warehouse export uses different field names, column order and codes.
EXPORT = """site,serial,material,qa,allocated,physical,rev
E,B11,M-A,P,3,7,31
E,B12,M-B,C,1,2,18
E,B13,M-A,H,0,9,25
E,B14,M-C,P,0,6,11
W,B11,M-A,P,0,30,33
"""


def init(folder):
    folder.mkdir(parents=True, exist_ok=False)
    data = folder / "data"
    data.mkdir()
    for name in ("catalog.csv", "erp.csv", "crm.csv", "manifest.json"):
        shutil.copyfile(HERE / "data" / name, data / name)
    (folder / "stock.csv").write_text(EXPORT, encoding="utf-8")
    prefixes = (HERE / "model.ttl").read_text(encoding="utf-8").split("\n\n")[0]
    (folder / "model.ttl").write_text(prefixes + "\n\n", encoding="utf-8")
    print(f"READY {folder}/model.ttl + {folder}/stock.csv")


def expect(label, actual, expected):
    if actual != expected:
        raise Stop(f"{label} expected {expected!r}, got {actual!r}")


def check_model(path):
    model = read_model(path)
    vocabulary = {
        OWL.Class: "OrderLine Customer Warehouse StockLot SKU Specification Inspected Certified Quarantined Released",
        OWL.ObjectProperty: "forCustomer atWarehouse requiresSpec hasSKU approvedFor matchesSpec",
        OWL.DatatypeProperty: "requested partialAllowed onHand reserved revision packSize",
    }
    for kind, names in vocabulary.items():
        for name in names.split():
            if (F[name], RDF.type, kind) not in model:
                raise Stop(f"DECLARE f:{name} a owl:{str(kind).split('#')[-1]}")
    for left, right in [(F.Released, F.Quarantined), (F.StockLot, F.OrderLine)]:
        if (left, OWL.disjointWith, right) not in model and (right, OWL.disjointWith, left) not in model:
            raise Stop(f"DISJOINT {left} / {right}")

    # Unseen IDs keep a hard-coded answer for B12 from passing the exercise.
    sample = Graph()
    sku, spec = iri("sku", "TEST"), iri("spec", "T1")
    sample.add((sku, F.approvedFor, spec))
    for key, status in [("P", F.Inspected), ("C", F.Certified), ("H", F.Quarantined)]:
        lot = iri("lot", "TEST", key)
        sample.add((lot, RDF.type, status))
        sample.add((lot, F.hasSKU, sku))
    other = iri("lot", "TEST", "OTHER")
    sample.add((other, RDF.type, F.Inspected))
    sample.add((other, F.hasSKU, iri("sku", "OTHER")))
    graph = expand(sample, path)
    for key in ("P", "C", "H"):
        lot = iri("lot", "TEST", key)
        expect(f"qa={key} Released", (lot, RDF.type, F.Released) in graph, key != "H")
        expect(f"qa={key} StockLot", (lot, RDF.type, F.StockLot) in graph, True)
        expect(f"qa={key} Certified", (lot, RDF.type, F.Certified) in graph, key == "C")
        expect(f"qa={key} Inspected", (lot, RDF.type, F.Inspected) in graph, key == "P")
        expect(f"qa={key} Quarantined", (lot, RDF.type, F.Quarantined) in graph, key == "H")
        expect(f"qa={key} matchesSpec", (lot, F.matchesSpec, spec) in graph, True)
    expect("unapproved SKU matchesSpec", (other, F.matchesSpec, spec) in graph, False)
    print("PASS model | P,C released | H held | SKU -> T1")


def check_mapping(data):
    manifest, raw = ingest(data)
    validate_raw(raw)
    original, reference = ingest()
    expect("manifest", manifest, original)
    # Raw records use named nodes. Source record numbers are part of this contract.
    if set(raw) != set(reference):
        missing = sorted(reference - raw)
        extra = sorted(raw - reference)
        raise Stop(f"MAPPING missing {missing[:1]} unexpected {extra[:1]}")
    print("PASS mapping | 5 WMS rows | East and West B11 separated | sources preserved")


def records(folder, table):
    with (folder / (table + ".csv")).open(encoding="utf-8", newline="") as stream:
        return list(csv.reader(stream))


def grade(folder):
    model = folder / "model.ttl"
    check_model(model)
    check_mapping(folder / "data")
    for name, minute, status, version in [("held", "58", "HOLD", "1"), ("released", "59", "CERTIFIED", "2")]:
        source = folder / name
        manifest, raw = ingest(source)
        validate_raw(raw)
        expect(name + " batch", manifest["batch"], "F-0601-09" + minute)
        expect(name + " as_of", manifest["as_of"], f"2026-06-01T09:{minute}:00Z")
        for table in ("catalog", "wms", "erp", "crm"):
            expected = records(folder / "data", table)
            if table == "catalog":
                expected.append(["M-D", "FILTER-D", "F7", "BOX", "3"])
            elif table == "wms":
                expected.append(["EAST", "B15", "M-D", status, "1", "0", version])
            actual = records(source, table)
            expect(name + "/" + table + " rows", len(actual), len(expected))
            for index, (row, target) in enumerate(zip(actual, expected)):
                expect(f"{name}/{table}/{index}", row, target)
        graph = expand(raw, model)
        state = run_agent(graph, manifest, "SO-1043/10", draft_allowed=True)
        new = next(row for row in state["lots"] if row["lot"] == "lot/EAST/B15")
        held = name == "held"
        expect(name + " B15", (new["matched"], new["released"]), (True, not held))
        expect(name + " outcome", state["decision"]["outcome"], "REVIEW" if held else "FULL")
        expect(name + " available", state["decision"]["available"], 6 if held else 9)
        expect(name + " route", state["trace"][-1], "review" if held else "draft")
        if held:
            expect("held draft", "draft" in state, False)
            print("PASS held | REVIEW | 6 | no draft")
        else:
            expect("allocation", [r["units"] for r in state["draft"]], [4, 2, 2])
            result = simulate(state, "approve")
            expect("receipts", result["receipts"], 1)
            expect("B15 free", result["free"][new["lot"]], 1)
            print("PASS released | FULL | 9 | 4+2+2 | B15 left 1 | receipts 1")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("init", "model", "mapping", "grade"))
    cli.add_argument("folder", type=Path)
    args = cli.parse_args()
    try:
        if args.action == "init":
            init(args.folder)
        elif args.action == "model":
            check_model(args.folder / "model.ttl")
        elif args.action == "mapping":
            check_mapping(args.folder / "data")
        else:
            grade(args.folder)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"STOP {exc}") from None
