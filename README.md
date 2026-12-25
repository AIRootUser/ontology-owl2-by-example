# Ontology & OWL 2 by Example · 从零学习本体与 OWL 2

[简体中文](README.zh-CN.md) · [English](README.md)

Why do “the drill is a tool” and “the drill is kept at East Site” need different relations? What can you conclude from a missing storage record? When should two asset identifiers refer to one item? Work through these questions in a community tool library, then learn to express and test your answers in RDF and OWL 2.

## Choose a starting point

| Your goal | First step | Evidence of progress |
| --- | --- | --- |
| Learn from scratch | [Draw two drills on paper](docs/en/book/01-why-ontology.md). No installation for the first five chapters | [Switch to library books](docs/en/book/05-design-method.md#task-05-b) and distinguish an edition, a copy and a loan |
| Build on RDF | Try the [Stage 1 review](docs/en/book/05-design-method.md#stage-1-review) and predict [what an edge implies](docs/en/book/07-core-owl.md#p-4-6) | Start at Chapter 7. Find a change that breaks each proof |
| Diagnose a problem | [Missing facts](docs/en/book/03-thinking-in-models.md#p-3) · [Merged identities](docs/en/book/09-property-rules.md#p-6-3) · [Empty queries](docs/en/book/11-semantics-tools.md#p-11) | Locate an axiom in the [topic map](docs/en/book/coverage.md), change a premise and predict the outcome |

**Study tip**　Make a prediction before opening a hint or answer. Revise one sketch through Chapter 5, check your first inference in Chapter 7 and test an independent extension at the end.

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
| [6. Write the meaning as RDF](docs/en/book/06-rdf-to-owl.md) | Read triples, IRIs, literals, blank nodes, and alternative OWL syntaxes |
| [7. Write your first OWL axioms](docs/en/book/07-core-owl.md) | Use hierarchies, disjointness, domain and range, and identity assertions |
| [8.1. Combine classes to select tools](docs/en/book/08-class-expressions.md) | Distinguish a proved negative from missing evidence |
| [8.2. Only branch sites or at least one branch site?](docs/en/book/08b-restrictions.md) | Compare 16 HermiT outcomes by changing four conditions |
| [8.3. Does one record mean exactly one item?](docs/en/book/08c-cardinality.md) | Establish lower and upper bounds separately |
| [8.4. How many distinct states are on the list?](docs/en/book/08d-enumeration.md) | Test a new name against an enumeration |
| [9. Design property chains and identity rules](docs/en/book/09-property-rules.md) | Use property characteristics, chains, and composite keys |
| [10. Datatypes, annotations, and ontology versions](docs/en/book/10-datatypes-metadata.md) | Define data ranges, document axioms, and manage imports and versions |
| [11. Choose semantics, profiles, and tools](docs/en/book/11-semantics-tools.md) | Compare DL and Full and decide when EL, QL, or RL fits |

## Stage 3 · Build and test

| Chapter | What you will learn to do |
| --- | --- |
| [12. Read the lab output](docs/en/book/12-capstone.md) | Establish the baseline before editing |
| [13. Query with SPARQL and validate with SHACL](docs/en/book/13-query-validation.md) | Compare results before and after inference and diagnose missing or mistyped asset codes |
| [14. Inspect reasoning in Protégé or the CLI](docs/en/book/14-protege.md) | Choose one route and identify a conflicting set of premises |
| [15. Capstone · Model and verify North Site](docs/en/book/15-north-site.md) | Deliver assertions, two query results, validation and counterexamples |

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

## Sources and licensing

The course and its examples are original, informed by the [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) and the specifications in the [reading guide](docs/en/book/reference.md). Course prose is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code, runnable examples and automation use the [MIT License](LICENSE). Linked third-party resources retain their own terms.
