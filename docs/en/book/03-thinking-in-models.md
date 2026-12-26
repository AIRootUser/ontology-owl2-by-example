# 3. Reason by looking for counterexamples

[简体中文](../../zh-CN/book/03-thinking-in-models.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

“The graph doesn't say T-101 is at East Site.” That could mean the import omitted a value, the current search found no record, or someone has evidence that the drill is elsewhere. These possibilities matter in different ways. Learning to separate them is the largest conceptual step in this course.

<a name="p-3"></a>

## Look for a situation in which all the assumptions are true

Suppose you know that T-101 is a drill and that every drill is a power tool. Try to imagine a situation where both claims hold and T-101 is outside the class Power Tool. You cannot. The second statement places every member of Drill within Power Tool. We say that the given statements **entail** the conclusion.

An **interpretation** tells us what the individuals, classes, and properties refer to. An interpretation that satisfies every axiom is a **model** of those axioms. Entailment asks what holds in every such model.

Try the same method with “T-101 is at East Site.” For this exercise set aside the location record from Chapter 1. Imagine two distinct sites. One situation puts the drill only at East Site. Another puts it only at West Site. Both fit our two original statements, so neither the East Site claim nor its negation follows.

### Try two possible situations on the same sheet

Cover the location record from Chapter 1. Keep just the two premises above. The sketches describe two possible situations. For this comparison assume distinct sites and take each sketch to give the entire location of the drill in its own situation.

```mermaid
flowchart LR
    a["Case A · T-101"] -->|only kept at| e["East"]
    b["Case B · T-101"] -->|only kept at| w["West"]
    a -->|instance of| d["Drill"]
    b -->|instance of| d
    d -->|subclass of| p["Power tool"]
```

Consider the cases separately. Restore the East fact and case B no longer fits. East now follows. Without a limit on the number of sites, an additional site is still possible. Withholding a fact and asserting its negation rule out different situations.

| Question | Test | What happens here |
| --- | --- | --- |
| Does a claim follow? | It holds in every model of the assumptions | T-101 is a power tool |
| Does its negation follow? | The negation holds in every model | You need additional evidence to rule out East Site |
| Are both undecided? | You can find a model for each possibility | The graph leaves the location open |
| Are the assumptions inconsistent? | No model can satisfy all of them | For example, add both the East Site claim and its explicit negation |

The **open-world assumption** allows a graph to describe only part of the world. The actual drill has some state, and your graph may leave several states possible. Where you have trustworthy negative facts or know a particular part of the data is complete, you can model that information explicitly.

## When the drill moves, how do we retire an old conclusion?

On Monday we assert that the drill is at East Site. On Tuesday we add that it is at West Site. Keep both statements as current facts and the first conclusion still follows. Adding axioms preserves earlier entailments. This property is called **monotonicity**. Requiring exactly one location and stating that the sites are distinct would introduce a contradiction.

To answer “Where is it now?” the stock system can maintain a current snapshot, withdrawing the outdated location on a move. To answer historical questions as well, give each move an identity, a source, a destination, and a timestamp, then query for the time you care about. Choose according to the evidence you need to preserve.

## Something can be required to exist without a recorded value

Add “Every Stored Tool is kept at at least one Site” and “T-101 is a Stored Tool.” A site must exist in every model. Its name remains unknown. A query for an explicit site in the graph can still return no row. To enforce that a submission includes an actual site value, validate the submission graph with SHACL or with the application.

Compare two rules about a toolbox. “Everything inside is a tool” allows an empty box. “There is at least one tool inside” provides evidence of contents. Later you will write these conditions using `only` and `some`.

## Two names can refer to one item

The asset register calls a drill T-101, and a repair system calls it R-44. Names can differ while identifying one physical item. OWL does not generally assume that different names denote different things. If you assert that a drill has at most one current storage site and give two site identifiers, OWL can reconcile the two statements by identifying the sites. If those sites really are distinct, record that fact and inspect the resulting inconsistency.

## Separate two kinds of trouble

The library says that Site and Physical Tool are disjoint. A class defined as the intersection of those two classes cannot have a member. It is **unsatisfiable**, but an ontology containing this empty class can still be consistent. Adding T-101 as a member would make the whole ontology **inconsistent**, because no model could contain that member.

Consistency alone cannot tell you if you represented the domain correctly. If someone classifies a person as equipment and the axioms allow it, OWL can find an interpretation in which that is true. Use business counterexamples to challenge definitions that are consistent yet too broad.

## Work an example without syntax

A tool has at most one storage site. It is kept at East Site and also at West Site. Describe a situation that satisfies all three assertions. Then add one fact that makes this impossible.

<details>
<summary>Show a hint</summary>

Try giving one place two names. Which extra fact would rule that out?

</details>

<details>
<summary>Worked answer</summary>

Treat East Site and West Site as two identifiers for the same place. This fits the at-most-one condition. Declare the sites different and the joint assertions can no longer be satisfied. If the real tool can occupy several sites over time, review whether the axiom should instead describe its current location.

</details>

## How much evidence rules out a possibility?

S1 and S2 are tools. W1 concerns S1, each repair ticket concerns exactly one item, and S1 and S2 are explicitly distinct. Mark each claim ✓, ✗ or ? — “W1 concerns S2” and “S2 has a repair ticket.” Do they get the same mark?

<details>
<summary>Compare one specific ticket with the existence of any ticket</summary>

| Situation satisfying every premise | W1 concerns S2 | Some ticket concerns S2 |
| --- | --- | --- |
| Only W1, concerning S1 | No | No |
| Also an unsynced W2 concerning S2 | No | Yes |

The ✗ in the middle column needs a proof. If W1 also concerned S2, the upper bound would force S1 and S2 to be identical, contradicting their stated difference. The last column gets ?. Each row rules out certainty in one direction. Two examples with “no” alone could never prove “always no.”

Remove only the assertion of difference. The identifiers could now refer to one item and the middle column becomes ? too. This is the evidence we will need when counting objects in [Lesson 8.3](08c-cardinality.md).

</details>

**Keep for the next step**　Mark each claim ✓ for entailed, ✗ for a proved negative or ? when neither follows. If no situation fits, identify the conflicting premises first.

[Primer §3](https://www.w3.org/TR/owl2-primer/#Modeling_Knowledge:_Basic_Notions) · [Further reading · W3C OWL 2 Direct Semantics](https://www.w3.org/TR/owl2-direct-semantics/)

---

[← Previous · 2. Classes, individuals, properties, and axioms](02-building-blocks.md) · [Next · 4. Put the ontology in a system →](04-place-in-stack.md)
