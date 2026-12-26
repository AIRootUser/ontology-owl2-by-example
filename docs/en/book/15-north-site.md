# 15. Capstone · Model and verify North Site

[简体中文](../../zh-CN/book/15-north-site.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

<a name="p-13"></a>

Build from source facts. Deliver `north.ttl`, the query, a validation shape and a table of observed results. Read the five competency questions first. Try writing just the inputs before opening the worked solution.

## Prepare your workspace

Start from the [OWL 2 DL sample](../../../examples/owl2/library.ttl). Leave West Site edits in the quick lab copy. Prepare JDK 17 and ROBOT following [Chapter 14, route B](14-protege.md#cli) and activate the [Chapter 12 Python environment](12-capstone.md). For a [visual check in Protégé](#gui-north), first enter the facts in step three.

```mermaid
flowchart LR
    a["amina"] -->|managesSite| n["northSite"]
    s["saw"] -->|normallyKeptAt| n
    l["loanNorth"] -->|forTool| s
    l -->|durationHours| h["6"]
    a -.->|coversTool| s
```

Enter the solid arrows. Derive the dotted one. North and East are distinct. The issuer is `north` and the saw carries asset code `T-301`.

## Write the expected answers before the axioms

| Competency question | Evidence to supply | Expected result |
| --- | --- | --- |
| Which new tool does Amina cover? | Amina manages North Site, where the saw is normally kept | Infer that Amina covers the saw |
| Is the saw a Stored Tool? | It is a Power Tool with a storage site that is a Site | Infer Stored Tool membership |
| Is the six-hour saw loan short? | Supply the loan's tool and a duration normalized to hours | Infer Short Loan membership |
| Can we say an unlocated tool is not stored? | We only know it is a Tool | Neither conclusion follows |
| Can this saw have two distinct normal storage sites? | Add two normal locations whose names are explicitly different | The extended ontology is inconsistent |

Keep derived answers out of your starting assertions. Adding “Amina covers the saw” by hand might look like success in the query, but it leaves you without evidence that the property chain works.

<details>
<summary>Show a hint</summary>

Name the branch, coordinator, saw and loan. Check the domains, subproperties and chain in the base file. Leave derived facts to the reasoner.

</details>

## Run, trace, and change the model

Open `study/north.ttl`, the separate copy prepared by `python examples/practice.py init` in [Chapter 6](06-rdf-to-owl.md#desk). Append the North Site facts using the table above and keep the original prefixes. To try the worked example directly, append the Turtle block under “Worked model and expected results” below. Run all commands below from the repository root. Your practice folder is `study/`.

Check consistency and classification, then match `lib:amina lib:coversTool ?tool` with SPARQL. If the query environment does not provide entailment, query a graph containing the inferred facts. Keep the original facts so you can recompute the inferences whenever the axioms change.

Use the [same version of ROBOT](../../../examples/owl2/README.md#english) to write the inferred facts to a new file. Place `study/robot.jar` as in [Chapter 7](07-core-owl.md#probe). Save this query as `study/north.rq`. Query the raw graph first, then export the inferred graph and results.

~~~sparql
PREFIX lib: <https://example.org/ontology-course/library#>
SELECT ?tool WHERE { lib:amina lib:coversTool ?tool . }
~~~

~~~sh
python examples/practice.py query study/north.ttl study/north.rq
java -jar study/robot.jar reason --reasoner hermit --input study/north.ttl --axiom-generators "ClassAssertion PropertyAssertion" --include-indirect true --output study/north-inferred.ttl query --query study/north.rq study/north.csv
~~~

Expect one row in `north.csv`, `https://example.org/ontology-course/library#saw`. The same query over `north.ttl` before inference returns no matching rows.

### Verify the two classifications

Before introducing the conflict, save this as `study/types.rq`. Run the first command below against the inferred graph. Expect the two pairs below, one for the stored saw and one for the short loan.

~~~sparql
PREFIX lib: <https://example.org/ontology-course/library#>
SELECT ?item ?type WHERE {
    VALUES (?item ?type) {
        (lib:saw lib:StoredTool)
        (lib:loanNorth lib:ShortLoan)
    }
    ?item a ?type .
}
~~~

~~~sh
java -jar study/robot.jar query --input study/north-inferred.ttl --query study/types.rq study/types.csv
java -cp study/robot.jar examples/Probe.java study/north.ttl unlocatedTool a StoredTool
~~~

`VALUES` supplies two candidate pairs. Only `?item a ?type` checks each one against the graph. Removing that line would return both unconditionally, even on raw data. For question four use the second command to check `unlocatedTool` in the original file directly. Expect UNKNOWN.

<a name="gui-north"></a>

### Use Protégé to trace why Amina covers the saw

Before adding a second normal site, use **File → Open…** to open **`study/north.ttl`** with your North facts appended. The ontology name is still `library`. Check the filename at the end of the title bar. The original `library.ttl` lacks the North facts, while the export `north-inferred.ttl` already contains the conclusions. Follow [Chapter 14](14-protege.md#gui) to display short names, start HermiT and check **Show Inferences**.

In **Entities → Individuals**, click `amina`. The two links at the lower right have different origins. You entered only `managesSite northSite`. The reasoner supplied `coversTool saw`. That also explains why matching the second link directly in the source returned zero rows.

![The asserted management link and inferred coversTool saw appear together for amina](../../../examples/protege/amina.png)

Click the **?** on the **coversTool saw** row. Rearrange the five lines in the explanation into a path. Start with `saw normallyKeptAt northSite`. The subproperty axiom gives you `saw keptAt northSite`. Reverse the direction with the inverse property to obtain `northSite stores saw`. Now you can follow `amina managesSite northSite` by that storage link and apply the property chain to infer `amina coversTool saw`. If both arrows point into North, check the reversal.

![The explanation lists two facts and the subproperty, inverse and property chain axioms](../../../examples/protege/chain.png)

<details>
<summary>Check the saw, loan and unknown location in the same window</summary>

Close the explanation. Select `saw` and compare the normal and general storage links on the right, then `PowerTool` and `StoredTool` on the left. Select `loanNorth` next. Look for 6 under **Data property assertions** on the loan and `ShortLoan` on that same record. The duration belongs to the loan.

![The normal storage link on the saw leads to keptAt and StoredTool](../../../examples/protege/saw.png)

![loanNorth points to the saw, lasts six hours and is inferred to be a ShortLoan](../../../examples/protege/loan.png)

Finally, select `unlocatedTool`. Only `Tool` appears. The absence of `StoredTool` from the panel cannot prove its negation. Use the probe above to confirm `UNKNOWN`. The interface helps trace the inference. Still export your CSV files as in step three.

</details>

## Trigger a contradiction and a validation failure separately

Append `lib:saw lib:normallyKeptAt lib:eastSite .` and rerun the `reason --reasoner hermit` command on `north.ttl`. The old output file will not update on its own. Expect the reasoner to report an inconsistent ontology. Use Chapter 9 to identify the three pieces of evidence that cause the contradiction, then remove the triple you just added.

Open `study/north-shapes.ttl`, the separate copy of [the quick lab shape](../../../examples/tool-library/shapes.ttl). Replace the first line with `@prefix lib: <https://example.org/ontology-course/library#> .` and change `sh:targetClass lib:Tool` to `sh:targetNode lib:saw` to validate just the saw. Run the following command in the quick lab's Python environment and check for `Conforms: True`.

~~~sh
pyshacl -s study/north-shapes.ttl study/north.ttl
~~~

In the saw record, change `lib:issuerCode "north" ;` to `lib:issuerCode "north" .` and delete the next line with the asset code. This keeps the Turtle valid. Repeat both ROBOT and pySHACL commands. Which one identifies the missing code?

<details>
<summary>Worked model and expected results</summary>

Append the source facts to your copy of the expanded ontology.

~~~turtle
lib:northSite a owl:NamedIndividual, lib:BranchSite ;
    owl:differentFrom lib:eastSite .
lib:amina a owl:NamedIndividual ;
    lib:managesSite lib:northSite .
lib:saw a owl:NamedIndividual, lib:PowerTool ;
    lib:normallyKeptAt lib:northSite ;
    lib:issuerCode "north" ;
    lib:assetCode "T-301" .
lib:loanNorth a owl:NamedIndividual ;
    lib:forTool lib:saw ;
    lib:durationHours 6 .
~~~

1. From the normal location, derive `keptAt` and its inverse, so North Site stores the saw. Follow `managesSite` and `stores` to derive `coversTool`.
2. The saw is a Tool and North Site is a Site, so the Stored Tool definition holds.
3. The domain of `forTool` classifies `loanNorth` as a Loan, and 6 fits the inclusive hour range. This gives Short Loan.
4. Add `lib:saw lib:normallyKeptAt lib:eastSite .` to introduce a contradiction. Functionality identifies the two sites while their difference assertion separates them.
5. With the conflicting location removed, deleting the asset code leaves a consistent model. The key does not require a code. A submission shape does.

</details>

## Step five · Hand it to someone else to reproduce

Restore the saw's code and semicolon. Keep one normal site. Repeat the two export commands to retain clean CSVs. The next command runs inference afresh in a temporary folder from **the facts you submitted** and executes your queries without reading old CSVs. It needs `study/north.ttl`, `study/north.rq`, `study/types.rq`, `study/north-shapes.ttl` and `study/robot.jar`. Look for `PASS North` at the end.

~~~sh
python examples/practice.py north
~~~

| Evidence to keep | Expected | First thing to check on a mismatch |
| --- | --- | --- |
| Both queries on raw facts | Both yield 0 rows | Did you write answers into the input or open an old export? |
| Queries after inference | One saw row and two classifications | Compare full IRIs along amina → northSite ← saw, then check integer hours |
| Remove management | Coverage disappears, both classifications remain | If coverage remains, does your query actually match the role? |
| Separately change 6 to 25 | Coverage remains, only StoredTool matches | Missing ShortLoan membership still cannot establish its negation |
| Missing, extra and wrongly typed code, separately | MinCount, MaxCount and Datatype on the saw's assetCode | If all pass, inspect the shape's namespace and target first |
| Add a distinct second normal site and undo | Inconsistent, then restored | Keep a separate record of the manual conflict experiment in step four |

The grader expects this assignment's names, columns and source facts. For a third branch, replace the coordinator, site, item and issuer in your questions before drawing a new expectation table. Decide whether different branches may reuse a code. Carry these decisions into the [enterprise data project](16-business.md).

**Optional environment check.** To distinguish a setup problem from an error in your submission, run `python examples/test_practice.py` from the repository root. [Seven regression tests](../../../examples/test_practice.py) rebuild sample files from book snippets in a temporary directory. They cover the first graph, ticket reassignment, the West optional column, weekly ties, rule expansion, the probe and North. Without `study/robot.jar` the two Java-dependent tests are skipped. Check for `skipped` before counting a full pass.

## Transfer the method to a different domain

Model course registration on paper. Distinguish a course, an offering in a particular term, and a registration. Decide what evidence and mechanism would answer “Who enrolled?”, “Must a submitted offering record name a teacher?”, and “Has this learner definitely not registered?” Use a counterexample such as one course taught by different teachers in two terms. Write the competency questions and expected answers first. Decide which requirements belong in OWL and which need validation or a query over operational records.

<details>
<summary>Transfer solution and assessment</summary>

Use two offerings of one course, with different teachers in spring and fall. A registration links a student to a particular offering. Identify the offering before looking up the teacher. Validate submitted teacher fields with SHACL. A claim of non-registration requires a complete roster for the term or explicit negative evidence.

- **Completed**　Keep the inputs, the one-row North query and both classification rows.
- **Explained**　Reproduce the two-site conflict and the missing-code violation separately. Explain why the reasoner catches one and the shape catches the other.
- **Transferred**　Supply a new counterexample about course registration. If you can only explain the drill, revisit the event sketch in Chapter 5.

</details>

[Primer §13](https://www.w3.org/TR/owl2-primer/#Appendix:_The_Complete_Sample_Ontology)

**Stage 3 review.** Put the [two regression notes](14b-regression.md) beside your North Site submission. Pick a failure and identify whether it changes an entailment, a query row or acceptance of the input. Choose another domain from the [source guide](field-guide.md) and repeat.

---

[← Previous · 14.2. Which answers change after an edit?](14b-regression.md) · [Final review · Test yourself](coverage.md) · [Next · Enterprise fulfillment →](16-business.md)
