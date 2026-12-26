# 14. Inspect inferences and diagnose a conflict

[简体中文](../../zh-CN/book/14-protege.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

## Two ways to inspect a result

Use route A for a graphical walkthrough, or go straight to [route B](#cli) for the command line. The datasets are separate. Both demonstrate classification and inconsistency. The lower path shows the conflict in route A.

```mermaid
flowchart LR
    d["Drill is a tool"] --> a["Both conditions"]
    s["Kept at some site"] --> a
    a --> i["StoredTool"]
    b["Use drill as location"] --> c["Range implies Site"]
    d --> e["Disjointness conflict"]
    c --> e
```

## Route A · Open the small lab in Protégé

1. Download [Protégé Desktop](https://github.com/protegeproject/protege/releases) for your operating system.
2. In a text editor, copy [ontology.ttl](../../../examples/tool-library/ontology.ttl) to a temporary file named `tool-library.ttl`. Append the contents of [data.ttl](../../../examples/tool-library/data.ttl). The repeated prefixes have the same values.
3. Open the combined file in Protégé using **File → Open**. In the **Classes** view, inspect Tool, Power Tool, and Stored Tool. Look at the equivalent class expression for Stored Tool.
4. Choose **HermiT** in the **Reasoner** menu if it is available, then start the reasoner. If your distribution lacks it, use an OWL 2 DL reasoner that supports the constructs in this model. Menu labels can vary by release.
5. Inspect the inferred types of the drill in the individual view. An alternative is to enter `StoredTool` in **DL Query** and request instances. Enable the DL Query tab from the Window menu if needed. Use the entity name shown in the editor if your rendering settings display a label instead of the IRI fragment.

Expect the drill and ladder to appear as instances of Stored Tool. Power Tool is a subclass of Tool. Power Tool itself need not be a subclass of Stored Tool, since there is no axiom saying every power tool has a site.

**Exercise.** In your temporary file, add `lib:ladder lib:keptAt lib:drill .` and reopen it. Start the reasoner and check consistency. Then delete the added triple.

<details>
<summary>Show a hint</summary>

Follow the new edge to its object and check the range of `keptAt`.

</details>

<details>
<summary>Check your reasoning</summary>

The added relation forces the drill to be a Site while it is already a Tool. The disjointness axiom makes the ontology inconsistent.

</details>

<a name="cli"></a>

## Route B · Inspect the full sample on the command line

Use the [setup and commands](../../../examples/owl2/README.md#english) to prepare JDK 17 and ROBOT, then run `CheckLibrary.java`. The program checks the DL profile and uses a separate in-memory copy for the conflict. Locate `Classified by a definition` and `Two known distinct sites`.

### Isolate the evidence for a conflict

Use [Chapter 7's JDK and jar](07-core-owl.md#probe). The first line reads the repository original. The second reads your copy. The first line ends with PASS when the in-memory counterexample succeeds. On a clean copy the second line gives YES.

~~~sh
java -cp study/robot.jar examples/owl2/CheckLibrary.java examples/owl2/library.ttl
java -cp study/robot.jar examples/Probe.java study/library.ttl drill a StoredTool
~~~

1. Append `lib:drill lib:normallyKeptAt lib:westSite .` to `study/library.ttl` and repeat only the second command. Expect INCONSISTENT. Set aside previous type results.
2. Keep the new statement and replace only its `normallyKeptAt` with the superproperty `keptAt`. Rerun for YES. The general storage relation permits multiple sites. Only the normal storage relation has the upper bound. Both sites remain, while the meaning of the link changes.
3. Remove the added line and run the second command again. Record the two normal-site facts, functionality and evidence that the sites cannot coincide. Chapter 9 showed a second proof of difference through adjacency.

Use the same method for route A. Reopen the restored temporary file and start the reasoner, then reintroduce only the offending edge. If nothing changes, verify the edited file is open, the reasoner has recomputed and you are looking at inferred types separately from asserted types.

<a name="task-14-b"></a>

**Try it · 14-B**　Why does a second normal site cause a conflict? Would functionality and the two links alone conflict without explicit difference?

<details>
<summary>Show a hint</summary>

Functionality counts distinct objects.

</details>

<details>
<summary>Check your reasoning</summary>

Functionality identifies the two locations, while the sample declares them different. With just functionality and the two edges, both names can denote one place. Route A conflicts through disjoint classes, so the two repairs differ.

</details>

[Gene Ontology Protégé tutorial](https://github.com/geneontology/protege-tutorial)

---

[← Previous · 13.3. How did a broken record pass validation?](13c-contract.md) · [Next · 14.2. Which answers change after an edit? →](14b-regression.md)
