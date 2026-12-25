# 14. Inspect inferred facts in Protégé

[简体中文](../../zh-CN/book/14-protege.md) · [Learning path](../../../README.md)

1. Download [Protégé Desktop](https://github.com/protegeproject/protege/releases) for your operating system.
2. In a text editor, copy [ontology.ttl](../../../examples/tool-library/ontology.ttl) to a temporary file named `tool-library.ttl`. Append the contents of [data.ttl](../../../examples/tool-library/data.ttl). The repeated prefixes have the same values.
3. Open the combined file in Protégé using **File → Open**. In the **Classes** view, inspect Tool, Power Tool, and Stored Tool. Look at the equivalent class expression for Stored Tool.
4. Choose **HermiT** in the **Reasoner** menu if it is available, then start the reasoner. If your distribution lacks it, use an OWL 2 DL reasoner that supports the constructs in this model. Menu labels can vary by release.
5. Inspect the inferred types of the drill in the individual view. An alternative is to enter `StoredTool` in **DL Query** and request instances. Enable the DL Query tab from the Window menu if needed. Use the entity name shown in the editor if your rendering settings display a label instead of the IRI fragment.

Expect the drill and ladder to appear as instances of Stored Tool. Power Tool is a subclass of Tool. Power Tool itself need not be a subclass of Stored Tool, since there is no axiom saying every power tool has a site.

**Exercise.** In your temporary file, add `lib:ladder lib:keptAt lib:drill .` and reopen it. Start the reasoner and check consistency. Then delete the added triple.

**Check.** The added relation forces the drill to be a Site while it is already a Tool. The disjointness axiom makes the ontology inconsistent.

[Glossary and reading list](reference.md) · [Primer topic map](coverage.md) · [Gene Ontology Protégé tutorial](https://github.com/geneontology/protege-tutorial)
