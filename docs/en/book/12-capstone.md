# 12. Build and test an extension for North Site

[简体中文](../../zh-CN/book/12-capstone.md) · [Learning path](../../../README.md)

Add a new site to the tool library. The model should discover which tools its coordinator covers, classify short loans, and give the team a way to detect bad submissions. Read the expected outcomes before drafting the assertions. A worked answer is available below.

## Begin with a smaller experiment

Run the [quick lab](../../../README.md#try-the-lab). The same SPARQL query returns zero rows on the asserted graph and two after rule expansion. Then inspect the SHACL result for an item with no code. Follow the [query and validation walkthrough](13-query-validation.md) if you want to see each step.

### Warm-up · Why did the West Site wrench disappear from the results?

West Site receives a wrench. Your revised model should answer two questions. Which tools does West Site store? Which tools have records that pass the asset code requirements?

1. Copy the entire [quick lab directory](../../../examples/tool-library) and edit the copy of `data.ttl`. Add `westSite` as a Site and `wrench` as a Tool, then record where the wrench is kept and assign T-201.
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

### Switch to the North Site project

Leave your West Site changes in the copy of the quick lab. North Site uses the [expanded OWL 2 DL example](../../../examples/owl2/library.ttl). The two datasets expand `lib:` to different namespaces. Follow the [instructions](../../../examples/owl2/README.md) to run the DL profile and HermiT entailment checks. If you use the [Protégé walkthrough in Chapter 14](14-protege.md), open `library.ttl` on its own and start at the reasoner step.

## Write the expected answers before the axioms

| Competency question | Evidence to supply | Expected result |
| --- | --- | --- |
| Which new tool does Amina cover? | Amina manages North Site, where the saw is normally kept | Infer that Amina covers the saw |
| Is the saw a Stored Tool? | It is a Power Tool with a storage site that is a Site | Infer Stored Tool membership |
| Is the six-hour saw loan short? | Supply the loan's tool and a duration normalized to hours | Infer Short Loan membership |
| Can we say an unlocated tool is not stored? | We only know it is a Tool | Neither conclusion follows |
| Can this saw have two distinct normal storage sites? | Add two normal locations whose names are explicitly different | The extended ontology is inconsistent |

Keep derived answers out of your starting assertions. Adding “Amina covers the saw” by hand might look like success in the query, but it leaves you without evidence that the property chain works.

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

## Trigger a contradiction and a validation failure separately

Append `lib:saw lib:normallyKeptAt lib:eastSite .` and repeat the command above. Expect the reasoner to report an inconsistent ontology. Use Chapter 9 to identify the three pieces of evidence that cause the contradiction, then remove the triple you just added.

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

[Next · Query with SPARQL and validate with SHACL](13-query-validation.md) · [Where the W3C Primer topics are taught](coverage.md) · [Learning path](../../../README.md)
