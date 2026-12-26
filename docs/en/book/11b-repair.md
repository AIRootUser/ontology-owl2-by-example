# Stage 2 assessment · Repair an ontology

[简体中文](../../zh-CN/book/11b-repair.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Source guide](field-guide.md)

The library wants to register mobile workbenches and list tools with service tickets. The file opens and the reasoner says it is consistent. Adding the first bench makes it inconsistent. Meanwhile a drill with a ticket never appears on the list.

**Assignment.** Open `study/repair.ttl`, the [starter](../../../examples/model-clinic/starter.ttl) copied in [Chapter 6](06-rdf-to-owl.md#desk). Preserve the items, ticket and decision that tools and sites are disjoint. Repair the two modeling mistakes with general axioms. You can start on paper.

## Agree on seven acceptance tests

| ID | Required behavior |
| --- | --- |
| A | Tools and sites remain disjoint |
| B | It is possible for a mobile bench to exist |
| C | Every mobile bench is a tool located at some site |
| D | Every ticketed tool is a tool with at least one ticket |
| E | Anything meeting both conditions qualifies as a ticketed tool |
| F | The given drill qualifies |
| G | The saw is a tool. Whether it has a ticket stays open |

Draw a membership arrow and a relationship arrow. Then draw the directions of D and E separately. Predict the failures before running the checker. Prepare JDK 17 and `study/robot.jar` in [Chapter 7](07-core-owl.md#probe) and run from the repository root.

~~~sh
java -cp study/robot.jar examples/model-clinic/CheckRepair.java study/repair.ttl
~~~

Expect **B, C, E and F** to fail on the starter, with a nonzero exit code. After your repair, run the same command. The overall check and A through G should pass.

```mermaid
flowchart TD
    a["Parses and passes DL profile"] --> b{"Does a model exist?"}
    b -->|No| c["Isolate conflicting facts first"]
    b -->|Yes| d{"Could a bench exist?"}
    d -->|No| e["Inspect disjoint parents"]
    d -->|Yes| f["Test both directions of the definition"]
    f --> g["Compare drill and saw"]
```

<a name="gui-repair"></a>

## Distinguish an impossible class from an inconsistent ontology in Protégé

1. Follow the [desktop setup](14-protege.md#open) and use **File → Open…** to open the untouched `study/repair.ttl`. The screenshot uses the identical `starter.ttl`. Check for `clinic` at the top, [start HermiT](14-protege.md#reasoner) and check **Show Inferences**.
2. Open **Entities → Classes**. Just below **Class hierarchy** on the left, use the dropdown on the right edge to switch **Asserted** to **Inferred**. Expand `owl:Thing → owl:Nothing` and click `MobileBench`. If you see only `owl:Thing`, click the triangle to its left.
3. Compare the two sections at the lower right. **SubClass Of** lists two parents. **Equivalent To** adds an inferred `owl:Nothing`. The parents tell you what registering a bench would require. The inferred row shows that no bench could meet both requirements. The status still says **Reasoner active** because no fact requires a bench to exist yet.

![MobileBench under owl:Nothing in the inferred tree, with Site and Tool as its two parents](../../../examples/protege/bench.png)

In **Entities → Individuals → drill**, record the **Types** and check for `hasTicket job7` on the right. For each repair below, save the copy in your text editor and reopen it with **File → Open…**. If prompted to reuse the current window, choose **No**. Start HermiT in the new window to get fresh results.

## Replace one block per round and keep the failures

Find the entire block from `:MobileBench a owl:Class` to its final period. In round one **replace the old block** with the repair below. Appending the correction would leave the wrong parent in force. In round two change only one predicate under `:TicketedTool`. Save and rerun the command after each edit. Record the letters on lines beginning with `FAIL`.

| Version | Failures | First question to check |
| --- | --- | --- |
| Starter | B C E F | Can a bench exist? |
| Replace the wrong parent | E F | Do the criteria trigger classification? |
| Fix the definition direction | None | Does G still protect the saw's unknown status? |

The first two runs end with `AssertionError: Review` as assessment feedback. If no letters print, look for a Turtle parse error, wrong prefix or inconsistent model. This file uses `:` and `clinic#`. Pasting the library's `lib:` would mix vocabularies.

## Round one · Why does the first bench break a consistent model?

The starter makes MobileBench a subclass of both Tool and Site. Draw an interpretation that satisfies the axioms. Put the drill and saw inside the tool circle, keep the site circle separate and leave the set of benches empty. Every axiom can hold. Consistency requires at least one such interpretation.

Now require a bench b. It must belong to two disjoint circles. No such placement exists. The class is **unsatisfiable**. This also exposes a misleading test. A statement about every member having a location holds vacuously when membership is impossible. The checker requires B before it lets C pass.

<details>
<summary>First hint and repair</summary>

The location is another object reached by a relationship. Keep the tool superclass and move the site to the filler of an existential restriction.

~~~turtle
:MobileBench a owl:Class ;
    rdfs:subClassOf :Tool,
        [ a owl:Restriction ; owl:onProperty :locatedAt ; owl:someValuesFrom :Site ] .
~~~

Only E and F should still fail. The required site can remain unnamed. A submission rule requiring a recorded site ID belongs in data validation.

</details>

## Round two · Why did the condition fail to classify the drill?

Call the set of ticketed tools T and the set of tools with a ticket C. The original axiom only gives T ⊆ C. Let T be empty and put the drill in C. This satisfies the inclusion while leaving the drill outside T. One countermodel defeats the proposed inference.

<details>
<summary>Second hint, reference model and a shortcut to try</summary>

The business definition promises both directions. Change `rdfs:subClassOf` on TicketedTool to `owl:equivalentClass` and keep the entire intersection. Two opposite subclass axioms work too. Compare the [reference solution](../../../examples/model-clinic/solution.ttl) and [checker](../../../examples/model-clinic/CheckRepair.java).

Try adding a TicketedTool assertion just for the drill. F passes while E still fails. Another qualifying tool could still fall outside the class. For the saw, one possible world has an unrecorded ticket and another has none. G checks that neither membership nor its complement follows.

</details>

<details>
<summary>Compare the same individual after each edit</summary>

After the first repair, `MobileBench` should be back under `Tool` in the inferred tree. The drill still lacks `TicketedTool`. After the second, click `drill` again. This screenshot uses the reference file `solution.ttl`. The original `Tool` and `hasTicket job7` remain, and HermiT infers `TicketedTool`. If you entered it yourself, revisit E. Select `saw` next. Its panel omits that type. Use G to test whether both the claim and its negation remain unproved.

![The repaired drill still has hasTicket job7 and the pale yellow TicketedTool row is inferred](../../../examples/protege/ticket.png)

</details>

## Before handing in your work, predict one more failure

Add `:b a owl:NamedIndividual, :MobileBench .` to a fresh starter copy. Add the same line to a copy of your solution. Which loses consistency? Which requires a location without supplying its name?

<details>
<summary>Check your explanation and decide whether to continue</summary>

In the original, b belongs to disjoint classes and the checker stops before A. The repaired model permits an unnamed site and stays consistent. Hand in the model, failed IDs after each round and two counterexamples. Revisit [Chapter 3](03-thinking-in-models.md) for empty classes or [Lesson 8.2](08b-restrictions.md) for the direction of a restriction. Continue to [Chapter 12](12-capstone.md) to find out how an inference becomes queryable.

</details>

Compare the [OWL 2 inference problems](https://www.w3.org/TR/owl2-direct-semantics/#Inference_Problems) and [a disjointness exercise in another domain](field-guide.md#repair).

---

[← Previous · 11. Choose semantics, profiles, and tools](11-semantics-tools.md) · [Next · 12. Read three kinds of lab results →](12-capstone.md)
