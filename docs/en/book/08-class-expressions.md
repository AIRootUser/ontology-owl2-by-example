# 8. Combine classes and restrict properties

[简体中文](../../zh-CN/book/08-class-expressions.md) · [Learning path](../../../README.md)

You can already assert that the drill is a Tool. Now let the reasoner recognize a Stored Tool. It has to be a tool and it has to be kept at at least one site. Start by naming the two conditions and deciding how to combine them.

## And, or, and not

| Manchester expression | Set reading | What to watch for |
| --- | --- | --- |
| `Tool and (keptAt some Site)` | Intersection, both conditions | You need evidence of Tool membership as well as the restricted relation |
| `PowerTool or HandTool` | Union, membership in at least one | Both memberships would be allowed if the two classes were not disjoint |
| `Tool and (not PowerTool)` | The tools outside Power Tool | Missing power information does not put an item here |
| `{onShelf, checkedOut, underRepair}` | Enumeration of individuals | Listing the names does not establish that all three are distinct |

The corresponding RDF vocabulary uses `owl:intersectionOf`, `owl:unionOf`, `owl:complementOf`, and `owl:oneOf`. In the sample, a wrench is a Hand Tool. Hand Tool is disjoint with Power Tool and is a subclass of Tool. This is enough for Non Power Tool membership. The individual `unlocatedTool`, known only as a Tool, has no such evidence.

Suppose the enumerated Inventory State class gains an assertion that `awaitingInspection` is a member. It must denote one of the listed individuals, though the reasoner may be unable to choose which one. Make it explicitly different from all three and the assertions become inconsistent. If this should be a genuinely new state, update the enumeration or reconsider whether the list should be closed.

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

**Exercise.** Explain two meanings of “a tool with exactly one known storage site.”

**Answer.** Use `keptAt exactly 1 Site` on an appropriate simple property to say that one site exists and there can be no second site. Use SHACL count and node-kind constraints to require a named site IRI in the submission. The first condition allows an unnamed filler; the second examines the supplied graph.

[Next · Design property chains and identity rules](09-property-rules.md) · [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) · [OWL 2 Manchester Syntax](https://www.w3.org/TR/owl2-manchester-syntax/)
