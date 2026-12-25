# 7. Extend the library

[简体中文](../zh-CN/07-project.md) · [Contents](../../README.md)

West Site receives a wrench. Your revised model should answer two questions. Which tools does West Site store? Which tools have records that pass the asset code requirements?

1. Work in a copy of the example folder. Add `westSite` as a Site and `wrench` as a Tool, then record where the wrench is kept and assign T-201.
2. In the copy of `find-tools.rq`, change `lib:eastSite` to `lib:westSite`. Run the copied `run.py` without `--check` because the verification mode expects the original answers.
3. Remove the wrench's asset code and run again. Look at the SHACL result for the base data separately from the result that also includes the intentionally incomplete sander. Restore the code to pass the base check again.

<details>
<summary>Worked answer</summary>

Append this to the copy of `data.ttl`.

~~~turtle
lib:westSite a owl:NamedIndividual, lib:Site .
lib:wrench a owl:NamedIndividual, lib:Tool ;
    lib:keptAt lib:westSite ;
    lib:assetCode "T-201" .
~~~

With the West Site query, there are zero rows before inference and one row afterward, `lib:wrench T-201`. The base records conform. Removing the code makes the base records fail and removes the wrench from the query output, since the query requires a code. The inverse relation and inferred type still follow from the remaining statements.

</details>

**Further exercise.** Add a question about when a tool was loaned, by whom, and whether it was returned. Try modeling Loan as a class, with a link to a tool, a link to a borrower, and dates. Two loans for the same tool can then have different dates. Define one example record and one query that returns its return date when present.

[Glossary and reading list](reference.md) · [Contents](../../README.md)
