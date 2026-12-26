"""Reproduce Chapter 5's report and test a candidate query and shapes on fresh graphs."""
import argparse
import json
from pathlib import Path
import re

from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF, SH, URIRef, XSD

HERE = Path(__file__).resolve().parent
L = Namespace("https://example.org/loans#")
LATEST = Literal("2026-06-04T14:00:00Z", datatype=XSD.dateTime)


def read_graph():
    return Graph().parse(HERE / "loans.ttl")


def display(value):
    if isinstance(value, URIRef):
        return str(value).replace(str(L), ":").replace(str(SH), "sh:")
    if isinstance(value, Literal):
        return value.n3() if value.datatype not in (XSD.integer, XSD.dateTime) else str(value)
    if isinstance(value, set):
        value = sorted(value, key=display)
    if isinstance(value, list):
        return "[" + ", ".join(display(item) for item in value) + "]"
    if isinstance(value, tuple):
        return "(" + " | ".join(display(item) for item in value) + ")"
    return str(value)


def expect(case, actual, expected):
    if actual != expected:
        raise AssertionError(f"{case}\nexpected {display(expected)}\nreceived {display(actual)}")
    if case != "columns":
        print(f"PASS {case}  {display(actual)}")


def report(graph, query):
    result = graph.query(query)
    expect("columns", [str(v) for v in result.vars], ["tool", "count", "latest", "loan", "who"])
    return [tuple(row) for row in result]


def check_snapshot():
    page = (HERE / "report.html").read_text(encoding="utf-8")
    block = re.search(r'<script type="application/json" id="snapshot">(.*?)</script>', page, re.S)
    snapshot = json.loads(block[1])
    graph = read_graph()
    loans = sorted([str(loan).removeprefix(L), str(graph.value(loan, L.tool)).removeprefix(L),
                    str(graph.value(loan, L.out)).replace("+00:00", "Z")]
                   for loan in graph.subjects(RDF.type, L.Loan))
    tags = {tool: sorted(map(str, graph.objects(L[tool], L.tag))) for _, tool, _ in loans}
    if snapshot != {"loans": loans, "tags": tags}:
        raise AssertionError("Synchronize the offline snapshot in report.html with loans.ttl")


def check_week(query):
    base = read_graph()
    fanout = (HERE / "fanout.rq").read_text(encoding="utf-8")
    counts = [(row.tool, int(row.rows), int(row.events)) for row in base.query(fanout)]
    expect("join rows / events", counts, [(L.T101, 4, 2), (L.T102, 2, 1)])

    def latest(n, loan=L.L2, who=L.Lin):
        return L.T101, Literal(n), LATEST, loan, who

    expect("week", report(base, query), [latest(2)])
    base.remove((None, L.tag, None))
    expect("no tags", report(base, query), [latest(2)])
    base.remove((L.L1, None, None))
    expect("only one loan per tool", report(base, query), [])

    def add_event(graph, name, tool, time, borrower):
        for predicate, value in [(RDF.type, L.Loan), (L.tool, tool), (L.out, time), (L.borrower, borrower)]:
            graph.add((name, predicate, value))

    graph = read_graph()
    monday = Literal("2026-06-01T00:00:00Z", datatype=XSD.dateTime)
    add_event(graph, L.L5, L.T101, monday, L.Lin)
    add_event(graph, L.L6, L.T103, LATEST, L.Jo)
    expect("include Monday midnight, keep same-model tools separate", report(graph, query), [latest(3)])
    add_event(graph, L.L7, L.T101, LATEST, L.Jo)
    expect("return both tied loans in IRI order", report(graph, query), [latest(4), latest(4, L.L7, L.Jo)])
    add_event(graph, L.L8, L.T103, monday, L.Jo)
    expect("a second qualifying tool with one repeat borrower", report(graph, query),
           [latest(4), latest(4, L.L7, L.Jo), (L.T103, Literal(2), LATEST, L.L6, L.Jo)])


def check_shapes(shapes):
    def verify(case, change, expected):
        data = read_graph()
        change(data)
        conforms, results, _ = validate(data, shacl_graph=shapes, inference="none")
        found = set()
        for item in results.subjects(RDF.type, SH.ValidationResult):
            found.add((results.value(item, SH.focusNode), results.value(item, SH.resultPath),
                       results.value(item, SH.sourceConstraintComponent)))
        expect(case, (conforms, found), (not expected, expected))

    verify("baseline, including absent returns", lambda g: None, set())
    verify("L1 missing time", lambda g: g.remove((L.L1, L.out, None)),
           {(L.L1, L.out, SH.MinCountConstraintComponent)})
    verify("L2 two tools", lambda g: g.add((L.L2, L.tool, L.T103)),
           {(L.L2, L.tool, SH.MaxCountConstraintComponent)})
    verify("L2 return before checkout", lambda g: g.add((L.L2, L.back, g.value(L.L1, L.out))),
           {(L.L2, L.out, SH.LessThanOrEqualsConstraintComponent)})
    verify("L2 immediate return", lambda g: g.add((L.L2, L.back, LATEST)), set())
    verify("L3 missing type", lambda g: g.remove((L.L3, RDF.type, L.Loan)),
           {(L.L3, None, SH.ClassConstraintComponent)})
    verify("L3 member used as tool", lambda g: g.set((L.L3, L.tool, L.Lin)),
           {(L.L3, L.tool, SH.ClassConstraintComponent)})
    verify("L2 untyped time", lambda g: g.set((L.L2, L.out, Literal("2026-06-04T14:00:00Z"))),
           {(L.L2, L.out, SH.DatatypeConstraintComponent)})
    verify("L1 missing borrower", lambda g: g.remove((L.L1, L.borrower, None)),
           {(L.L1, L.borrower, SH.MinCountConstraintComponent)})
    verify("L2 two returns", lambda g: g.add((L.L2, L.back, LATEST)).add((L.L2, L.back, g.value(L.L4, L.out))),
           {(L.L2, L.back, SH.MaxCountConstraintComponent)})
    verify("L5 type only", lambda g: g.add((L.L5, RDF.type, L.Loan)),
           {(L.L5, path, SH.MinCountConstraintComponent) for path in (L.out, L.tool, L.borrower)})
    anonymous = BNode()
    verify("L1 unnamed member", lambda g: g.add((anonymous, RDF.type, L.Member)).set((L.L1, L.borrower, anonymous)),
           {(L.L1, L.borrower, SH.NodeKindConstraintComponent)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", type=Path, default=HERE / "weekly.rq")
    parser.add_argument("--shapes", type=Path, default=HERE / "shapes.ttl")
    args = parser.parse_args()
    try:
        check_snapshot()
        check_shapes(Graph().parse(args.shapes, format="turtle"))
        check_week(args.query.read_text(encoding="utf-8"))
    except AssertionError as error:
        raise SystemExit(f"FAIL {error}") from None
    print("All loan checks passed.")
