# 12. Read three kinds of lab results

[简体中文](../../zh-CN/book/12-capstone.md) · [Learning path](../../../README.md) · [Glossary](reference.md) · [Topic map](coverage.md)

Ready for North Site? [The capstone is in Chapter 15](15-north-site.md). On your first pass, start here. Separate the input, expanded graph and validation report. No query writing or Protégé installation is required yet.

## Predict before running

Read [data.ttl](../../../examples/tool-library/data.ttl). The drill and ladder both have asset codes. Their locations are recorded from the tool toward East. Someone asks which Stored Tools East stores and wants a code for each. How many rows will match? Which step will flag a new sander with no code?

```mermaid
flowchart LR
    a["Original graph"] -->|match| b["First query"]
    a -->|infer types and inverse links| c["Expanded graph"]
    c -->|same query| d["Second query"]
    a -->|fresh copy and shapes| e["Validation report"]
    f["Sander without code"] -->|negative copy only| e
```

## Establish a baseline without editing

Follow the [setup instructions](../../../README.md#try-the-lab) to prepare Python. Run this from the repository root. Record the three kinds of output separately.

~~~sh
python examples/tool-library/run.py --check
~~~

<a name="task-12-a"></a>

**Try it · 12-A**　Why do the queries differ? Why can the lab pass when the final validation fails?

<details>
<summary>Show a hint</summary>

The query stays fixed. Only the deliberately invalid copy contains the sander.

</details>

<details>
<summary>Check your reasoning</summary>

First, 0 rows. The recorded graph lacks the inverse links and required types. After inference there are 2 rows, the drill T-101 and the ladder T-102. SHACL accepts the original records and flags the sander for missing `assetCode` in the invalid copy. Detecting that error is a required test, so the script ends with `All lab checks passed.`.

</details>

### If your output differs

- For missing modules, run `python -m pip install -r requirements.txt` in the active environment.
- If the second query returns zero rows, check that you used the unchanged script in `examples/tool-library`. The query prefix should expand to `https://example.org/tool-library#`.
- When changing the data next, work in a copy and omit `--check`. That flag compares against the original baseline.

---

[← Previous · 11. Choose semantics, profiles, and tools](11-semantics-tools.md) · [Next · 13. Query with SPARQL and validate with SHACL →](13-query-validation.md)
