"""Run the book exercises on your own files. 在自己的副本上做练习。"""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import Graph, Literal, Namespace, RDF, RDFS
from pyparsing import ParseBaseException
from rdflib.namespace import OWL, SH
from rdflib.plugins.parsers.notation3 import BadSyntax

HERE = Path(__file__).resolve().parent
STUDY = Path("study")
SMALL = Namespace("https://example.org/tool-library#")
LIB = Namespace("https://example.org/ontology-course/library#")


def init():
    copies = {
        "library.ttl": "owl2/library.ttl", "north.ttl": "owl2/library.ttl",
        "repair.ttl": "model-clinic/starter.ttl", "north-shapes.ttl": "tool-library/shapes.ttl",
        **{name: "fieldwork/" + name for name in ("catalog.ttl", "catalog.rq", "readings.ttl", "volts.rq")},
        **{name: "loans/" + name for name in ("loans.ttl", "weekly.rq", "shapes.ttl")},
        **{"west/" + name: "tool-library/" + name for name in
           ("data.ttl", "data-invalid.ttl", "ontology.ttl", "find-tools.rq", "shapes.ttl", "run.py")},
    }
    STUDY.mkdir(exist_ok=True)
    if not any(STUDY.iterdir()):
        (STUDY / ".gitignore").write_text("*\n", encoding="utf-8")
    for name, source in copies.items():
        dest = STUDY / name
        dest.parent.mkdir(exist_ok=True)
        if not dest.exists():
            shutil.copyfile(HERE / source, dest)
            print("+", dest)
    print("Ready. Existing work retained. / 已就绪，保留已有文件。")


def load(path):
    try:
        return Graph().parse(path, format="turtle")
    except BadSyntax as error:
        raise ValueError(f"{path} — Turtle: {error}") from error


def show(row):
    return " | ".join("—" if term is None else str(term) for term in row)


def query(data, request, rl):
    graph = load(data)
    if rl:
        DeductiveClosure(OWLRL_Semantics).expand(graph)
    result = graph.query(request.read_text(encoding="utf-8"))
    if result.type != "SELECT":
        raise ValueError("Use SELECT / 请使用 SELECT")
    print(show(result.vars))
    rows = list(result)
    for row in rows:
        print(show(row))
    print(f"rows / 行数 = {len(rows)}")


def first(data):
    g = load(data)
    t = SMALL
    expected = {
        (t.drill, RDF.type, t.PowerTool), (t.PowerTool, RDFS.subClassOf, t.Tool),
        (t.drill, t.keptAt, t.eastSite), (t.drill, t.assetCode, Literal("T-101")),
        (t.ladder, RDF.type, t.Tool), (t.ladder, t.keptAt, t.eastSite),
    }
    actual = {triple for triple in g if triple[1] != RDFS.label}
    for label, diff in [("Missing / 缺少", expected - actual), ("Extra / 多出", actual - expected)]:
        for triple in sorted(diff, key=str):
            print(label, " ".join(term.n3() for term in triple))
    if actual != expected:
        raise ValueError("Check the six asserted triples / 请核对六条显式事实")
    print("PASS 6 triples / 六条事实正确")

    def report(kind):
        print(kind, "drill a Tool =", (t.drill, RDF.type, t.Tool) in g,
              "ladder a PowerTool =", (t.ladder, RDF.type, t.PowerTool) in g)

    report("raw / 原始")
    DeductiveClosure(OWLRL_Semantics).expand(g)
    report("RL / 规则扩展")


def require(condition, message):
    if not condition:
        raise ValueError(message)
    print("PASS", message)


def check_codes(graph, shapes):
    require(validate(graph, shacl_graph=shapes, inference="none")[0], "Base SHACL / 原始提交通过")
    for values, component in [
        ([], SH.MinCountConstraintComponent),
        (["T-301", "T-302"], SH.MaxCountConstraintComponent),
        ([301], SH.DatatypeConstraintComponent),
    ]:
        sample = Graph() + graph
        sample.remove((LIB.saw, LIB.assetCode, None))
        for value in values:
            sample.add((LIB.saw, LIB.assetCode, Literal(value)))
        valid, report, _ = validate(sample, shacl_graph=shapes, inference="none")
        failures = [(report.value(r, SH.focusNode), report.value(r, SH.resultPath),
                     report.value(r, SH.sourceConstraintComponent))
                    for r in report.subjects(RDF.type, SH.ValidationResult)]
        require(not valid and failures == [(LIB.saw, LIB.assetCode, component)],
                f"{values} → saw / assetCode / {component.split('#')[-1]}")


