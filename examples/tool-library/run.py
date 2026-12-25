"""Run the community tool library lab, or verify its expected results."""

import argparse
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import Graph, Namespace, RDF
from rdflib.namespace import SH

HERE = Path(__file__).resolve().parent
LIB = Namespace("https://example.org/tool-library#")


def load_graph(*files):
    graph = Graph()
    for name in files:
        graph.parse(HERE / name, format="turtle")
    return graph


def print_violations(data, report):
    results = [
        (report.value(result, SH.focusNode), report.value(result, SH.resultPath),
         report.value(result, SH.sourceConstraintComponent))
        for result in report.subjects(RDF.type, SH.ValidationResult)
    ]
    for focus, path, constraint in results:
        node = data.namespace_manager.normalizeUri(focus)
        property_path = data.namespace_manager.normalizeUri(path)
        if constraint == SH.MinCountConstraintComponent:
            print(f"  {node} missing required value at {property_path}")
        else:
            component = data.namespace_manager.normalizeUri(constraint)
            print(f"  {node} violates {component} at {property_path}")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if a result differs")
    options = parser.parse_args()

    graph = load_graph("ontology.ttl", "data.ttl")
    query = (HERE / "find-tools.rq").read_text(encoding="utf-8")
    before = list(graph.query(query))
    print(f"SPARQL before inference: {len(before)} rows")

    DeductiveClosure(OWLRL_Semantics).expand(graph)
    after = [(tool, str(code)) for tool, code in graph.query(query)]
    print(f"SPARQL after inference: {len(after)} rows")
    for tool, code in after:
        print(f"  {graph.namespace_manager.normalizeUri(tool)} {code}")

    shapes = load_graph("shapes.ttl")
    valid, base_report, _ = validate(
        load_graph("ontology.ttl", "data.ttl"), shacl_graph=shapes, inference="none"
    )
    invalid, report, _ = validate(
        load_graph("ontology.ttl", "data.ttl", "data-invalid.ttl"),
        shacl_graph=shapes,
        inference="none",
    )
    print(f"SHACL base data conforms: {valid}")
    print_violations(graph, base_report)
    print(f"SHACL base + missing-code record conforms: {invalid}")
    results = print_violations(graph, report)

    if options.check:
        expected = [(LIB.drill, "T-101"), (LIB.ladder, "T-102")]
        expected_violation = [(LIB.sander, LIB.assetCode, SH.MinCountConstraintComponent)]
        if before or after != expected or not valid or invalid or results != expected_violation:
            raise SystemExit("Unexpected lab results")
        print("All lab checks passed.")


if __name__ == "__main__":
    main()
