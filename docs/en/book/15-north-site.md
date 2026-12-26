# 15. Capstone · Model and verify North Site

[简体中文](../../zh-CN/book/15-north-site.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

<a name="p-13"></a>

Build from source facts. Deliver `north.ttl`, the query, a validation shape and a table of observed results. Read the five competency questions first. Try writing just the inputs before opening the worked solution.

## Prepare your workspace

Start from the [OWL 2 DL sample](../../../examples/owl2/library.ttl). Leave West Site edits in the quick lab copy. Prepare JDK 17 and ROBOT following [Chapter 14, route B](14-protege.md#cli) and activate the [Chapter 12 Python environment](12-capstone.md). For a visual check in Protégé, open the full file directly.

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

Copy `examples/owl2/library.ttl` into a practice directory as `north.ttl`. Append the North Site facts using the table above and keep the original prefixes. To try the worked example directly, append the Turtle block under “Worked model and expected results” below. Run the following commands in the practice directory.

Check consistency and classification, then match `lib:amina lib:coversTool ?tool` with SPARQL. If the query environment does not provide entailment, query a graph containing the inferred facts. Keep the original facts so you can recompute the inferences whenever the axioms change.

Use the [same version of ROBOT](../../../examples/owl2/README.md#english) to write the inferred facts to a new file. Save the query as `north.rq` and substitute the path of your downloaded jar for `/path/to/robot.jar`.

~~~sparql
PREFIX lib: <https://example.org/ontology-course/library#>
SELECT ?tool WHERE { lib:amina lib:coversTool ?tool . }
~~~

~~~sh
java -jar /path/to/robot.jar reason --reasoner hermit --input north.ttl \
  --axiom-generators "ClassAssertion PropertyAssertion" --include-indirect true \
  --output north-inferred.ttl query --query north.rq north.csv
~~~

Expect one row in `north.csv`, `https://example.org/ontology-course/library#saw`. The same query over `north.ttl` before inference returns no matching rows.

### Verify the two classifications

Before introducing the conflict, save this as `types.rq`. Run `java -jar /path/to/robot.jar query --input north-inferred.ttl --query types.rq types.csv` against the inferred graph. Expect the two pairs below, one for the stored saw and one for the short loan.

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

An empty query alone cannot establish a negative. For question four use the [two entailment tests](../../../examples/owl2/CheckLibrary.java). From the repository root, pass the full path to `north.ttl` to the Chapter 14 `CheckLibrary.java` command and locate `Missing site leaves stored status unknown`. Return to the practice directory afterward.

## Trigger a contradiction and a validation failure separately

Append `lib:saw lib:normallyKeptAt lib:eastSite .` and rerun the `reason --reasoner hermit` command on `north.ttl`. The old output file will not update on its own. Expect the reasoner to report an inconsistent ontology. Use Chapter 9 to identify the three pieces of evidence that cause the contradiction, then remove the triple you just added.

Copy [shapes.ttl](../../../examples/tool-library/shapes.ttl) into your practice directory. Replace the first line with `@prefix lib: <https://example.org/ontology-course/library#> .` and change `sh:targetClass lib:Tool` to `sh:targetNode lib:saw` to validate just the saw. Run the following command in the quick lab's Python environment and check for `Conforms: True`.

~~~sh
pyshacl -s shapes.ttl north.ttl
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
