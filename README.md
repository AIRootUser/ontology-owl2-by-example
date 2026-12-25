# Ontology & OWL 2 by Example · 从零学习本体与 OWL 2

[简体中文](README.zh-CN.md) · [English](README.md)

Model a community tool library, infer facts you never entered, query them with SPARQL, and check the records with SHACL. Each lesson has a Chinese counterpart, and both editions use the same files and exercises.

**Start here** with no prior RDF experience. Reading the lessons and editing Turtle requires only a text editor. The optional command-line lab uses Python 3.12, and there is a separate walkthrough for Protégé.

| Lesson | What you will do |
| --- | --- |
| [1. What an ontology models](docs/en/01-ontology.md) | Turn questions about a tool library into modeling decisions |
| [2. Read and write RDF](docs/en/02-rdf.md) | Write triples in Turtle and add bilingual labels |
| [3. Build your first OWL 2 model](docs/en/03-owl.md) | Define classes and properties, then infer a tool's type |
| [4. Reason with incomplete information](docs/en/04-reasoning.md) | Predict entailments, recognize an inconsistency, and choose a profile |
| [5. Query and validate](docs/en/05-query-validation.md) | Compare SPARQL results before and after inference and inspect a SHACL violation |
| [6. Work in Protégé](docs/en/06-protege.md) | Inspect the class hierarchy and classify a local ontology |
| [7. Extend the library](docs/en/07-project.md) | Add a new service point, write a query, and check your answer |

[Glossary and reading list](docs/en/reference.md) · [Contributing](CONTRIBUTING.md)

## Try the lab

From the repository root, with Python 3.12 installed:

```sh
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples/tool-library/run.py --check
```

Use `python3` to create the environment if that is your Python 3.12 command. Expect **0 → 2** SPARQL rows after inference, a passing SHACL check for the base data, and a missing asset code violation for the added sander record. The final line should be `All lab checks passed.`

## Sources and licensing

Original lessons and examples, informed by the [W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/) and the specifications listed in the [reading guide](docs/en/reference.md). Course prose is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code, runnable examples and automation are licensed under the [MIT License](LICENSE). Linked third-party resources retain their own terms.
