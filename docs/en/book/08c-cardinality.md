# 8.3. Does one record mean exactly one item?

[简体中文](../../zh-CN/book/08c-cardinality.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

<a name="p-5-3"></a>

Loan 17 lists a drill. Can you promise that the loan contains just one tool? Try adding a different ladder to the same loan. If all the premises still hold, your promise needs more evidence.

```mermaid
flowchart LR
    a["Exactly one"] --> b["At least one"]
    a --> c["At most one"]
    b --> d["One tool link is evidence"]
    c --> e["Rule out a distinct second tool"]
```

## Count distinct items, and say which kind counts

The property `forTool` links a loan to a tool.

| Expression | Constraint |
| --- | --- |
| `forTool min 2 Tool` | At least two distinct fillers that are Tools |
| `forTool max 1 Tool` | At most one filler that is a Tool |
| `forTool exactly 1 Tool` | At least one and at most one filler of class Tool |
| `forTool exactly 1` | Exactly one filler regardless of its type |

The first three are **qualified cardinality** expressions. The last uses no specific filler class. The sample gives `forTool` a global Tool range, so all its fillers count as Tools. With a generic property such as “relates to asset,” an exact count of one Tool can permit a manual and a charger as other fillers if they are outside Tool.

Two kinds of evidence are easy to overread:

1. One visible edge establishes at least one filler. It provides no upper bound by itself.
2. Two names do not establish two distinct fillers. Look for a difference assertion or for other axioms that prevent the objects from being the same.

The [complete sample](../../../examples/owl2/library.ttl) types `futureLoan` as a Single Tool Loan. It must have a tool even though the file gives no filler name. The explicit drill edge for `loan17` does not identify loan 17 as a Single Tool Loan. Its negative assertion rules out the wrench, and other tools may still be possible.

<a name="task-08-c"></a>

**Try it · 08-C**　“A tool has exactly one known site.” Express a logical requirement and a submission requirement. What happens with two different IRIs?

<details>
<summary>Show a hint</summary>

Distinguish two RDF nodes from two individuals proved distinct.

</details>

<details>
<summary>Check your reasoning</summary>

On a simple property use `keptAt exactly 1 Site`. A site must exist even if unnamed. Two site fillers must co-refer under this upper bound. Requiring them to differ produces a contradiction. For submissions use SHACL `sh:minCount 1`, `sh:maxCount 1`, `sh:nodeKind sh:IRI` and `sh:class lib:Site`. In the original graph before any node merging, two distinct IRIs violate the count.

</details>

## Supply half of a proof

Ask both questions in a clean copy. The first lacks an upper bound. The second lacks a name. Both answers are UNKNOWN.

~~~sh
java -cp study/robot.jar examples/Probe.java study/library.ttl loan17 a SingleToolLoan
java -cp study/robot.jar examples/Probe.java study/library.ttl futureLoan forTool wrench
~~~

Give `loan17` just an upper bound. The third line selects Tool fillers for counting, hence `maxQualifiedCardinality`. Append the block to `study/library.ttl` and ask the first question again. Which old fact supplied the lower bound?

~~~turtle
lib:loan17 a [ a owl:Restriction ;
    owl:onProperty lib:forTool ;
    owl:onClass lib:Tool ;
    owl:maxQualifiedCardinality "1"^^xsd:nonNegativeInteger ] .
~~~

The existing `forTool drill` supplies at least one. Add at most one and the result becomes YES. Remove that block. Test the upper bound from another angle by adding `lib:futureLoan lib:forTool lib:drill, lib:wrench .`. Repeat the second question for INCONSISTENT. The wrench and drill are explicitly different. Try `drill` and `drillFromRepair` instead. The names can coincide. The second answer becomes NO because the only place is taken by a drill known to differ from the wrench. Remove the test line.

[Primer §5.3](https://www.w3.org/TR/owl2-primer/#Property_Cardinality_Restrictions)

---

[← Previous · 8.2. Only branch sites or at least one branch site?](08b-restrictions.md) · [Next · 8.4. How many distinct states are on the list? →](08d-enumeration.md)
