# 2. Classes, individuals, properties, and axioms

[简体中文](../../zh-CN/book/02-building-blocks.md) · [Learning path](../../../README.md)

Put three phrases side by side: “power tool,” “this drill,” and “T-101.” They might appear in the same spreadsheet row. Each plays a different part in the model. Once you can tell those parts apart, OWL syntax has something familiar to attach to.

## A class groups things, and an individual is one thing

Power Tool is a class. It contains the things that count as power tools. This particular drill is an individual, and we can say it belongs to the class. That same drill can also be a Library Asset or a Tool Requiring Training. OWL class membership need not be exclusive.

| Statement | What it tells you | Mistake to watch for |
| --- | --- | --- |
| T-101 is a drill | One individual belongs to a class | Making T-101 a subclass of Drill |
| Every drill is a power tool | The members of Drill are contained in Power Tool | Reading the statement in reverse |
| T-101 has model D-18 | Two individuals are linked | Modeling the product-model link as a subclass relation |
| T-101 has asset code “T-101” | One individual has a string value | Confusing an object's identity with its displayed code |

“Every drill is a power tool” can be true in a library with zero drills. A subclass statement alone leaves both classes free to be empty. When you assert the type of a particular drill, you give a reasoner something to classify. You can also require the existence of something without giving it a name, as you will see in the next chapter.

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

**Answer.** The statements allow T-105 to be a drill. If the library knows conditions that really characterize sanders and has evidence that T-105 meets them, an equivalent class definition may support the classification.

[Next · Reason by looking for counterexamples](03-thinking-in-models.md) · [Further reading · W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/)
