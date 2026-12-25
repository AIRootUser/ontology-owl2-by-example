# 5. Design an ontology you can test

[简体中文](../../zh-CN/book/05-design-method.md) · [Learning path](../../../README.md)

You can design a surprising amount of an ontology before you write a line of OWL. Try the process on a real request from the library coordinator: “Which tools have gone out at least twice this week, and who borrowed each one most recently?”

## Work out what a correct answer looks like

A **competency question** sets a requirement for what the model must express. Write the smallest example that lets you tell a correct answer from an incorrect one.

| Loan | Tool | Borrower | Checkout time | State |
| --- | --- | --- | --- | --- |
| L1 | T-101 | Jo | Monday, 9 a.m. | Returned |
| L2 | T-101 | Lin | Thursday, 2 p.m. | Open |
| L3 | T-102 | Jo | Tuesday, 10 a.m. | Returned |

The answer is T-101, two loans, most recently borrowed by Lin. Loans of a different drill of the same model should not count toward T-101. If two people borrow at the same time, define a tie rule or return both. Agree on the time zone, weekly boundary, and states that count before implementing the query.

## Compare two representations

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
<summary>Worked answers</summary>

1. Give the two physical items and their shared model separate identities. Represent all four loans, each linked to its item and dated individually. Calculate the counts with a query.
2. The date may be missing. Look for a reliable current status, a complete return log, or an explicit rule about what a missing value means in that source.
3. State and reason about the domain requirement in OWL, for example with an existential restriction. Check the actual identifier in the submitted graph with SHACL or in the application.

</details>

[Start Stage 2 · Write the meaning as RDF](06-rdf-to-owl.md) · [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/)
