# 8.4. How many distinct states are on the list?

[简体中文](../../zh-CN/book/08d-enumeration.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

<a name="p-5-4"></a>

A stocktake form offers three states, on the shelf, checked out, and under repair. To state the entire range of possible states, look at this fragment from the [full example](../../../examples/owl2/library.ttl).

~~~turtle
lib:InventoryState a owl:Class ;
    owl:equivalentClass [
        a owl:Class ;
        owl:oneOf ( lib:onShelf lib:checkedOut lib:underRepair )
    ] .
~~~

```mermaid
flowchart LR
    s["InventoryState"] -->|member| a["onShelf"]
    s -->|member| b["checkedOut"]
    s -->|member| c["underRepair"]
```

The arrows depict class membership. The three names together denote all inventory states. In Manchester syntax this is `{onShelf, checkedOut, underRepair}`. Three names bound the number of candidates. To guarantee three distinct individuals, add evidence such as `owl:AllDifferent`. This definition places no requirement on a tool to have a recorded state.

## A new name arrives

If `awaitingInspection` is asserted to be an InventoryState, it must co-refer with some listed individual. You may be unable to say which. To introduce a genuinely separate state, revise the enumeration. For a submission rule allowing only the three specified identifiers, consider SHACL `sh:in` over the supplied graph.

<a name="task-08-d"></a>

**Try it · 08-D**　Awaiting inspection differs from onShelf and checkedOut. What follows? Now make it different from underRepair too.

<details>
<summary>Show a hint</summary>

Cross out each excluded candidate.

</details>

<details>
<summary>Check your reasoning</summary>

It must denote underRepair. The last exclusion leaves no possible member, contradicting its type. The four lessons cover combining sets, inspecting edge targets, counting distinct objects and listing every candidate.

</details>

## Eliminate candidates one line at a time

Append **one line at a time** to `study/library.ttl`. Save and run the same command after each line.

~~~turtle
lib:awaitingInspection a owl:NamedIndividual, lib:InventoryState .
lib:awaitingInspection owl:differentFrom lib:onShelf, lib:checkedOut .
lib:awaitingInspection owl:differentFrom lib:underRepair .
~~~

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl awaitingInspection same underRepair
~~~

Expect UNKNOWN, YES, INCONSISTENT in that order. An immediate failure can mean you pasted all three lines. If the second answer stays unknown, check that you asserted `differentFrom` instead of just giving the state a new name. Undo the three lines. To introduce a genuinely distinct fourth state, edit the original list and update `AllDifferent`. Appending a longer equivalent enumeration would keep both definitions active, leaving the old three-candidate limit in force.

[Primer §5.4](https://www.w3.org/TR/owl2-primer/#Enumeration_of_Individuals)

---

[← Previous · 8.3. Does one record mean exactly one item?](08c-cardinality.md) · [Next · 9. Design property chains and identity rules →](09-property-rules.md)
