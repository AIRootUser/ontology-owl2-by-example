# 6.2. When two catalogs say “drill”

[简体中文](../../zh-CN/book/06b-catalogs.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Source guide](field-guide.md)

The library files electric drills under “Drills.” The repair shop files them under “Drills and drivers.” A designer wants one search to find both. Tomorrow the shop adds a screwdriver that cannot drill a hole. Should it be recommended to a patron who needs to drill through wood?

A search suggestion is useful if it finds a promising counter to visit. A promise about the capabilities of a particular tool takes more evidence. Make that distinction visible in the graph.

## Give four different things names

| What you mean | Representation | What could change |
| --- | --- | --- |
| Text on a screen | `"电钻"@zh` | An English interface shows a different label |
| An entry in a catalog | `:drills`, a SKOS concept | Editors can move or rename it while keeping links intact |
| A class that items can belong to | `:Drill`, an OWL class | Adding a necessary condition affects what follows about members |
| One physical tool | `:T101` | It can go in for repair while T103 stays on the shelf |

SKOS is a standard for representing controlled vocabularies. Think of a concept as a catalog card. The card can carry labels in several languages, belong to a scheme and point to a broader concept. Patrons take home the drill. The card stays in the catalog.

```mermaid
flowchart LR
    t["Item T101"] -->|type| d["Class Drill"]
    u["Item T103"] -->|type| d
    t -->|category| c["Concept drills"]
    u -->|category| c
    c -->|preferred label| l["电钻 · zh"]
    c -->|broader| p["Power tools"]
    p -->|broader| e["Equipment"]
```

Read these statements in the [catalog](../../../examples/fieldwork/catalog.ttl). The prefixes come from that file.

~~~turtle
:T101 a :Drill ; :category :drills ; :model :D18 .
:T103 a :Drill ; :category :drills ; :model :D18 ; owl:differentFrom :T101 .
:drills skos:prefLabel "电钻"@zh, "Electric drills"@en .
~~~

`a` asserts membership. The local property `:category` assigns a catalog entry. SKOS alone gives no rule for recovering the first assertion from the second. The two items share a model and are explicitly different. Choose a stable identifier for a published IRI. Renaming the entry “Handheld electric drills” then requires a label change. Keep at most one preferred label per language tag and put synonyms in `skos:altLabel`.

## Watch meaning drift across three catalogs

Library A lists drills. Repair desk B handles drills and drivers together. Store C has a separate entry for power screwdrivers. Someone maps A to B, then B to C.

| Relation | What it says | Consequence |
| --- | --- | --- |
| `skos:closeMatch` | Similar enough for some retrieval tasks | Suggest a repair desk. Two hops do not by themselves justify a match between the endpoints |
| `skos:exactMatch` | High confidence in interchangeability across a wide range of searches | Transitivity commits you to an exact match between A and C if both links are exact |
| `owl:sameAs` | Two individual names denote one thing | Facts about that individual carry across names. Check identity and provenance first |

If the scope of one concept is known to contain the other, investigate `skos:broadMatch` and its inverse `skos:narrowMatch`. Here the staff supplied search recommendations without full inclusion criteria. Use the weaker mapping for this task and record the use case and reviewer.

## How can a query reach an ancestor without a direct link?

It takes two steps to get from drills to equipment. Read `skos:broader+` in the [query](../../../examples/fieldwork/catalog.rq) as “follow one or more broader links.” Expect T101 and T103 with one Chinese preferred label each. Remove the plus sign and the pattern requires a single direct step. This graph yields zero rows. Traversing a path leaves the graph unchanged. SKOS also provides `skos:broaderTransitive` for the transitive hierarchy. Plain graph matching does not load those rules automatically.

After [setting up Python](../../../README.md#try-the-lab), run the checks. The last lines preview Lesson 10.2.

~~~sh
python examples/fieldwork/check.py
~~~

**Transfer exercise.** Two libraries use “History” as a preferred label. One collects local history and the other general histories of the world. Can you generate exact matches by joining on labels? What if two holdings also share an ISBN?

<details>
<summary>Hint and worked answer</summary>

Check inclusion criteria and the granularity of the identifier. A label match gives you a review candidate. The scope notes might justify a hierarchical mapping, a different link or none. An ISBN can help identify an edition or product form. Each physical copy still needs its library and barcode. Test your design by losing one copy while the other remains available.

</details>

## Run the catalog search yourself

Use the [practice folder](06-rdf-to-owl.md#desk). The `.ttl` file holds facts and the `.rq` file holds a question. Run this line and open `study/catalog.rq`. Start at `WHERE`. A question mark introduces a slot. Every occurrence of a slot must take the same value in a match. `SELECT` chooses the columns you see.

~~~sh
python examples/practice.py query study/catalog.ttl study/catalog.rq
~~~

Trace T101. Fill in `?concept = :drills`, follow `:powerTools` to `:equipment`, then take the Chinese preferred label of the starting concept. T103 follows the same path. Both items appear with “电钻”. Delete only the plus sign in `broader+`. Rerun for **0 rows** because both categories are two steps from equipment. Restore the plus, change `"zh"` to `"en"` and look for two rows with `Electric drills`. Undo the edit.

Why separate the changes? If you change both conditions, zero rows could mean the ancestor was unreachable or the starting concept lacked a label in the chosen language.

Check the SKOS sections on [labels](https://www.w3.org/TR/skos-reference/#labels), [semantic relations](https://www.w3.org/TR/skos-reference/#semantic-relations) and [mapping](https://www.w3.org/TR/skos-reference/#mapping).

---

[← Previous · 6. Write the meaning as RDF](06-rdf-to-owl.md) · [Next · 7. Write your first OWL axioms →](07-core-owl.md)
