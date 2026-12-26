# 13.3. How did a broken record pass validation?

[简体中文](../../zh-CN/book/13c-contract.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Source guide](field-guide.md)

Five loans pass validation. You remove `a :Loan` from L3 and the report still says everything conforms. Yet L3 disappears from the next report that selects loans by type. Before tightening a constraint, ask **which nodes reached the validator**.

## Two ways in, one set of requirements

With only `sh:targetClass :Loan`, L3 drops out of the target set when its only evidence of membership disappears from this raw graph. The required fields are never checked on that node. Read the first three declarations of the [shape](../../../examples/loans/shapes.ttl) separately.

~~~turtle
:LoanShape a sh:NodeShape ;
    sh:targetClass :Loan ;
    sh:targetSubjectsOf :tool, :borrower, :out, :back ;
    sh:class :Loan .
~~~

- The class target picks up instances of Loan. Even a record consisting of a type and no fields reaches the shape.
- The subjects-of target also selects subjects using any of four outgoing properties. L3 still has a borrower and a checkout time, so this route catches it. The targets form a union.
- `sh:class` imposes a requirement on the selected nodes. Each must be an instance of Loan. Without a suitable type or subclass path, L3 itself produces a violation.

```mermaid
flowchart LR
    a["Selected by type"] --> c["Union of targets"]
    b["Selected by predicates"] --> c
    c --> d["Is this node a Loan?"]
    c --> e["Check each property"]
    d --> f["Node-level finding"]
    e --> g["Finding with a path"]
```

Here all four predicates are reserved for loan records. If reservations also use `:tool`, the second route can select reservations by mistake. Separate the submission graphs or supply targets from a trusted batch manifest. If a whole record vanishes in transit, neither route can find it. Reconcile incoming IDs against the source manifest.

## Why does the time comparison start at checkout?

This fragment is a value of `sh:property`. Starting at a loan, follow `:out` and compare its values with every `:back` value **on the same loan**.

~~~turtle
[ sh:path :out ; sh:minCount 1 ; sh:maxCount 1 ;
  sh:datatype xsd:dateTime ; sh:lessThanOrEquals :back ]
~~~

Exactly one checkout time is required. A return is optional and limited to one. With no return there are no pairs that can violate the comparison, so L2 passes. Equality permits immediate return. Requiring a return time for every closed loan would need a definition of closed status and a corresponding condition. This shape makes no such promise.

## Write one shape from a business requirement

“Every loan must submit one tool identifier.” Circle the population and the link to follow. Then ask how many values, whether each is an identifier, and whether it denotes a tool. Save this as `study/one.ttl`.

~~~turtle
@prefix : <https://example.org/loans#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .

:OneTool a sh:NodeShape ;
    sh:targetClass :Loan ;
    sh:property [
        sh:path :tool ; sh:minCount 1 ; sh:maxCount 1 ;
        sh:nodeKind sh:IRI ; sh:class :Tool
    ] .
~~~

~~~sh
pyshacl -s study/one.ttl study/loans.ttl
pyshacl -s study/shapes.ttl study/loans.ttl
~~~

Both commands should show `Conforms: True` for the original five slips. In `study/loans.ttl` change only `:L3 a :Loan ; :tool :T102 ;` to `:L3 :tool :T102 ;`, keeping the borrower and times. Rerun both. The small shape still passes. The full shape reports `ClassConstraintComponent` on L3. Exit code 1 here indicates a violation. A syntax error means validation has yet to start. Check the semicolons.

Restore the type and append `:L3 :tool :T103 .` on a new line. Both reports should identify L3, tool and MaxCount. Remove that line and both pass. Try keeping just `:Lin` as the tool value. A single IRI meets the count and node-kind requirements but fails the Tool class check. Restore T102.

## Trace a validation result to the record

The [checker](../../../examples/loans/check.py) reloads the original graph for each change and disables extra pre-inference. Read `sh:focusNode` for the record, `sh:resultPath` for the field and `sh:sourceConstraintComponent` for the test. The table omits the common suffix `ConstraintComponent`.

| Independent edit | Focus | Path | Component or result |
| --- | --- | --- | --- |
| Delete checkout time | L1 | out | MinCount |
| Add T103 as a second tool | L2 | tool | MaxCount |
| Return before checkout | L2 | out | LessThanOrEquals |
| Return at checkout | — | — | Pass |
| Remove the type | L3 | absent | Class |
| Use member Lin as the tool | L3 | tool | Class |
| Replace the typed time with a lookalike string | L2 | out | Datatype |
| Delete the borrower | L1 | borrower | MinCount |
| Add two distinct return times | L2 | back | MaxCount |
| Add L5 with only its Loan type | L5 | tool, borrower, out | Three MinCount results |
| Replace the borrower with a blank node typed Member | L1 | borrower | NodeKind |

Look closely at the third row. The path identifies where the comparison starts. Consult the source slip to decide which timestamp needs correction. A node-level class result can lack a path. Tests tied to a particular error sentence can break when a validator changes version or language.

~~~sh
python examples/loans/check.py
~~~

**Self-test.** If you write the identical tool triple twice in Turtle, will MaxCount fire? What if you use two IRIs and assert that both identify the same item?

<details>
<summary>Check the result and its scope</summary>

Identical triples collapse in the graph. Two different IRIs give two value nodes on this raw input, so the shape detects excess values. Asserting OWL identity does not rewrite the RDF nodes. If you normalize identity first, specify the resulting input and provenance policy and test both graphs.

Consider another variation. A domain axiom could infer Loan before validation, allowing a record that lacks the required source assertion to pass. Keep the raw submission and validate on the agreed graph. Where subclasses are allowed, `sh:class` alone cannot guarantee the literal presence of a particular type triple either.

</details>

See SHACL on [subjects-of targets](https://www.w3.org/TR/shacl/#targetSubjectsOf), [class constraints](https://www.w3.org/TR/shacl/#ClassConstraintComponent), [comparisons](https://www.w3.org/TR/shacl/#LessThanOrEqualsConstraintComponent) and [validation results](https://www.w3.org/TR/shacl/#results-validation-result).

---

[← Previous · 13.2. Why did two loans turn into four?](13b-weekly.md) · [Next · 14. Inspect inferences and diagnose a conflict →](14-protege.md)
