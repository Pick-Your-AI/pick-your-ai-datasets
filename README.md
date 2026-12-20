<!-- showcase:banner:start -->
<p align="center">
  <img src="docs/images/banner.png" alt="pick-your-ai-datasets by Pick Your AI" width="100%">
</p>
<!-- showcase:banner:end -->

<!-- showcase:nav:start -->
**Pick Your AI** · [All repositories](https://github.com/Pick-Your-AI) · [Docs](docs/) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)
<!-- showcase:nav:end -->

<div align="center">

# Pick Your AI — Datasets & Benchmark Research

<!-- showcase:badges:start -->
![Language Python](https://img.shields.io/badge/language-Python-115E59)
![Type Workspace](https://img.shields.io/badge/type-Workspace-0F766E)
![License MIT](https://img.shields.io/badge/license-MIT-115E59)
<!-- showcase:badges:end -->

<!-- showcase:tagline:start -->
**Coordinate AI dataset and benchmark directory research: identity, versions, rights, provenance and evaluation integrity.**
<!-- showcase:tagline:end -->

</div>

---

## About

This repository plans and researches an evidence-backed Pick Your AI directory of AI datasets and benchmarks. It records each dataset's identity, versions, rights, provenance, and evaluation integrity, and prepares accepted handoffs to companion Pick Your AI repositories. It stores **metadata, evidence pointers, and checksums only — never dataset contents**.

> [!NOTE]
> **Status: foundation and proposed contracts (no dataset or benchmark record has been researched, accepted, or published yet).** The repository, Project #11, issue hierarchy, governance docs, vocabulary foundation, identity/version semantics (`DATA-04`), proposed taxonomy (`DATA-01.02`), and validators are established; `catalog/proposals/` remains empty until foundation acceptance is completed.

| Resource | Link |
| --- | --- |
| Project | [Pick Your AI — Research — Datasets & Benchmarks (#11)](https://github.com/orgs/Pick-Your-AI/projects/11) |
| Program issue | [#1 `DATA` program](https://github.com/Pick-Your-AI/pick-your-ai-datasets/issues/1) (native child of [research #509](https://github.com/Pick-Your-AI/pick-your-ai-research/issues/509)); stable ID map in [planning/issue-map.json](planning/issue-map.json) |
| Delivery plan & charter | [docs/DELIVERY_PLAN.md](docs/DELIVERY_PLAN.md) (generated) · [docs/charter.md](docs/charter.md) · [ROADMAP.md](ROADMAP.md) |
| Vocabulary & agent entry | [INDEX.md](INDEX.md) · [GLOSSARY.md](GLOSSARY.md) · [llms.txt](llms.txt) · [docs/AGENT_INOCULATION.md](docs/AGENT_INOCULATION.md) |
| Organization policy | [Pick-Your-AI/.github CONTRIBUTING.md](https://github.com/Pick-Your-AI/.github/blob/main/CONTRIBUTING.md) |

## Install

Clone the repository locally. Validation uses Python 3.12 or later with the standard library only:

```bash
git clone https://github.com/Pick-Your-AI/pick-your-ai-datasets.git
cd pick-your-ai-datasets
```

## Quick Start

Run from the repository root with Python 3.12 or later (standard library only; no external packages required):

```bash
python3 scripts/validate_plan.py
python3 scripts/validate_catalog.py
python3 scripts/render_docs.py --check
python3 -m unittest discover -s tests -v
```

`python3 scripts/validate_plan.py --live` also reads GitHub through an authenticated `gh` CLI and reports drift between the plan and live issues, parents, blockers, and Project items. It never writes.

## Usage

### Repository Layout

| Path | Contents |
| --- | --- |
| `planning/` | Canonical backlog, coverage ledger, decision register, release manifest, issue map, proposed taxonomy (`taxonomy.json`), and generated issue bodies |
| `schemas/` | JSON schemas for planning files, proposed taxonomy (`taxonomy.schema.json`), and draft dataset/benchmark proposal records (`dataset-record.schema.json`) |
| `docs/` | Charter, governance, discovery protocol, [identity and version model (`DATA-04`)](docs/IDENTITY_MODEL.md), [source rights](docs/SOURCE_RIGHTS.md), [publication policy](docs/PUBLICATION_POLICY.md), [offline recovery](docs/RECOVERY.md), [taxonomy](docs/TAXONOMY.md), [integrations](docs/INTEGRATIONS.md), and [agent inoculation](docs/AGENT_INOCULATION.md) |
| `catalog/proposals/` | Real dataset and benchmark proposal records (empty until research begins) |
| `evidence/`, `research/` | Evidence manifests, upstream T5/T6 boundary notes, and proposed directory consumer requirements (`DATA-11`: [`research/consumer/`](research/consumer/search.md)) as metadata and Markdown only |
| `examples/` | Explicitly synthetic example records (never real claims) |
| `templates/` | Proposal and acceptance templates. Branded copies: [PDF, Word and web page](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/tree/main/documents/templates/datasets) |
| `scripts/` & `tests/` | Offline validators, `identity_model.py`, `taxonomy.py`, `json_registry.py`, `recovery_drill.py`, `render_docs.py`, and regression tests (including `test_index_freshness.py` and `test_glossary.py`) |

## Notes

### Identity, Rights and Evaluation Integrity

- **Identity and version semantics (`DATA-04`):** [docs/IDENTITY_MODEL.md](docs/IDENTITY_MODEL.md) and `scripts/identity_model.py` propose stable local `dataset.<token>`, `benchmark.<token>`, and `<record_id>@<token>` identifiers with typed external identifiers (`doi`, `host_id`, `arxiv`, `url`, `other`), separating dataset/benchmark/version/split identities and distinguishing paper DOIs from dataset versions.
- **Consumer requirements (`DATA-11`):** Unaccepted offline requirements proposals for future website search, comparison/export, information architecture, and WCAG 2.2 accessibility/localization live under `research/consumer/` ([search](research/consumer/search.md), [comparison-export](research/consumer/comparison-export.md), [information-architecture](research/consumer/information-architecture.md), [accessibility-localization](research/consumer/accessibility-localization.md)).
- **Evaluation integrity and rights:** Per-version rights, consent/sensitivity flags, provenance, contamination tracking, and independent `rights`/`editorial`/`evidence` gates remain governed by [docs/SOURCE_RIGHTS.md](docs/SOURCE_RIGHTS.md) and [docs/PUBLICATION_POLICY.md](docs/PUBLICATION_POLICY.md).

### Contributor routing

For a blocked decision, use [the repository routing procedure](CONTRIBUTING.md#routing-decisions).
Start with the existing issue and its accepted owner; preserve its scope and evidence requirements.

## License

Licensed under the [MIT License](LICENSE). The license covers this repository's own files and grants no rights over any external dataset or benchmark described here.
