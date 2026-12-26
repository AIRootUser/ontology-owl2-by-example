# 5. Design an ontology you can test

[简体中文](../../zh-CN/book/05-design-method.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

You can design a surprising amount of an ontology before you write a line of OWL. Try the process on a real request from the library coordinator: “Which tools have gone out at least twice this week, and who borrowed each one most recently?”

## Work out what a correct answer looks like

A **competency question** sets a requirement for what the model must express. Write the smallest example that lets you tell a correct answer from an incorrect one.

| Loan | Tool | Borrower | Checkout time | State |
| --- | --- | --- | --- | --- |
| L1 | T-101 | Jo | Monday, 9 a.m. | Returned |
| L2 | T-101 | Lin | Thursday, 2 p.m. | Open |
| L3 | T-102 | Jo | Tuesday, 10 a.m. | Returned |

The answer is T-101, two loans, most recently borrowed by Lin. Loans of a different drill of the same model should not count toward T-101. Count checkouts from midnight June 1, 2026 UTC up to but excluding midnight June 8. A returned item still counts once for that checkout. Keep all ties for latest. The desk supplied the Open state here. Lesson 13.2 has only a return time field, whose absence alone cannot establish that state.

## Compare two representations

Cover the diagram. Draw two borrower arrows and put both dates beside the drill. What ties Jo to Monday? Give each checkout an identifier to keep its facts together.

```mermaid
flowchart LR
    a["L1 · Monday 09:00"] -->|item| x["T-101"]
    b["L2 · Thursday 14:00"] -->|item| x
    a -->|borrower| j["Jo"]
    b -->|borrower| l["Lin"]
    x -->|model| m["D-18"]
    y["T-103"] -->|model| m
```

The sketch isolates the two loans of T-101. Following both arrows from L2 keeps who, what and when together. L3 remains in the table even though we left it out of the drawing.

You could draw an edge from T-101 to Jo labeled “was borrowed by.” It would answer who has ever borrowed that tool. If Jo borrows it twice, recording the same RDF triple twice still gives one edge. The edge cannot express the dates of two separate checkouts.

Give each loan its own identity instead. L1 can link to an item, a borrower, and a time. L2 has its own values. This lets you represent a transaction even if it involves the same tool and person as an earlier one. A stable loan number from the source system can help you assign the loan an IRI. This is a common way to model a relation with more than two participants or details.

## Choose how to implement and test each rule

| Requirement | Implementation and test |
| --- | --- |
| A loan is a kind of event | An OWL subclass axiom, with L1 as a test individual |
| An imported loan must supply a tool and checkout time | A SHACL shape, tested by removing L1's timestamp |
| Two active loans cannot reserve the same tool concurrently | A transaction constraint, tested with simultaneous requests |
| Tools checked out at least twice this week | An aggregate query within a time window, tested on the table above |
| Same model does not imply same physical tool | Distinguish T-101 from T-103 and verify that the model does not merge them |

Keep one intended entailment, one non-entailment, and one failure case for rules you care about. A counterexample explains non-entailment. Two identical-model drills can be distinct. Give each an identifier and explicitly distinguish them in a test to detect an accidental equality axiom.

## Record the domain decisions

For each term, keep a short definition, a positive example, and a near miss. For each important axiom, keep a competency question or a regression case. Before reusing vocabulary, check its meaning, domain and range, and the axioms that come into scope via imports. Version the example data, queries, shapes, and expected answers with the ontology so that a future definition change is reviewable.

## Stage 1 review

Answer these on paper before learning any RDF syntax.

1. How would you represent two drills of the same model that have each been borrowed twice?
2. A submission has no return date. Does that establish that the tool is still out? What extra information would help?
3. How would you test “every Loan involves a Tool” and “every submission must include a tool identifier”?

<details>
<summary>Show a hint</summary>

Count objects and events separately. Distinguish an empty field from a known absence, then compare requirements on reality with requirements on a submission.

</details>

<details>
<summary>Worked answers</summary>

1. Give the two physical items and their shared model separate identities. Represent all four loans, each linked to its item and dated individually. Calculate the counts with a query.
2. The date may be missing. Look for a reliable current status, a complete return log, or an explicit rule about what a missing value means in that source.
3. State and reason about the domain requirement in OWL, for example with an existential restriction. Check the actual identifier in the submitted graph with SHACL or in the application.

</details>

<a name="task-05-b"></a>

**Try it · 05-B**　A library has two copies of one edition with the same ISBN. You find a loan record for just one. Draw a model that supports returns. Is the other copy definitely available today?

<details>
<summary>Show a hint</summary>

Replace D-18 with an edition and the two drills with copies. Imagine a reservation for the second copy that has not synced.

</details>

<details>
<summary>Check your reasoning</summary>

Attach the ISBN to the edition, give each copy an identity, and link the loan to one copy. A pending reservation can make the other copy unavailable.

**Ready to continue?** Distinguish edition and copy, attach the event to the correct copy, and give a counterexample to guaranteed availability. Review Chapter 1 for identity, redraw L1 and L2 for events, or revisit the two situations in Chapter 3 for evidence.

</details>

## Close the example and hand over a design someone can disprove

Return to the repair sheet. Two more tickets arrive. W2 concerns S1 on Thursday and W3 concerns S2 on Tuesday. All three tickets opened independently this week. Monday's W1 has closed. “Which items had at least two tickets opened this week, and which ticket was latest?” Write **one question, the minimum links, one expected row and a change that should alter the answer**. Explain which missing field would make the question impossible to answer.

<details>
<summary>Test your design with three changes</summary>

Use one ticket per event. Link its identifier to the item and opening time. S1 groups W1 and W2, latest W2. S2 has only W3. Grouping by model would give M8 three tickets. Keeping only open tickets would lose W1.

1. Re-send W1. The count stays at two. Three suggests you counted import rows.
2. Change only W2's item to S2. Expect S2, two tickets, W2. If S1 still wins, check whether the link belongs to the ticket or to the model.
3. Restore the item and remove W2's time. You can no longer assign W2 to the week. Flag the gap. Import time cannot stand in for opening time.

If you drew just “tool has ticket,” follow that arrow and try to identify the timestamp that decides “latest.” Giving each event an identity keeps its people, item and time together. The [repair assessment](11b-repair.md) will read the link in the other direction, from tool to ticket.

</details>

Keep the three slips. [Lesson 13.2](13b-weekly.md) turns this question into a working report and tests it with multiple tags and tied times.

---

[← Previous · 4. Put the ontology in a system](04-place-in-stack.md) · [Next · 6. Write the meaning as RDF →](06-rdf-to-owl.md)
