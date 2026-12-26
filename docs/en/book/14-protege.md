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

<a name="gui"></a>

## Route A · Find out why the drill made the list in Protégé

A librarian asks, “We registered the drill as a power tool. How did it get onto the list of stored tools?” First inspect the original record. Then ask the reasoner for the list and the evidence behind it. Finally, enter one bad fact and see if removing just that fact restores the results. You can do the entire exercise in the desktop app without Python or ROBOT.

[Open the file](#open) · [Read the definition and facts](#entities) · [Start the reasoner](#reasoner) · [Query instances](#query) · [Cause and repair a conflict](#conflict)

<a name="open"></a>

### 1. Open the right file and check what loaded

1. Expand **Assets** on the [Protégé Desktop 5.6.9 release page](https://github.com/protegeproject/protege-distribution/releases/tag/protege-5.6.9). Pick the archive ending in `-mac.zip`, `-win.zip` or `-linux.tar.gz` for your system. Extract the entire archive and launch Protégé from it. Skip the `.asc` signatures and Source code. If **Automatic Update** appears on first launch, you can choose **Not now**.
2. Save [tool-library.ttl](../../../examples/protege/tool-library.ttl) in your practice folder. Copy `examples/protege/tool-library.ttl` from a local checkout or use **Download raw file** on the GitHub file page to avoid saving HTML. This file already combines the quick lab's [model](../../../examples/tool-library/ontology.ttl) and [facts](../../../examples/tool-library/data.ttl). You need only this one file.
3. Choose **File → Open…** and select your copy. If asked **Open in current window**, choose **No** for a separate window. Check the filename in the title bar and click **Active ontology**. In **Ontology metrics** on the right, look for **4 classes, 2 object properties, 1 data property and 3 individuals**. If you see `untitled-ontology` or all zeros, switch to the window for the file. Classes but no individuals? Check whether you opened only `ontology.ttl`.

![Active ontology with four classes, two object properties, one data property and three individuals on the right](../../../examples/protege/active.png)

The screenshots show Protégé Desktop 5.6.9 on Linux, using the platform-independent distribution, Java 17 and HermiT 1.4.3.456. The practice folder here is `/work`. On macOS, look for the menus at the top of the screen. The **33** in the screenshot counts OWL axioms. An RDF tool reads **45** triples from the same file because encoding an axiom such as an intersection can take several triples.

<a name="entities"></a>

### 2. Compare a definition with an inventory record

Choose **View → Render by entity IRI short name (Id)** so that the browser and the queries below use `StoredTool`. The labels `Stored tool` and `已存放工具` can refer to that same class. Changing the display leaves its IRI intact.

Click **Entities → Classes**. Leave **Class hierarchy** on **Asserted**. Use the little triangles to expand `owl:Thing → Tool`, then click the name `StoredTool`. If the right pane says **Nothing Selected**, you expanded the tree but still need to select a class. Look under **Description → Equivalent To** at the lower right. The **Annotations** pane above it contains labels and other notes.

![StoredTool selected under Tool with the intersection and existential restriction under Equivalent To](../../../examples/protege/definition.png)

Read `Tool and (keptAt some Site)` as two questions. Is this a tool? Can we establish that a `keptAt` link goes from it to at least one site? `and` requires both conditions. `some` allows more than one site. **Equivalent To** works in both directions. Every member must meet the conditions, and anything that meets them qualifies for the list. Putting the expression only under **SubClass Of** would give us just the first direction.

Still within **Entities**, switch to **Individuals** and click `drill` on the left. The separate **Individuals by class** tab at the top offers another layout. Leave the reasoner off for now.

![The original drill record has only PowerTool under Types, with its site and asset code on the right](../../../examples/protege/before.png)

| Where to look | What the file says | What you can use it for |
| --- | --- | --- |
| Description → Types | `PowerTool` | The class tree places power tools under `Tool` |
| Property assertions → Object property assertions | `keptAt eastSite` | Select `eastSite` on the left to see its type, `Site` |
| Data property assertions | `assetCode "T-101"` | The code is a string. It cannot serve as a location |

Now inspect `ladder`. It has the explicit type `Tool` and also points to `eastSite`. Predict which items qualify, then return to `drill`. Neither record explicitly lists `StoredTool`.

<details>
<summary>My tabs or names look different. How do I get this layout?</summary>

Under **Window → Tabs**, check any missing tabs among **Active ontology**, **Entities** and **DL Query**. Clicking a checked item hides it. You can open **Classes** separately, though this walkthrough uses the subtab inside **Entities**.

![Window → Tabs lists both Entities and DL Query](../../../examples/protege/tabs.png)

If a label containing a space turns the query box red, use the first entry under **View** and type the short name again. Case matters.

![The first View item renders entities by IRI short name](../../../examples/protege/render.png)

</details>

<a name="reasoner"></a>

### 3. Open the Reasoner menu twice and ask for evidence

1. Choose **Reasoner → HermiT 1.4.3.456**. The menu closes. If `None` was selected, the status bar now prompts you to start the reasoner.
2. Open **Reasoner** again. The dot in the screenshot shows which engine is selected. Click **Start reasoner** at the top, wait for **Reasoner active** at the bottom and check **Show Inferences** at the lower right. Check the status separately in each new window.

![HermiT has a dot beside it and Start reasoner is available, with a prompt at the bottom](../../../examples/protege/hermit.png)

Return to **Types** for `drill`. Compare it with the previous screenshot. A pale yellow `StoredTool` row has appeared below `PowerTool`. This panel shows direct types, so the broader type `Tool` has no separate row. The inferred result has not been written back to the source file.

![After reasoning, StoredTool appears under Types and the status reads Reasoner active](../../../examples/protege/after.png)

Click the **?** at the right end of the **StoredTool row**. Each **Explanation** gives a set of premises sufficient for the conclusion. Pick one and read it through. The order may vary.

![Two justifications for the classification, one using the explicit site type and one using the range of keptAt](../../../examples/protege/proof.png)

Find the group containing `keptAt Domain Tool` and `keptAt Range Site`. Start with the single edge `drill keptAt eastSite`. The domain makes the source a tool and the range makes the target a site. Apply the equivalent class definition and the drill qualifies as a `StoredTool`. This is why one proof can omit `PowerTool` entirely. **Removing one proof's premise may leave another proof intact.** Click **OK** to return.

<a name="query"></a>

### 4. Why does the query return owl:Nothing in red?

Open **DL Query** at the top. In the large **Query (class expression)** box at the upper right, enter `StoredTool`. Write a class expression here, omitting `lib:` and the final period. Under **Query for** on the right, select only **Subclasses**, leave **Display owl:Nothing** checked and click **Execute**. The neighboring **Add to ontology** button edits the ontology. Leave it alone for this exercise.

![Subclasses returns only owl:Nothing while Instances is unchecked](../../../examples/protege/subclasses.png)

You asked which classes must be contained in the class of stored tools. The empty class `owl:Nothing` is a subclass of every class. Why is `PowerTool` missing? Imagine a newly purchased power tool that really has no storage site yet. The model permits that situation. Knowing that this particular drill qualifies gives no guarantee about all power tools.

**Keep the query unchanged.** Uncheck **Subclasses**, check **Instances**, clear **Name contains** and click **Execute** again. Look for **Instances (2 of 2)** with `drill` and `ladder`. This time you asked which named individuals meet the conditions.

![The same StoredTool query with Instances selected returns drill and ladder](../../../examples/protege/instances.png)

Try two more queries. Replace the entire input each time and click **Execute**.

| Input | Expected instances | What the comparison tells you |
| --- | --- | --- |
| `Tool and (keptAt some Site)` | `drill`, `ladder` | Expanding the equivalent definition preserves the list |
| `PowerTool` | Only `drill` | We lack evidence to classify the ladder as a power tool. Its absence also leaves the opposite claim unproved |

> A red border and a disabled button can leave **the previous results** on screen. Check short names, case, parentheses and whether there is exactly one expression in the box. If the menu shows **None**, [start the reasoner](#reasoner). A different count from Chapter 11 is a cue to check the title bar. The full `library.ttl` uses a different dataset.

<a name="conflict"></a>

### 5. Enter one bad link. Which individual becomes both a tool and a site?

Keep the original intact and work on the practice copy without saving. Return to **Entities → Individuals** and select `ladder`. Keep its existing `keptAt eastSite`. Click the **+** beside **Object property assertions** at the lower right. The dialog title gives the subject, `ladder`. Enter `keptAt` on the left and `drill` on the right, then click **OK**. Avoid the buttons for **Types**, **Data property assertions** and the **Negative** sections.

![The ladder object property dialog with keptAt in the left field and drill in the right](../../../examples/protege/edit.png)

The ladder now has two links. **Reasoner state out of sync with active ontology** at the bottom warns that the previous results are stale. Choose **Reasoner → Synchronize reasoner**. If you edited the file outside Protégé, reopen the disk version first and start the reasoner. Synchronizing only processes what the window has already loaded.

![The new keptAt drill assertion alongside the original, with Synchronize reasoner available](../../../examples/protege/sync.png)

**Help for inconsistent ontologies** is the expected result. Set the query results aside and click **Explain**. If you dismissed the dialog, use **Reasoner → Explain inconsistent ontology**.

![The inconsistency dialog offers Explain and Cancel](../../../examples/protege/warning.png)

**Predict first.** Does the conflict come from having two destinations, or from the identity of one destination?

<details>
<summary>Reconstruct the conflict from the lines in Explain</summary>

![Several justifications share ladder keptAt drill, keptAt Range Site and the disjointness of Site and Tool](../../../examples/protege/conflict.png)

1. In `ladder keptAt drill`, the drill is the target. `keptAt Range Site` makes it a `Site`.
2. In the original `drill keptAt eastSite`, the drill is the source. `keptAt Domain Tool` makes it a `Tool`. Another justification reaches the same conclusion through the asset code and its domain.
3. `Site DisjointWith Tool` forbids any one object from belonging to both classes. This model allows multiple `keptAt` values. Even removing the ladder's `keptAt eastSite` leaves all the premises above intact.

Each group points to the new link. Check the inventory record. Someone entered equipment as a location. Keep the disjointness rule and fix the entry. See [OWL 2 Direct Semantics, Tables 4–6](https://www.w3.org/TR/owl2-direct-semantics/) for the underlying rules.

</details>

### 6. Restore the record and test again

Close the explanation. If the new link was your only edit, click **Edit → Undo** once. Check that `ladder` has only `keptAt eastSite` left, then run **Reasoner → Synchronize reasoner** again. Look for **Reasoner active** and the return of `StoredTool` on the ladder. Finally, go back to **DL Query**, enter `StoredTool`, select **Instances** and click **Execute**. Check that both tools are back.

![After Undo and synchronization the ladder points only to eastSite and its StoredTool type is back](../../../examples/protege/fixed.png)

**Want to restart halfway through?** [conflict.ttl](../../../examples/protege/conflict.ttl) contains the bad link. Open it separately and start HermiT to reproduce the warning. It shares an ontology IRI with the clean file, so check the filename in the title bar. The error is already on disk in this snapshot. **Undo** cannot remove it. Reopen the clean `tool-library.ttl` to reset.

Use the same controls to investigate [why a bench can have no instances](11b-repair.md#gui-repair) or [how the North coordinator comes to cover a saw](15-north-site.md#gui-north).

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
