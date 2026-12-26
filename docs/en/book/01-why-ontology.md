# 1. What problem does an ontology solve?

[简体中文](../../zh-CN/book/01-why-ontology.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

<a name="p-1-1"></a>

## Start a sketch you can revise

Divide a page into three columns for objects and relationships, known facts, and missing evidence. Keep it through Chapter 5. First ask **if two drills share a model and only one goes out today, which one should come back?** Leave the classifications for later.

At a community tool library, members check out drills, ladders, and wrenches much as they would borrow books. One morning a patron asks, “Which power tools are kept at East Site, and which ones can I borrow today?” The librarian checks the asset register, the repair log, and the catalog. Three records turn up.

| Source | What the row describes | Category in that system | Location in that system |
| --- | --- | --- | --- |
| East Site asset register | Physical item T-101, a drill | Workshop equipment | Storage site East |
| Repair system | Physical item T-101, a cordless drill | Electrical | Repair site West |
| Borrowing catalog | Product model D-18, a cordless drill | Drilling equipment | Service desk East |

Do the two T-101 rows refer to the same item? How does a product model relate to a physical drill? What does “location” mean in each table? A name-based join could turn a product model into an item you can borrow, or send a patron to the repair shop to collect a drill.

## Decide what the records are about

A physical tool, a product model, and a library site deserve separate identities. Two drills can be the same model and still have different borrowing histories. An availability check is about a particular physical tool at a particular time.

Suppose the librarian checks the manufacturer's serial number and confirms that the two T-101 records describe the same drill. Its nameplate also confirms that it is a D-18. Put the records on one page. Each box stands for a thing or an event, and each arrow tells us how the two ends are related.

```mermaid
flowchart LR
    tool["Item T-101"] -->|has model| model["Model D-18"]
    other["Another item T-103"] -->|has model| model
    tool -->|normally kept at| east["East Site"]
    repair["December 3 repair"] -->|involved| tool
    repair -->|sent to| west["West Site"]
```

Follow the arrow from T-103 to its model. Can you tell where T-103 is normally kept? Try putting it at West Site. Every arrow in the picture still holds, so we need separate evidence of this drill's storage site.

| Relation | How to read it | Example |
| --- | --- | --- |
| has model | A physical item has a product model | T-101 has model D-18 |
| kept at | A physical item is normally stored at a site | T-101 is kept at East Site |
| sent for repair | A repair event sends an item to a site | The December 3 repair took T-101 to West Site |

A drill can be normally kept at East Site and sent to West Site for repair. Two source columns both named `location` can legitimately map to different relations. Check what each system records before choosing a mapping.

<a name="p-2"></a>

## Write down the facts that people used to supply from memory

Imagine the library says that every drill is a power tool and every power tool is a tool. Add the fact that T-101 is a drill. Now any application that interprets those statements can conclude that T-101 is a tool, including an application that has never heard the library's local term for drills.

The library can also state that “kept at” and “stores” are two directions of the same relation. Recording “T-101 is kept at East Site” gives us “East Site stores T-101.” The asset system can record one direction while the search box answers questions in either direction.

We can now define an **ontology**. It describes the kinds of things in a domain, their relationships, and the conditions they must satisfy using a shared vocabulary and precise statements. “Every drill is a power tool” gives the word “drill” a meaning we can reason with. The statement also applies to a drill that arrives tomorrow.

**OWL 2 is a language for expressing that knowledge.** You write down what the library means by its terms. A program called a **reasoner** checks whether the statements can hold together and works out what follows. To see how that helps the librarian, break the first question into two tests.

1. T-101 is a drill. Every drill is a power tool. T-101 therefore meets the power tool requirement.
2. T-101 is normally kept at East Site. A search for items normally stored there can find it.

The same item passes both tests. If the first fact described T-101 and the second described T-103, a shared model number would give us too little evidence to put either drill in the results.

## Draw a line around “available to borrow”

The ontology can help find power tools kept at East Site. Availability at 2 p.m. today also depends on current stock, open loans, reservations, and opening hours. Suppose you see no loan for T-101. There might be no active loan, or the loan feed might be behind. The graph as given fits both accounts.

Break the request into pieces. Use the ontology to identify candidate items. Use the operational system to check availability at the time in question. Check a new submission separately if its asset code must be present. Later chapters show how inference, querying, and validation contribute to those steps.

## Try it yourself

Two drills share a manual. A teammate suggests creating just one “D-18 drill” object. Write one business request that would expose the flaw and identify the objects you would give separate identifiers.

<details>
<summary>Show a hint</summary>

Give the two drills different states. Could a repair record identify just one of them if it only carried the model?

</details>

<details>
<summary>Worked answer</summary>

“Return the drill that was borrowed this morning” requires distinguishing the two physical items. Identify model D-18, each drill, and the particular loan. Attach the manual to the model and the return to the loan for the physical item. You can share one manual and still identify exactly what came back.

</details>

## Turn the sheet over and take a repair ticket

**An independent case for Chapters 1–5.** Cover the drill diagram. Two distinct items, S1 and S2, are both model M8. A technician wrote “Monday, M8, replace switch, ticket W1.” The desk wants to take the affected item off the loan list. Which item?

Before drawing an arrow, try a test. If someone swapped the S1 and S2 stickers, could you tell from the note? Write one thing you can answer and one question for the technician.

<details>
<summary>Check the handoff, then take one more piece of evidence</summary>

Both assignments fit. M8 narrows the search to two candidates. Draw S1 and S2 with separate “has model” arrows to M8. Put W1 beside them with “item to be confirmed.” Linking W1 to both would invent a second repair.

Now the **technician checks the sticker** and confirms that W1 concerns S1. Add W1 → concerns → S1 and note who verified it. You can now look up parts by model and trace repairs by item. Keep the sheet for the next chapter, where every circle and arrow gets a role.

</details>

**Keep for the next step**　Keep T-101, T-103 and their shared D-18 on your sheet. Circle each physical item separately from the model. Use solid lines for verified records and a question mark for a location you still need to check. A question mark adds no fact to the model.

[Primer §1.1](https://www.w3.org/TR/owl2-primer/#Guide_to_this_Document) · [Primer §2](https://www.w3.org/TR/owl2-primer/#What_is_OWL_2.3F)

---

[Next · 2. Classes, individuals, properties, and axioms →](02-building-blocks.md)
