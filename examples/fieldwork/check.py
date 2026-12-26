"""Check the two transfer exercises locally. No vocabulary downloads or inference."""
from decimal import Decimal
from pathlib import Path

from rdflib import Graph, Literal, Namespace, SKOS, SOSA

HERE = Path(__file__).resolve().parent
W = Namespace("https://example.org/workshop#")


def run(graph, name):
    return list(graph.query((HERE / name).read_text(encoding="utf-8")))


def check(condition, message):
    if not condition:
        raise AssertionError(message)
    print("PASS", message)


graph = Graph().parse(HERE / "catalog.ttl")
zh = Literal("电钻", lang="zh")
check(run(graph, "catalog.rq") == [(W.T101, zh), (W.T103, zh)], "two items, one Chinese label each")
check((W.drills, SKOS.broader, W.equipment) not in graph, "no direct edge to equipment")
check((W.drills, SKOS.closeMatch, W.drivers) not in graph, "no explicit end-to-end match")
graph.remove((W.powerTools, SKOS.broader, W.equipment))
check(not run(graph, "catalog.rq"), "removing the middle link removes both results")

graph = Graph().parse(HERE / "readings.ttl")
expected = [(W.r1, Decimal("18.2")), (W.r2, Decimal("17.9"))]


def volts():
    return [(row.reading, row.volts.toPython()) for row in run(graph, "volts.rq")]


check(volts() == expected, "18.2 V then 17.9 V")
graph.set((W.r2, W.unit, W.unknown))
check(volts() == expected[:1], "unsupported unit excluded")
graph.set((W.r2, W.unit, W.millivolt))
graph.set((W.r2, SOSA.hasFeatureOfInterest, W.battery10))
check(volts() == expected[:1], "a different battery is out of scope")
