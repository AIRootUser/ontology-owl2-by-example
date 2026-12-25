# 5. Query and validate

[简体中文](../zh-CN/05-query-validation.md) · [Contents](../../README.md)

Follow the [setup commands](../../README.md#try-the-lab) and run the lab. [find-tools.rq](../../examples/tool-library/find-tools.rq) asks for the asset codes of stored tools at East Site. SPARQL joins the triple patterns on `?tool`.

Before inference, the graph says that tools are kept at East Site. The query looks for the inverse direction, `stores`, and also expects the `StoredTool` type. The plain RDFLib query initially finds no matches. After the rule engine adds those triples, SPARQL returns T-101 and T-102. Other SPARQL environments may use different entailment settings.

[shapes.ttl](../../examples/tool-library/shapes.ttl) targets Tool and requires exactly one string asset code. The validation step runs on a fresh graph with no OWL rule expansion. It includes the ontology vocabulary, so SHACL's class targeting follows the stated subclass path from Power Tool to Tool. This is why the negative case catches the sander even though it was explicitly typed only as Power Tool.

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

[Next · Work in Protégé](06-protege.md) · [W3C SPARQL Query Language](https://www.w3.org/TR/sparql11-query/) · [W3C SHACL](https://www.w3.org/TR/shacl/)
