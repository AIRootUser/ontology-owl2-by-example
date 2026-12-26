# Ontology & OWL 2 by Example · 从零学习本体与 OWL 2

[简体中文](README.zh-CN.md) · [English](README.md)

Why do “the drill is a tool” and “the drill is kept at East Site” need different relations? What can you conclude from a missing storage record? When should two asset identifiers refer to one item? Work through these questions in a community tool library, then learn to express and test your answers in RDF and OWL 2.

## Four stages, four things to build

| Start here | Build | Check your understanding |
| --- | --- | --- |
| **1 · New to ontologies**　[Start with two drills](docs/en/book/01-why-ontology.md) | Sketch items, models and individual loans on paper | [Switch to library books](docs/en/book/05-design-method.md#stage-1-review) and explain why missing records leave availability open |
| **2 · Comfortable reading a graph**　[From RDF to OWL 2](docs/en/book/06-rdf-to-owl.md) | Map catalog concepts, reuse an observation model and repair a broken ontology | [Model repair](docs/en/book/11b-repair.md) asks you to explain four failures and preserve seven requirements |
| **3 · Ready to test inferences**　[Start with a dataset](docs/en/book/12-capstone.md) | [Submit a weekly report and shapes](docs/en/book/14b-regression.md) that catch overcounts and missing targets | [Add North Site](docs/en/book/15-north-site.md) and deliver the model, query results, validation and counterexamples |
| **4 · Enterprise project**　[Start with one parts order](docs/en/book/16-business.md) | Integrate ERP, CRM, catalog and WMS data for an [AI agent](docs/en/book/20-agent.md) that proposes allocations | [Onboard a supplier](docs/en/book/22-acceptance.md) and test releases, reservation conflicts and rollback |

**Try it offline**　[Weekly report lab](examples/loans/report.html) · [Only vs. some](examples/owl2/restrictions.html). Choose **Download raw file** on GitHub and open the HTML file in your browser.

**Learn from open source**　[Seven guided source readings](docs/en/book/field-guide.md) take you from a W3C observation record to a ROBOT build check. Test one claim locally at each stop.

**Look up a problem**　[Missing facts](docs/en/book/03-thinking-in-models.md#p-3) · [Merged identities](docs/en/book/09-property-rules.md#p-6-3) · [Two loans counted as four](docs/en/book/13b-weekly.md) · [Primer topic map](docs/en/book/coverage.md)

## Stage 1 · Concepts and modeling decisions

| Chapter | What you will learn to do |
| --- | --- |
| [1. What problem does an ontology solve?](docs/en/book/01-why-ontology.md) | Resolve ambiguities across systems by naming things and their relations |
| [2. Classes, individuals, properties, and axioms](docs/en/book/02-building-blocks.md) | Tell membership, subclass, relationships, and values apart |
| [3. Reason by looking for counterexamples](docs/en/book/03-thinking-in-models.md) | Decide what follows, what remains unknown, and which facts conflict |
| [4. Put the ontology in a system](docs/en/book/04-place-in-stack.md) | Give RDF, OWL, SPARQL, SHACL, and transactions their appropriate roles |
| [5. Design an ontology you can test](docs/en/book/05-design-method.md) | Write competency questions and examples that expose modeling mistakes |

## Stage 2 · RDF and OWL 2

| Chapter | What you will learn to do |
| --- | --- |
| [6.1. Write the meaning as RDF](docs/en/book/06-rdf-to-owl.md) | Read triples, IRIs, literals, blank nodes, and alternative OWL syntaxes |
| [6.2. When two catalogs say “drill”](docs/en/book/06b-catalogs.md) | Separate a term, a class and an item, then map concepts with SKOS |
| [7. Write your first OWL axioms](docs/en/book/07-core-owl.md) | Use hierarchies, disjointness, domain and range, and identity assertions |
| [8.1. Combine classes to select tools](docs/en/book/08-class-expressions.md) | Distinguish a proved negative from missing evidence |
| [8.2. Only branch sites or at least one branch site?](docs/en/book/08b-restrictions.md) | Compare 16 HermiT outcomes by changing four conditions |
| [8.3. Does one record mean exactly one item?](docs/en/book/08c-cardinality.md) | Establish lower and upper bounds separately |
| [8.4. How many distinct states are on the list?](docs/en/book/08d-enumeration.md) | Test a new name against an enumeration |
| [9. Design property chains and identity rules](docs/en/book/09-property-rules.md) | Use property characteristics, chains, and composite keys |
| [10.1. Datatypes, annotations, and ontology versions](docs/en/book/10-datatypes-metadata.md) | Define data ranges, document axioms, and manage imports and versions |
| [10.2. Reuse a model for observations](docs/en/book/10b-observations.md) | Read SOSA and compare two readings without losing the battery, unit or time |
| [11. Choose semantics, profiles, and tools](docs/en/book/11-semantics-tools.md) | Compare DL and Full and decide when EL, QL, or RL fits |
| [Stage 2 assessment · Repair an ontology](docs/en/book/11b-repair.md) | Distinguish consistency, satisfiability and both directions of a definition with HermiT |

## Stage 3 · Build and test

| Chapter | What you will learn to do |
| --- | --- |
| [12. Read the lab output](docs/en/book/12-capstone.md) | Establish the baseline before editing |
| [13.1. Query with SPARQL and validate with SHACL](docs/en/book/13-query-validation.md) | Compare results before and after inference and diagnose missing or mistyped asset codes |
| [13.2. Why did two loans turn into four?](docs/en/book/13b-weekly.md) | Count events and recover the latest borrowers, including ties |
| [13.3. How did a broken record pass validation?](docs/en/book/13c-contract.md) | Find missing targets and trace reports to a focus node, path and constraint |
| [14.1. Inspect reasoning in Protégé or the CLI](docs/en/book/14-protege.md) | Choose one route and identify a conflicting set of premises |
| [14.2. Which answers change after an edit?](docs/en/book/14b-regression.md) | Submit a query and shapes, then catch two regressions with controlled edits |
| [15. Capstone · Model and verify North Site](docs/en/book/15-north-site.md) | Deliver assertions, two query results, validation and counterexamples |

## Stage 4 · Enterprise ontologies, data and AI agents

A customer needs eight filters. East has 21 free units. Why propose only six? Follow one order from design to approval. The [lab handbook](examples/fulfillment/README.md#english) covers both offline and local model routes using synthetic snapshots.

| Chapter | What you will learn to do |
| --- | --- |
| [16. One order, four sources of truth](docs/en/book/16-business.md) | Turn a vague request into decisions with owners and acceptance criteria |
| [17. Design identities, boundaries and axioms](docs/en/book/17-design.md) | Separate SKUs, specifications, lot balances and contract terms |
| [18. Map enterprise exports into a traceable graph](docs/en/book/18-integration.md) | Reconcile composite keys, units, snapshots and row-level provenance |
| [19. Why 21 free units yield a proposal for six](docs/en/book/19-decision.md) | Validate, infer, query and apply the delivery agreement |
| [20. Connect an AI agent to business tools](docs/en/book/20-agent.md) | Run a local model in two languages and inspect its tool choices |
| [21. From a proposal to a stock reservation](docs/en/book/21-approval.md) | Exercise a race, rollback and retry across the approval boundary |
| [22. Stage 4 project · Onboard a new supplier](docs/en/book/22-acceptance.md) | Extend the mapping and test results, access, evidence and rollback |

## Labs and appendices

- [Interactive exercise for §8.2](examples/owl2/restrictions.html). Download the raw file on GitHub and open it locally, or use the [paper exercise](docs/en/book/08b-restrictions.md).

- [Try the lab](#try-the-lab) to see how inference, querying, and validation work together.
- [Complete OWL 2 DL example and checks](examples/owl2/README.md#english) for entailments, non-entailments, and a known contradiction under HermiT.
- [W3C OWL 2 Primer topic map](docs/en/book/coverage.md) to locate a lesson and review question by Primer section.
- [Glossary and reading list](docs/en/book/reference.md) · [Contributing](CONTRIBUTING.md)

## Try the lab

From the repository root, with Python 3.12 installed:

~~~sh
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples/tool-library/run.py --check
~~~

Use `python3` to create the environment if that is your Python 3.12 command. Expect **0 → 2** SPARQL rows after inference, a passing SHACL check for the base data, and a missing asset code violation for the added sander record. The final line should be `All lab checks passed.` See the [query and validation walkthrough](docs/en/book/13-query-validation.md) and the [Protégé walkthrough](docs/en/book/14-protege.md) for more practice.

### Keep practicing

Use the same Python environment for the catalog, battery readings, weekly report and a reservation conflict during approval.

~~~sh
python examples/fieldwork/check.py
python examples/loans/check.py
python examples/fulfillment/run.py --draft --simulate race --lang en
python examples/fulfillment/test_lab.py
~~~

Start the [Stage 2 repair](docs/en/book/11b-repair.md) on paper. Machine verification uses JDK 17 and ROBOT. The [Stage 3 assignment](docs/en/book/14b-regression.md) accepts your own query and shapes without changing the reference files.

## Sources and licensing

The course and its examples are original, informed by the [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) and the specifications in the [reading guide](docs/en/book/reference.md). Course prose is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code, runnable examples and automation use the [MIT License](LICENSE). Linked third-party resources retain their own terms.