def north():
    """Rebuild from the learner's input. Never grade a stale export."""
    graph = load(STUDY / "north.ttl")
    shapes = load(STUDY / "north-shapes.ttl")
    coverage = (LIB.amina, LIB.coversTool, LIB.saw)
    types = [(LIB.saw, RDF.type, LIB.StoredTool), (LIB.loanNorth, RDF.type, LIB.ShortLoan)]
    manages = (LIB.amina, LIB.managesSite, LIB.northSite)
    duration = (LIB.loanNorth, LIB.durationHours, Literal(6))
    require(all(t not in graph for t in [coverage, *types]), "No copied conclusions / 未手填三项结论")
    require((LIB.northSite, OWL.differentFrom, LIB.eastSite) in graph
            or (LIB.eastSite, OWL.differentFrom, LIB.northSite) in graph,
            "North and East explicitly distinct / 明确声明北区与东区不同")
    require(all(t in graph for t in [manages, duration, (LIB.saw, LIB.normallyKeptAt, LIB.northSite),
                                      (LIB.saw, RDF.type, LIB.PowerTool),
                                      (LIB.northSite, RDF.type, LIB.BranchSite),
                                      (LIB.loanNorth, LIB.forTool, LIB.saw),
                                      (LIB.saw, LIB.issuerCode, Literal("north")),
                                      (LIB.saw, LIB.assetCode, Literal("T-301"))]),
            "North source facts / 核对管理、常设点、借用、时长和编号")
    check_codes(graph, shapes)
    requests = {name: (STUDY / (name + ".rq")).read_text(encoding="utf-8") for name in ("north", "types")}
    for name, request in requests.items():
        require(not list(graph.query(request)), f"{name}.rq raw / 原始图 0")

    def inferred(directory):
        source, target = directory / "input.ttl", directory / "output.ttl"
        graph.serialize(source, format="turtle")
        subprocess.run(["java", "-jar", str(STUDY / "robot.jar"), "reason", "--reasoner", "hermit",
                        "--input", str(source), "--axiom-generators", "ClassAssertion PropertyAssertion",
                        "--include-indirect", "true", "--output", str(target)], check=True)
        return load(target)

    def check(g, name, columns, expected):
        result = g.query(requests[name])
        rows = list(result)
        if list(map(str, result.vars)) != columns or sorted(rows, key=show) != sorted(expected, key=show):
            raise ValueError(f"{name}.rq — expected / 预期 {columns} {list(map(show, expected))}, "
                             f"actual / 实测 {show(result.vars)} {list(map(show, rows))}")
        print(f"PASS {name}.rq → {len(rows)}")

    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        print("Base / 原始事实")
        both = [(s, t) for s, _, t in types]
        base = inferred(directory)
        check(base, "north", ["tool"], [(LIB.saw,)])
        check(base, "types", ["item", "type"], both)
        print("Without management / 去掉管理关系")
        graph.remove(manages)
        changed = inferred(directory)
        check(changed, "north", ["tool"], [])
        check(changed, "types", ["item", "type"], both)
        print("Only change duration / 只改为 25 小时")
        graph.add(manages)
        graph.remove(duration)
        graph.add((LIB.loanNorth, LIB.durationHours, Literal(25)))
        changed = inferred(directory)
        check(changed, "north", ["tool"], [(LIB.saw,)])
        check(changed, "types", ["item", "type"], [(LIB.saw, LIB.StoredTool)])
    print("PASS North / 北区验收通过")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="task", required=True)
    sub.add_parser("init", help="Prepare study/ once / 建立练习副本")
    sub.add_parser("north", help="Grade the North project / 北区验收")
    rdf = sub.add_parser("rdf", help="Check chapter 6 / 核对第一张图")
    rdf.add_argument("data", type=Path)
    select = sub.add_parser("query", help="Run a SELECT / 运行查询")
    select.add_argument("data", type=Path)
    select.add_argument("request", type=Path)
    select.add_argument("--rl", action="store_true")
    args = parser.parse_args()
    if args.task == "init":
        init()
    elif args.task == "rdf":
        first(args.data)
    elif args.task == "query":
        query(args.data, args.request, args.rl)
    else:
        north()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, ParseBaseException, subprocess.CalledProcessError) as error:
        raise SystemExit(f"STOP / 请检查 — {error}") from error
