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

Open `study/weekly.rq`, the [weekly report](../../../examples/loans/weekly.rq) copied in [Chapter 6](06-rdf-to-owl.md#desk). Change only the upper bound from `<` to `<=`. Predict the extra loan ID before running.

~~~sh
python examples/loans/check.py --query study/weekly.rq
~~~

<details>
<summary>Inspect the first difference</summary>

The first failure is `FAIL week`. T102 used to have only L3. Next week's L4 now brings it up to the threshold. The extra row contains T102, 2, midnight on June 8, L4 and Lin. L3 and L4 alone can reproduce the difference. The original interval already included Sunday's final second. Restore the exclusive bound. Excluding next week's midnight also handles fractional seconds just before it.

</details>

## Experiment two · How does a missed record fail the test?

Open `study/shapes.ttl`, your copy of the [shapes](../../../examples/loans/shapes.ttl). Remove only the entire line beginning with `sh:targetSubjectsOf`.

~~~sh
python examples/loans/check.py --shapes study/shapes.ttl
~~~

<details>
<summary>Read the expected and observed results</summary>

The first difference is `FAIL L3 missing type`. The test expects a class violation on L3 with no path. It receives conformance and an empty result list. L3 never became a target, so another required field cannot help. Restore the line. Look at L5 with just its type. The other route selects it, revealing three missing fields, tool, borrower and checkout time.

</details>

## Independent assignment · Work from the contract alone

Close the reference files. Use the [snapshot](../../../examples/loans/loans.ttl) and [validation contract](13c-contract.md) to write your own query and shapes. Return `?tool ?count ?latest ?loan ?who` in that order. Sort by tool IRI then loan IRI, both ascending. Use an integer count and keep the timestamp datatype. Require exactly one tool IRI and one borrower IRI pointing to instances of Tool and Member respectively. Use dateTime for checkout and return. See the [weekly report](13b-weekly.md) for the window and ties.

**Begin with empty files.** Create `study/report.rq` and `study/contract.ttl`. Preserve both experiment copies. Each step below gives you an intermediate result you can inspect.

| Build up to this point | Ask yourself | Observable result |
| --- | --- | --- |
| Match loans, tools and times, then filter | Why does L4 fall outside? | Three slips, L1, L2 and L3 |
| Group only by tool, add COUNT and MAX | Can tags change the count? | T101 twice, T102 once |
| Apply the threshold and wrap the subquery in outer braces | Which variables join back? | Both tool and latest time agree, recovering L2 and Lin |
| Start with the one-property shape in Lesson 13.3 | Which slips never enter? | Removing L3's type exposes the gap |
| Complete targets, type, borrower and both times | What if return time is absent? | L2 passes and reversed times fail |

The first command reads your five slips. The second checks them against your shape. Run them independently. The joint test below then uses your two files on more snapshots. For a column error check aliases and order in the final SELECT. Different sort orders can affect row comparisons too.

~~~sh
python examples/practice.py query study/loans.ttl study/report.rq
pyshacl -s study/contract.ttl study/loans.ttl
~~~

~~~sh
python examples/loans/check.py --query study/report.rq --shapes study/contract.ttl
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
