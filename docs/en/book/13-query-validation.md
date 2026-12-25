# 13. Query with SPARQL and validate with SHACL

[简体中文](../../zh-CN/book/13-query-validation.md) · [Learning path](../../../README.md)

Return to the original [quick lab directory](../../../examples/tool-library) and follow the [setup commands](../../../README.md#try-the-lab). Open [find-tools.rq](../../../examples/tool-library/find-tools.rq) to see how the query finds tools stored at East Site and their asset codes.

~~~sparql
PREFIX lib: <https://example.org/tool-library#>

SELECT ?tool ?code WHERE {
    lib:eastSite lib:stores ?tool .
    ?tool a lib:StoredTool ;
          lib:assetCode ?code .
}
ORDER BY ?code
~~~

Read the three conditions in `WHERE`. East Site stores an item, the item belongs to `StoredTool`, and it has an asset code. The shared variable `?tool` requires the same item to satisfy all three. Think back to the [wrench in Chapter 12](12-capstone.md). After you removed its code, the first two patterns could still match in the inferred graph. The third had no value for `?code`, so the whole row disappeared.

Before inference, the graph says that tools are kept at East Site. The query looks for the inverse direction, `stores`, and also expects the `StoredTool` type. The plain RDFLib query initially finds no matches. After the rule engine adds those triples, SPARQL returns T-101 and T-102. Other SPARQL environments may use different entailment settings.

[shapes.ttl](../../../examples/tool-library/shapes.ttl) targets Tool and requires exactly one string asset code. The validation step runs on a fresh graph with no OWL rule expansion. It includes the ontology vocabulary, so SHACL's class targeting follows the stated subclass path from Power Tool to Tool. This is why the negative case catches the sander even though it was explicitly typed only as Power Tool.

~~~text
SPARQL before inference: 0 rows
SPARQL after inference: 2 rows
  lib:drill T-101
  lib:ladder T-102
SHACL base data conforms: True
SHACL base + missing-code record conforms: False
  lib:sander missing required value at lib:assetCode
All lab checks passed.
~~~

**Exercise.** Change the query temporarily to match the recorded direction and drop the `StoredTool` type pattern. Run the script without `--check`, then restore the query. How many rows are visible before inference?

**Check.** Both rows are already visible with `?tool lib:keptAt lib:eastSite ; lib:assetCode ?code .`. To experiment with validation, give the sander `lib:assetCode 103`. That value is present, but the SHACL report graph will show a datatype violation because Turtle interprets it as an integer.

[Next · Inspect inferred facts in Protégé](14-protege.md) · [W3C SPARQL Query Language](https://www.w3.org/TR/sparql11-query/) · [W3C SHACL](https://www.w3.org/TR/shacl/)
