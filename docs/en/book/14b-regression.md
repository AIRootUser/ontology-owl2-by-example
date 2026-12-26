# 14.2. Which answers change after an edit?

[简体中文](../../zh-CN/book/14b-regression.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Source guide](field-guide.md)

You inherit the weekly report. One contributor changes a comparison to include the last second of Sunday. Another removes a target declaration because selecting by type seems sufficient. Both files still parse. How can you show exactly what changed before anyone sends the next report?

## Establish a reproducible baseline

Follow the [setup](../../../README.md#try-the-lab) and run this from the repository root. The checker reads the fixtures without changing them. Shape cases get fresh graphs. Some query cases deliberately build on previous additions so you can follow the changing answer.

~~~sh
python examples/loans/check.py
~~~

Expect 12 shape cases, one join diagnostic and six report cases, ending in `All loan checks passed.`. Read `PASS L3 missing type (False | …)` at two levels. False means the data failed validation. PASS means the check correctly caught it. Both `+00:00` and `Z` indicate UTC.

```mermaid
flowchart LR
    a["Fix inputs and expectations"] --> b["Run baseline"]
    b --> c["Change one condition"]
    c --> d["Find first differing result"]
    d --> e["Keep the smallest revealing example"]
    e --> f["Repair and rerun all cases"]
```

## Experiment one · How does one more loan add a whole tool?

Save the [weekly report](../../../examples/loans/weekly.rq) as `mine.rq` at the repository root. Change only the upper bound from `<` to `<=`. Predict the extra loan ID before running.

~~~sh
python examples/loans/check.py --query mine.rq
~~~

<details>
<summary>Inspect the first difference</summary>

The first failure is `FAIL week`. T102 used to have only L3. Next week's L4 now brings it up to the threshold. The extra row contains T102, 2, midnight on June 8, L4 and Lin. L3 and L4 alone can reproduce the difference. The original interval already included Sunday's final second. Restore the exclusive bound. Excluding next week's midnight also handles fractional seconds just before it.

</details>

## Experiment two · How does a missed record fail the test?

Save the [shapes](../../../examples/loans/shapes.ttl) as `mine.ttl`. If you kept the Stage 2 submission under that name, choose another filename and adjust the commands. Remove only the entire line beginning with `sh:targetSubjectsOf`.

~~~sh
python examples/loans/check.py --shapes mine.ttl
~~~

<details>
<summary>Read the expected and observed results</summary>

The first difference is `FAIL L3 missing type`. The test expects a class violation on L3 with no path. It receives conformance and an empty result list. L3 never became a target, so another required field cannot help. Restore the line. Look at L5 with just its type. The other route selects it, revealing three missing fields, tool, borrower and checkout time.

</details>

## Independent assignment · Work from the contract alone

Close the reference files. Use the [snapshot](../../../examples/loans/loans.ttl) and [validation contract](13c-contract.md) to write your own query and shapes. Return `?tool ?count ?latest ?loan ?who` in that order. Sort by tool IRI then loan IRI, both ascending. Use an integer count and keep the timestamp datatype. Require exactly one tool IRI and one borrower IRI pointing to instances of Tool and Member respectively. Use dateTime for checkout and return. See the [weekly report](13b-weekly.md) for the window and ties.

~~~sh
python examples/loans/check.py --query mine.rq --shapes mine.ttl
~~~

Hand in a change note covering **input version, one edit, first difference, counterexample retained and result after repair**. The checks compare behavior, so alternative implementations can work. Passing finite cases is no proof for every possible input. Design one more fixture that breaks a plausible mistake.

<details>
<summary>Extra challenge and answer</summary>

A faulty implementation counts distinct borrowers. Have one person take the same tool out twice. There are two loans and one person. The final case already exercises this with T103. For a fresh example, give two qualifying tools the same latest time and different borrowers. Trace the false pairings in a query that joins back on time alone.

</details>

## Apply the method to the capstone

For [North Site](15-north-site.md), keep the entailments, result rows and validation report separate. After a dependency upgrade run the old data first, then introduce new records. If a row disappears, compare asserted and inferred facts before inspecting query filters. If violations disappear, check the targets first. For an example of a violation query connected to a build, study [ROBOT](field-guide.md#verify).

---

[← Previous · 14. Inspect inferences and diagnose a conflict](14-protege.md) · [Next · 15. Capstone · Model and verify North Site →](15-north-site.md)
