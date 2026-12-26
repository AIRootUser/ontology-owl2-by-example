# 13.2. Why did two loans turn into four?

[简体中文](../../zh-CN/book/13b-weekly.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Source guide](field-guide.md)

Return to the [Chapter 5 request](05-design-method.md). Which items went out at least twice this week, and who borrowed each one most recently? A dashboard reports four loans for T101 and says T102 also qualifies. The desk clerk can find just three slips. Reconcile the report with those slips.

**Reporting agreement.** Use the standalone [loan snapshot](../../../examples/loans/loans.ttl). Include checkouts from 00:00 UTC on June 1, 2026 up to but excluding 00:00 on June 8. Returned loans count. Assume one stable IRI per loan and one tool, borrower and checkout time per loan. Keep every loan tied for latest. T101 here corresponds to T-101 on the paper form.

**Try it first.** Download the [interactive report](../../../examples/loans/report.html) and open it locally. Count distinct loan IDs, then remove the tags from T101. Why did the first change repair the counts while the second lost both slips?

## How can rows repeat when triples are unique?

The [diagnostic query](../../../examples/loans/fanout.rq) also requires a tool tag. Match a loan, then find every compatible tag. Write down the bindings.

| Tool | Loan | Tag |
| --- | --- | --- |
| T101 | L1 | drill |
| T101 | L1 | battery |
| T101 | L2 | drill |
| T101 | L2 | battery |
| T102 | L3 | saw |
| T102 | L3 | manual |

An RDF graph contains a given triple only once. Here SPARQL counts solutions, one for each compatible combination of values. Hiding the tag column does not automatically collapse the rows. `COUNT(*)` gives 4 and 2. `COUNT(DISTINCT ?loan)` gives 2 and 1. Counting distinct people would undercount two visits by one person.

Try removing every tag from T101. A required tag pattern now loses both of its loans. Deduplication cannot recover a missing row. The reporting agreement says nothing about needing a tag. Leave tags out of the calculation and add display metadata separately if needed.

```mermaid
flowchart LR
    a["Five slips"] -->|week filter| b["Three slips"]
    b -->|join tags| c["Six matches"]
    b -->|group by item| d["T101 twice · T102 once"]
    d -->|at least two| e["T101 and latest time"]
    e -->|rejoin slips| f["L2 · Lin"]
```

## Find the time, then find the person

Read the [complete report](../../../examples/loans/weekly.rq) from the inside out. This fragment uses the prefixes from the file.

~~~sparql
SELECT ?tool (COUNT(DISTINCT ?event) AS ?count) (MAX(?time) AS ?latest)
WHERE {
  ?event a :Loan ; :tool ?tool ; :out ?time .
  FILTER (?time >= "2026-06-01T00:00:00Z"^^xsd:dateTime &&
          ?time <  "2026-06-08T00:00:00Z"^^xsd:dateTime)
}
GROUP BY ?tool
HAVING (COUNT(DISTINCT ?event) >= 2)
~~~

1. `FILTER` selects individual events. L0 misses the start by one second. L4 belongs to next week. Adjacent reporting periods share a boundary and count the boundary event once.
2. `GROUP BY` makes a group per physical item. `HAVING` tests an entire group. For T101 the inner query now holds just the item, 2 and Thursday at 14:00.
3. `MAX` keeps the largest value without the row that supplied it. `SAMPLE(?who)` could choose either borrower. The outer pattern rejoins on **both tool and time** and reads the borrower from the matching slip. Omitting either key risks including unrelated people.

The program displays UTC as `+00:00`. Expect the equivalent of `T101 | 2 | 2026-06-04T14:00:00Z | L2 | Lin`. Later checks vary the data in memory and leave the files alone.

~~~sh
python examples/loans/check.py
~~~

## Audit the report yourself

Add a T103 checkout at the time of L2. Add another T101 checkout at that very time. T103 shares a model with T101. With only those changes, how many rows should you see and what count should each show? What would a global `LIMIT 1` lose?

<details>
<summary>Draw two groups, then compare</summary>

T103 has one loan and falls short. T101 has three, including two tied for latest. Return two rows with a count of 3 on each. Summing those counts would incorrectly give 6. A global limit drops a tied event and could remove entire groups when several tools qualify. If a single winner is required, agree on a tie-breaking rule first.

The automated tie case also inserts a loan at Monday midnight, bringing T101 to four. Track which premises differ between the paper exercise and the program.

</details>

If two systems issue different IRIs for one slip, counting distinct IRIs still overcounts it. Agree on event identity across systems. Next we will check the assumptions about each slip.

See the SPARQL sections on [aggregates](https://www.w3.org/TR/sparql11-query/#aggregates), [group filters](https://www.w3.org/TR/sparql11-query/#having) and [subqueries](https://www.w3.org/TR/sparql11-query/#subqueries).

---

[← Previous · 13. Query with SPARQL and validate with SHACL](13-query-validation.md) · [Next · 13.3. How did a broken record pass validation? →](13c-contract.md)
