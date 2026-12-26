# 8.2. Only branch sites or at least one branch site?

[简体中文](../../zh-CN/book/08b-restrictions.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

<a name="p-5-2"></a>

The coordinator says every storage location of this tool must be a branch. Does a branch actually store it? Try to satisfy the instruction in two ways.

## Two situations that obey the rule

```mermaid
flowchart LR
    r["Only branch sites"] --> a["A · No locations at all"]
    r --> b["B · Kept at East branch"]
    a --> c["No offending location"]
    b --> c
```

In A there are no locations, so none can violate the rule. In B every location qualifies. Both satisfy `only`. Adding `some` rules out A. A missing entry alone cannot tell you which situation holds.

Now reverse the question. A known East branch proves existence. Does it prove that every location is a branch? Imagine an additional site that is not a branch. Unless another axiom rules it out, the universal claim does not follow.

## Ask about the other end of an edge

| Restriction | Read it aloud | Implication |
| --- | --- | --- |
| `keptAt some Site` | At least one `keptAt` edge ends at a Site | When the restriction holds, there must be a site even if you cannot name it |
| `keptAt only BranchSite` | Every `keptAt` edge ends at a Branch Site | This can be true when there are zero such edges |
| `keptAt value eastSite` | One of the fillers is the particular individual East Site | East Site is required and further fillers are allowed |
| `nextStep Self` | The individual has a `nextStep` edge to itself | It describes the individuals with a self-link |

A universal restriction can express local closure. For a particular tool, `keptAt only {eastSite}` says that any storage site it has is East Site. Add `some` or `value` to require that it has one. Observing that the one visible site is East Site does not establish this universal statement, since there might be other sites beyond the visible fact.

Here is the Stored Tool definition in Turtle.

~~~turtle
lib:StoredTool owl:equivalentClass [
    a owl:Class ;
    owl:intersectionOf (
        lib:Tool
        [ a owl:Restriction ;
          owl:onProperty lib:keptAt ;
          owl:someValuesFrom lib:Site ]
    )
] .
~~~

The subproperty axiom gives the drill a `keptAt` relation. East Site is a Site, so the existential restriction holds. The drill is already known to be a Tool, and the equivalence classifies it as a Stored Tool. Replace equivalence with a subclass axiom from Stored Tool to the expression, and the classification no longer follows from those facts.

<a name="task-08-b"></a>

**Try it · 08-B**　The full example types `unlocatedTool` only as Tool. Can we prove that all its locations are Sites? What about BranchSites?

<details>
<summary>Show a hint</summary>

Read the range of `keptAt` in Chapter 7 and check the direction of the subclass axiom.

</details>

<details>
<summary>Check your reasoning</summary>

All locations are Sites because the range applies to every `keptAt` edge. Whether all are BranchSites is unknown. A non-branch Site is possible. Neither conclusion requires a location to exist.

</details>

### Change the premises

Download [restrictions.html](../../../examples/owl2/restrictions.html) using **Download raw file** on GitHub. Open it locally in a browser. Start with `only`, add `some`, then add zero locations. Predict each result before checking. You can also work through the cases below.

<details>
<summary>Results for the paper exercise</summary>

With `only` alone existence is unknown. Add `some` and existence follows, but no particular branch is required. Adding zero locations makes the set inconsistent. With zero locations alone, `only` follows and `some` is refuted.

</details>

## Translate a sentence into a restriction and read it back

“These tools are kept only at branches.” Underline **the starting individual**, **the property** and **the required destination type**. Append this block to `study/library.ttl`. The brackets describe a condition. `a` applies it to one tool, leaving the global range of `keptAt` alone.

~~~turtle
lib:unlocatedTool a [
    a owl:Restriction ;
    owl:onProperty lib:keptAt ;
    owl:allValuesFrom lib:BranchSite
] .
~~~

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl unlocatedTool a StoredTool
~~~

| Edit in order and repeat the command at each step | Result | Explanation |
| --- | --- | --- |
| Add only the restriction above | UNKNOWN | Both zero sites and storage at East satisfy the rule |
| Change only `allValuesFrom` to `someValuesFrom` | YES | At least one branch exists and every branch is a Site |
| Keep some and change `owl:equivalentClass` to `rdfs:subClassOf` only in the StoredTool definition | UNKNOWN | A qualifying tool can remain outside StoredTool |

Return to step two. Restore `owl:equivalentClass` and keep `someValuesFrom`. A destination must exist, but you still cannot name East. Confirm UNKNOWN with the next command and remove the appended block. “At least one location and every location a branch” needs both restrictions.

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl unlocatedTool keptAt eastSite
~~~

[Primer §5.2](https://www.w3.org/TR/owl2-primer/#Property_Restrictions) · [OWL 2 Manchester Syntax](https://www.w3.org/TR/owl2-manchester-syntax/)

---

[← Previous · 8.1. Combine classes to select tools](08-class-expressions.md) · [Next · 8.3. Does one record mean exactly one item? →](08c-cardinality.md)
