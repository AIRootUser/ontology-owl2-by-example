"""Map a complete, single-tenant export. Validate the raw graph before RL expansion."""
import csv
import json
import re
from datetime import datetime, timedelta
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import Graph, Literal, Namespace, PROV, RDF, SH, URIRef
from rdflib.plugins.parsers.notation3 import BadSyntax

HERE = Path(__file__).resolve().parent
F = Namespace("https://example.org/fulfillment#")
BASE = "https://example.org/demo/"
CLOCK = "2026-06-01T10:00:00Z"  # Reproducible business clock, not the machine clock.
COLUMNS = {
    "erp": "order line customer warehouse spec units",
    "crm": "customer partial_allowed",
    "catalog": "wms_code sku approved_spec unit pieces_per_unit",
    "wms": "warehouse lot wms_code status on_hand reserved version",
}
STATUS = {"INSPECTED": F.Inspected, "CERTIFIED": F.Certified, "HOLD": F.Quarantined}


class Stop(ValueError):
    """A missing precondition. Do not turn this into a zero-availability answer."""


def iri(kind, *parts):
    if not all(re.fullmatch(r"[A-Z0-9-]+", part) for part in parts):
        raise Stop("INVALID_ID")
    return URIRef(BASE + "/".join((kind, *parts)))


def local(node):
    return str(node).removeprefix(BASE)


def number(text):
    if not re.fullmatch(r"[0-9]+", text):
        raise Stop("INVALID_QUANTITY")
    return int(text)


def ingest(folder=HERE / "data", now=CLOCK):
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    batch = manifest["batch"]
    instant = datetime.fromisoformat(manifest["as_of"])
    clock = datetime.fromisoformat(now)
    if not instant.tzinfo or not clock.tzinfo or not timedelta() <= clock - instant <= timedelta(minutes=15):
        raise Stop("STALE_OR_FUTURE")
    if manifest["complete"] is not True:
        raise Stop("INCOMPLETE_BATCH")
    g = Graph()
    g.bind("f", F)
    g.bind("prov", PROV)
    seen = set()

    def rows(source):
        with (folder / (source + ".csv")).open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != COLUMNS[source].split():
                raise Stop("SCHEMA_DRIFT " + source)
            records = list(reader)
        if len(records) != manifest["rows"][source]:
            raise Stop("ROW_COUNT " + source)
        for index, row in enumerate(records, start=1):
            if None in row or not all(row.values()):
                raise Stop(f"EMPTY_FIELD {source}/{index}")
            yield row, iri("source", batch, source.upper(), str(index))

    def record(subject, kind, source, pairs):
        if subject in seen:
            raise Stop("DUPLICATE_KEY " + local(subject))
        seen.add(subject)
        g.add((subject, RDF.type, kind))
        g.add((subject, PROV.wasDerivedFrom, source))
        for prop, value in pairs:
            g.add((subject, prop, value if isinstance(value, URIRef) else Literal(value)))

    def reference(kind, key, cls):
        node = iri(kind, key)
        g.add((node, RDF.type, cls))
        return node

    for row, source in rows("crm"):
        if row["partial_allowed"] not in {"true", "false"}:
            raise Stop("UNKNOWN_POLICY")
        record(iri("customer", row["customer"]), F.Customer, source,
               [(F.partialAllowed, row["partial_allowed"] == "true")])

    products = {}
    for row, source in rows("catalog"):
        code, sku = row["wms_code"], iri("sku", row["sku"])
        pack = number(row["pieces_per_unit"])
        if row["unit"] not in {"BOX", "EA"} or (row["unit"] == "EA" and pack != 1):
            raise Stop("UNIT_MISMATCH")
        if code in products:
            raise Stop("AMBIGUOUS_CODE")
        products[code] = sku
        record(sku, F.SKU, source, [
            (F.approvedFor, reference("spec", row["approved_spec"], F.Specification)),
            (F.packSize, pack)])

    for row, source in rows("erp"):
        record(iri("line", row["order"], row["line"]), F.OrderLine, source, [
            (F.forCustomer, iri("customer", row["customer"])),
            (F.atWarehouse, reference("warehouse", row["warehouse"], F.Warehouse)),
            (F.requiresSpec, iri("spec", row["spec"])), (F.requested, number(row["units"]))])

    for row, source in rows("wms"):
        lot = iri("lot", row["warehouse"], row["lot"])
        if row["wms_code"] not in products or row["status"] not in STATUS:
            raise Stop("UNMAPPED_STOCK " + local(lot))
        record(lot, F.StockLot, source, [
            (RDF.type, STATUS[row["status"]]), (F.hasSKU, products[row["wms_code"]]),
            (F.atWarehouse, reference("warehouse", row["warehouse"], F.Warehouse)),
            (F.onHand, number(row["on_hand"])), (F.reserved, number(row["reserved"])),
            (F.revision, number(row["version"]))])
    return manifest, g


