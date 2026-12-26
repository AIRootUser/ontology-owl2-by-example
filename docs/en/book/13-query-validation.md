# 13. Query with SPARQL and validate with SHACL

[简体中文](../../zh-CN/book/13-query-validation.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

Return to the original [quick lab directory](../../../examples/tool-library) and follow the [setup commands](../../../README.md#try-the-lab). Open [find-tools.rq](../../../examples/tool-library/find-tools.rq) to see how the query finds tools stored at East Site and their asset codes.

```mermaid
flowchart LR
    a["East"] -->|stores| b["One shared tool"]
    b -->|type| c["StoredTool"]
    b -->|asset code| d["Value to return"]
```

~~~sparql
PREFIX lib: <https://example.org/tool-library#>

SELECT ?tool ?code WHERE {
    lib:eastSite lib:stores ?tool .
    ?tool a lib:StoredTool ;
          lib:assetCode ?code .
}
ORDER BY ?code
~~~

Read the three conditions in `WHERE`. East Site stores an item, the item belongs to `StoredTool`, and it has an asset code. The shared variable `?tool` requires the same item to satisfy all three. Imagine a wrench at the site being queried. If you removed its code, the first two patterns could still match in the inferred graph. The third had no value for `?code`, so the whole row disappeared.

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

## Start with one variable

Use the `study/west/` copy from [Chapter 12](12-capstone.md) throughout. Leave inference off for now. Save the next query as `study/east.rq`. The first command reads just the facts. Use the second command later each time you edit `study/west/find-tools.rq` or the data.

~~~sparql
PREFIX lib: <https://example.org/tool-library#>
SELECT ?tool ?code WHERE {
  ?tool lib:keptAt lib:eastSite .
  ?tool lib:assetCode ?code .
}
ORDER BY ?code
~~~

~~~sh
python examples/practice.py query study/west/data.ttl study/east.rq
python study/west/run.py
~~~

`PREFIX` expands names. Each period in `WHERE` ends a pattern. The first pattern binds `?tool` to drill or ladder. Reusing it in the second pattern selects the code of that same item, giving two rows. `SELECT` picks columns and `ORDER BY` sorts them. Change only the second `?tool` inside the braces to `?other` and rerun the first command. Each tool can now pair with both codes. Two of the four rows assign someone else's code. Undo the change. Chapter 11 had two identifiers for one object. Here independent variables created false pairs. Removing duplicate rows alone cannot fix either problem.

**Exercise.** Change the query temporarily to match the recorded direction and drop the `StoredTool` type pattern. Run the script without `--check`, then restore the query. How many rows are visible before inference?

<details>
<summary>Show a hint</summary>

Read data.ttl and bind the location and code directly for each item.

</details>

<details>
<summary>Check your reasoning</summary>

Both rows are already visible with `?tool lib:keptAt lib:eastSite ; lib:assetCode ?code .`. To experiment with validation, append `lib:sander lib:assetCode 103 .` on a new line in `study/west/data-invalid.ttl`, run the copy and remove that line. That value is present, but the SHACL report graph will show a datatype violation because Turtle interprets it as an integer.

</details>

## Warm-up · Why did the West Site wrench disappear from the results?

West Site receives a wrench. Your revised model should answer two questions. Which tools does West Site store? Which tools have records that pass the asset code requirements?

1. Edit `study/west/data.ttl`. Add `westSite` as a Site and `wrench` as a Tool, then record where the wrench is kept and assign T-201.
2. In the copy of `find-tools.rq`, change `lib:eastSite` to `lib:westSite`. Run the copied `run.py` without `--check` because the verification mode expects the original answers.
3. Replace the semicolon after `lib:westSite` in the wrench record with a period, delete the code line, and run again. Look at the SHACL result for the base data separately from the result that also includes the intentionally incomplete sander. Restore the code to pass the base check again.

<details>
<summary>Worked answer</summary>

Append this to the copy of `data.ttl`.

~~~turtle
lib:westSite a owl:NamedIndividual, lib:Site .
lib:wrench a owl:NamedIndividual, lib:Tool ;
    lib:keptAt lib:westSite ;
    lib:assetCode "T-201" .
~~~

With the West Site query, there are zero rows before inference and one row afterward, `lib:wrench T-201`. The base records conform. Removing the code makes the base records fail and removes the wrench from the query output, since the query requires a code. The inverse relation and inferred type still follow from the remaining statements.

</details>

**Further exercise.** The same wrench went out twice. Who borrowed it each time, when, and which loans have a return date? Use the [loan model from Chapter 5](05-design-method.md) to give each loan a separate record linked to the tool, borrower, and dates. Write a query that uses `OPTIONAL` for the return date so it keeps loans that lack this value.

<details>
<summary>One solution to the extra exercise</summary>

Keep the `lib:` prefix in the copy and add these two records.

~~~turtle
lib:l1 lib:item lib:wrench ; lib:borrower lib:jo ; lib:out "Mon" ; lib:back "Tue" .
lib:l2 lib:item lib:wrench ; lib:borrower lib:lin ; lib:out "Thu" .
~~~

Append the two lines above to `study/west/data.ttl`. Save the following query as `study/back.rq`. Run it separately because it returns four columns. Keep the original two-column `find-tools.rq`.

~~~sparql
PREFIX lib: <https://example.org/tool-library#>
SELECT ?loan ?who ?out ?back WHERE {
    ?loan lib:item lib:wrench ; lib:borrower ?who ; lib:out ?out .
    OPTIONAL { ?loan lib:back ?back }
}
ORDER BY ?loan
~~~

~~~sh
python examples/practice.py query study/west/data.ttl study/back.rq
~~~

Look for `—` on row `l2`. Replace `OPTIONAL { ?loan lib:back ?back }` with `?loan lib:back ?back .`, save and rerun.

Both loans have a checkout time. The second has no binding for the return time. Requiring the return pattern leaves only the first row. A delayed record can also explain the missing value.

</details>

[W3C SPARQL Query Language](https://www.w3.org/TR/sparql11-query/) · [W3C SHACL](https://www.w3.org/TR/shacl/)

---

[← Previous · 12. Read three kinds of lab results](12-capstone.md) · [Next · 13.2. Why did two loans turn into four? →](13b-weekly.md)
