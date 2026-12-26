# 2. Classes, individuals, properties, and axioms

[简体中文](../../zh-CN/book/02-building-blocks.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

## Replace “is” with four testable statements

Keep the two physical items and the model. Imagine labeling every arrow “is.” Could a catalog program then mistake a model for an item it could lend? Give each arrow a precise reading.

```mermaid
flowchart LR
    x["Item T-101"] -->|instance of| d["Drill"]
    d -->|subclass of| p["Power tool"]
    x -->|has model| m["Model D-18"]
    x -->|asset code| v["Text T-101"]
    y["Item T-103"] -->|has model| m
```

You can follow membership through a subclass link. Each drill is a power tool. The other two arrows point to a model and to text. Tracing back from the model cannot select a unique drill because both items point to it.

Put three phrases side by side: “power tool,” “this drill,” and “T-101.” They might appear in the same spreadsheet row. Each plays a different part in the model. Once you can tell those parts apart, OWL syntax has something familiar to attach to.

<a name="p-4-1"></a>

## A class groups things, and an individual is one thing

Power Tool is a class. It contains the things that count as power tools. This particular drill is an individual, and we can say it belongs to the class. That same drill can also be a Library Asset or a Tool Requiring Training. OWL class membership need not be exclusive.

| Statement | What it tells you | Mistake to watch for |
| --- | --- | --- |
| T-101 is a drill | One individual belongs to a class | Making T-101 a subclass of Drill |
| Every drill is a power tool | The members of Drill are contained in Power Tool | Reading the statement in reverse |
| T-101 has model D-18 | Two individuals are linked | Modeling the product-model link as a subclass relation |
| T-101 has asset code “T-101” | One individual has a string value | Confusing an object's identity with its displayed code |

“Every drill is a power tool” can be true in a library with zero drills. A subclass statement alone leaves both classes free to be empty. When you assert the type of a particular drill, you give a reasoner something to classify. You can also require the existence of something without giving it a name, as you will see in the next chapter.

<a name="p-4-4"></a>

## Three kinds of properties connect different things

An **object property** connects individuals. The statement that a drill is kept at East Site allows you to ask who runs that site or what else it stores. Both ends of the relation are objects you can describe further.

A **data property** connects an individual to a value. An asset code can be a string, a year an integer, and a power rating a decimal. An inventory system that uses leading zeros needs to preserve the string `"00101"`. Converting it to the number 101 changes what the record expresses.

An **annotation property** adds descriptive information. A class can have the labels “Power tool” and “电动工具” and keep the same identity. The label contains the word “power,” but that does not give members a power-source relation. Labels, attribution, and notes on axioms do not participate in these logical inferences under OWL 2 Direct Semantics.

## Keep identity apart from names and classifications

East Site can rename “Drill A” to “Portable drill” and add a second-language label without minting a new identifier. Two sites can each own something called “Drill A” and need separate identifiers for them. Compare what each record refers to before joining data from different sources.

The same phrase can play different modeling roles. A catalog may maintain “power tools” as an entry that an editor can move in a menu. A reasoner may need a class whose members satisfy a set of conditions. The labels may match, but the modeler should be able to say what each resource represents.

## An expression describes, and an axiom says something

Picture one circle for tools and another for things kept at some library site. Their overlap is a **class expression**. We can name a class Stored Tool and write one of two **axioms** about it.

- Every Stored Tool is in the overlap. These are necessary conditions for membership.
- Stored Tool consists of exactly the overlap. These conditions work both ways. A known tool that is kept at East Site is enough to infer membership.

This difference accounts for many surprising first attempts at classification. Say both directions aloud: “A member must satisfy the condition” and “satisfying the condition gets you into the class.” Decide which one your domain supports.

You may hear **TBox** for general vocabulary axioms, **ABox** for individual assertions, and **RBox** for property axioms such as inverse relations or subproperties. They are useful discussion terms. Files and business modules may be organized differently, and inference depends on the axioms taken together.

**Check your understanding.** Every sander is a power tool and T-105 is a power tool. Is T-105 a sander?

<details>
<summary>Show a hint</summary>

Draw two subclasses pointing to Power Tool. Where else could T-105 belong?

</details>

<details>
<summary>Check your reasoning</summary>

The statements allow T-105 to be a drill. If the library knows conditions that really characterize sanders and has evidence that T-105 meets them, an equivalent class definition may support the classification.

</details>

## Turn the repair note into claims you can challenge

Take W1 again. “This is a repair ticket. The item is S1. The number is W1.” Give each “is” a precise verb. You need to look up an item from a ticket and all tickets for an item. Which things need identities?

<details>
<summary>Read the drawing one line at a time</summary>

| Your drawing should say | Roles of the two ends | What a wrong arrow would do |
| --- | --- | --- |
| W1 is an instance of Repair Ticket | Individual, class | Drawing W1 as a subclass leaves the ticket's own type unstated |
| W1 concerns S1 | Two individuals | A text value would break the path through S1 to its model |
| W1 has number “W1” | Individual, string | Using the displayed number as a company-wide key can mix up branches |
| Every Repair Ticket is a Work Order | Two classes | Reversing this would classify cleaning orders as repair tickets |

Read the link backwards. You can find W1 starting from S1 without making S1 a ticket. Suppose we define a ticketed tool as exactly a tool that at least one repair ticket concerns. Mark S1 as a tool and tick off both conditions before classifying it. Sharing M8 gives S2 no ticket evidence.

</details>

**Keep for the next step**　Trace the path from T-101 to Power Tool on paper. Read each arrow aloud in its direction. In the next chapter we isolate this path.

[Primer §4.1](https://www.w3.org/TR/owl2-primer/#Classes_and_Instances) · [Primer §4.4](https://www.w3.org/TR/owl2-primer/#Object_Properties)

---

[← Previous · 1. What problem does an ontology solve?](01-why-ontology.md) · [Next · 3. Reason by looking for counterexamples →](03-thinking-in-models.md)