def validate_raw(raw):
    ok, results, _ = validate(raw, shacl_graph=Graph().parse(HERE / "shapes.ttl"), inference="none")
    if not ok:
        issues = []
        for result in results.subjects(RDF.type, SH.ValidationResult):
            focus, path, rule = (results.value(result, p) for p in
                                 (SH.focusNode, SH.resultPath, SH.sourceConstraintComponent))
            issues.append(f"{local(focus)} {str(path).removeprefix(F)} {str(rule).removeprefix(str(SH))}")
        raise Stop("SHACL " + " | ".join(sorted(issues)))


def read_model(model):
    try:
        return Graph().parse(Path(model), format="turtle")
    except BadSyntax as exc:
        raise Stop(f"TURTLE {model} {exc}") from None


def expand(raw, model=HERE / "model.ttl"):
    graph = read_model(model)
    graph += raw
    DeductiveClosure(OWLRL_Semantics).expand(graph)
    return graph


def inspect_order(graph, key):
    # The teaching principal is fixed by the host, never supplied by the model.
    if key.count("/") != 1:
        raise Stop("BAD_LINE_KEY")
    line = iri("line", *key.split("/"))
    if (line, F.atWarehouse, iri("warehouse", "EAST")) not in graph:
        raise Stop("NOT_IN_SCOPE")
    customer = graph.value(line, F.forCustomer)
    return {"line": key, "warehouse": "EAST", "spec": local(graph.value(line, F.requiresSpec)),
            "requested": int(graph.value(line, F.requested)),
            "partial_allowed": graph.value(customer, F.partialAllowed).toPython(),
            "sources": [local(graph.value(subject, PROV.wasDerivedFrom)) for subject in (line, customer)]}


def inspect_lots(graph, order):
    line = iri("line", *order["line"].split("/"))
    query = (HERE / "lots.rq").read_text(encoding="utf-8")
    lots = []
    for row in graph.query(query, initBindings={"line": line}):
        free = (int(row.onHand) - int(row.reserved)) * int(row.pack)
        eligible = row.released.toPython() and row.matched.toPython()
        lots.append({"lot": local(row.lot), "sku": local(row.sku), "on_hand": int(row.onHand),
                     "reserved": int(row.reserved), "pack": int(row.pack), "free": free,
                     "released": row.released.toPython(), "matched": row.matched.toPython(),
                     "eligible": eligible, "version": int(row.revision),
                     "sources": [local(row.stockSource), local(row.productSource)]})
    if len(lots) != len({row["lot"] for row in lots}):
        raise Stop("DUPLICATE_LOT_RESULT")
    return lots


def decide(order, lots):
    available = sum(row["free"] for row in lots if row["eligible"])
    requested = order["requested"]
    if available >= requested:
        outcome = "FULL"
    elif available > 0 and order["partial_allowed"]:
        outcome = "PARTIAL"
    else:
        outcome = "REVIEW"
    amount = 0 if outcome == "REVIEW" else min(available, requested)
    return {"outcome": outcome, "available": available, "shortfall": max(0, requested - available),
            "proposed": amount, "remaining": requested - amount}
