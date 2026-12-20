# Repository Vocabulary Index — `pick-your-ai-datasets`

This index maps every file in `Pick-Your-AI/pick-your-ai-datasets` that defines or enforces domain terms, identifiers, schemas, controlled option lists, governance rules, or agent instructions. An index points to where terms are defined; it does not define terms itself. [`tests/test_index_freshness.py`](tests/test_index_freshness.py) fails CI when a file in its scope is added without a row here, or when a row points at a path that no longer exists.

**Baseline status:** `0.1.0-foundation` (`unreleased`, `publishes_records: false` per [`planning/release-manifest.json`](planning/release-manifest.json)). No real dataset or benchmark records have been researched, accepted, or published in `catalog/proposals/` yet.

## Vocabulary & Agent Governance Entry Points

| Path | What it defines / holds |
| --- | --- |
| [`INDEX.md`](INDEX.md) | Repository-local index of vocabulary, schema, planning, and governance files |
| [`GLOSSARY.md`](GLOSSARY.md) | Draft domain glossary mapping repo terms to `Pick-Your-AI/Knowledge-Base` `upper.*` and `term.*` IDs |
| [`ROADMAP.md`](ROADMAP.md) | Local delivery milestones `M0`–`M4` grounded in `docs/DELIVERY_PLAN.md`, `planning/decision-register.json`, and `#101`–`#105` |
| [`llms.txt`](llms.txt) | Curated AI-reader entry point citing the pinned Knowledge-Base dictionary and Research Builder Contract v1, repo boundaries, the shared `data-quality#9` inoculation block with its record mapping, and the agent entry-point inventory |
| [`AGENTS.md`](AGENTS.md) | Contributor and agent instructions, evidence-integrity invariants, validation commands, KB links, and inoculation rules |
| [`.github/CODEOWNERS`](.github/CODEOWNERS) | Scoped review ownership for vocabulary/governance files (`@Pick-Your-AI/lead-maintainers-datasets-benchmarks`) |
| [`README.md`](README.md) | Repository overview, `0.1.0-foundation` status, directory layout, and `validate` commands |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Contributor workflow, independent-review rule, proposal rules, and correction process |
| [`SECURITY.md`](SECURITY.md) | Private vulnerability and restricted-material removal reporting process |
| [`SUPPORT.md`](SUPPORT.md) | Public support route, unresolved-decision routing, and what stays out of public issues |
| [`paseo.json`](paseo.json) | Agent worktree setup/teardown and the `diff-check` and `validate` script names |

## Schemas (JSON Schema Draft 2020-12)

| Path | What it defines / holds |
| --- | --- |
| [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json) | Canonical draft `0.1.0` proposal record schema: `record_id` & `version_id` & `source_id` regexes, `kind` (`dataset`/`benchmark`), `external_ids.kind`, `versions[]` (`unversioned`, `splits`, `size`, `license`), `rights.permissions[]` (`use`, `decision`), `relationships[].predicate`, `sources[].role`, `publication_state`, `withdrawal`, `reviews[]` (`kind`, `decision`) |
| [`schemas/planning-backlog.schema.json`](schemas/planning-backlog.schema.json) | Schema for `planning/project-backlog.json` (`DATA`, `DATA-NN`, `DATA-NN.NN` hierarchy, Project fields, views) |
| [`schemas/planning-coverage.schema.json`](schemas/planning-coverage.schema.json) | Schema for `planning/coverage-matrix.json` (`COV-*` dimension rows, denominators, evidence confidence) |
| [`schemas/planning-decisions.schema.json`](schemas/planning-decisions.schema.json) | Schema for `planning/decision-register.json` (`DEC-NNN` status lifecycle and independent acceptance fields) |
| [`schemas/planning-issue-map.schema.json`](schemas/planning-issue-map.schema.json) | Schema for `planning/issue-map.json` mapping stable `DATA-*` IDs to GitHub issue numbers |
| [`schemas/planning-release.schema.json`](schemas/planning-release.schema.json) | Schema for `planning/release-manifest.json` release baseline metadata and counts |
| [`schemas/taxonomy.schema.json`](schemas/taxonomy.schema.json) | Schema for `planning/taxonomy.json`: proposed `(field, value)` term definitions and scope notes, plus the `task_families` and `domains` record vocabularies (`status: proposed`) |

## Core Domain & Governance Documentation

| Path | What it defines / holds |
| --- | --- |
| [`docs/TAXONOMY.md`](docs/TAXONOMY.md) | Initial controlled lists (`Modality`, `Category`, `Access classification`, `License and rights status`), 6 entity kinds, and 6 relationship predicates |
| [`docs/charter.md`](docs/charter.md) | Scope boundaries, cross-repo ownership table, and `DATA-01.01` inclusion/exclusion rules with worked boundary cases (SQuAD, GLUE, GSM8K, BBH, MMLU, BIG-bench, MLPerf) |
| [`docs/RESEARCH_METHOD.md`](docs/RESEARCH_METHOD.md) | `Evidence levels` (`Unverified`–`High`), version-binding, claim attribution, explicit unknown/null rules, coverage denominators, benchmark comparability, and validation boundary |
| [`docs/SOURCE_RIGHTS.md`](docs/SOURCE_RIGHTS.md) | Metadata-only rule, per-version/per-use rights, custom vs SPDX licenses, 5 discovery source classes, consent/de-identification/sensitivity flag rules, and withdrawals |
| [`docs/PUBLICATION_POLICY.md`](docs/PUBLICATION_POLICY.md) | `publication_state` lifecycle (`candidate` → `withheld`/`eligible` → `published`, `withdrawn`), 6 publication gates, withdrawal tombstones, never-published material |
| [`docs/GOVERNANCE.md`](docs/GOVERNANCE.md) | Access roles, decision roles (`Proposer`, `Independent reviewer`, `Approver`), decision-type matrix, vacancy/escalation notes (`.github#18`), independent-review rules, and `DEC-NNN` register semantics |
| [`docs/MAINTENANCE.md`](docs/MAINTENANCE.md) | Source freshness targets, corrections, withdrawal tombstones and non-reuse of IDs, recovery drills, and team-role ownership |
| [`docs/INTEGRATIONS.md`](docs/INTEGRATIONS.md) | Cross-repository handoffs (`pick-your-ai-research` T1/T3/T5/T6, `catalog-pipeline`, `papers`, `applications`, `website`) and T0–T6 freeze boundary |
| [`docs/PROJECT_SETUP.md`](docs/PROJECT_SETUP.md) | GitHub Project #11 configuration, 15 single-select fields, 10 saved views, empty-values-only reconciliation, team grants, and active rulesets |
| [`docs/DELIVERY_PLAN.md`](docs/DELIVERY_PLAN.md) | Generated workstream and work-package catalog (`DATA-01` through `DATA-12`); generated by `scripts/render_docs.py` |
| [`docs/DEPENDENCIES.md`](docs/DEPENDENCIES.md) | Generated prerequisite dependency table and cross-repository handoff table; generated by `scripts/render_docs.py` |
| [`docs/DISCOVERY_PROTOCOL.md`](docs/DISCOVERY_PROTOCOL.md) | Proposed, unaccepted `DATA-02.01` discovery protocol: separated permissions, source-class method table, per-source review, conditions for any later automated adapter |
| [`docs/IDENTITY_MODEL.md`](docs/IDENTITY_MODEL.md) | Proposed `DATA-04.01`/`DATA-04.02` identity and version model: stable internal identity, version identity evidence, subsets/configurations/splits, formats and reported sizes |
| [`docs/RECOVERY.md`](docs/RECOVERY.md) | Partial `DATA-09.04` backup and recovery runbook: repository recovery, dry-run issue/parent/blocker reconciliation, Project field preservation, recorded local drill |
| [`docs/AGENT_INOCULATION.md`](docs/AGENT_INOCULATION.md) | Shared `data-quality#9` inoculation block, its mapping onto `record_id`, `publication_state`, `reviews[]` and `accessed_on`, the agent entry-point inventory, and adversarial fixture candidates (`#105`) |
| [`docs/METADATA_LAYOUT.md`](docs/METADATA_LAYOUT.md) | Proposed, unaccepted `DATA-09.01` metadata layout: record locations, the explicit JSON registry (every checkout `.json` file mapped to a schema or rejected), and validation and schema-change rules |

## Planning, Examples, Templates & Staging Directories

| Path | What it defines / holds |
| --- | --- |
| [`planning/project-backlog.json`](planning/project-backlog.json) | Canonical planning source of truth: 15 Project field option lists (including `Cross-modal`, `Cross-category`, `Not Applicable`), 10 views, and 73 `DATA*` items |
| [`planning/coverage-matrix.json`](planning/coverage-matrix.json) | 28 coverage rows (`COV-MODALITY-*`, `COV-BENCHMARK-*`, `COV-SOURCE-*`) with `null` denominators until counted |
| [`planning/decision-register.json`](planning/decision-register.json) | Decision entries `DEC-001`–`DEC-008` (currently `proposed`) with acceptance requirements and evidence pointers |
| [`planning/release-manifest.json`](planning/release-manifest.json) | `0.1.0-foundation` baseline (`status: unreleased`, `publishes_records: false`, backlog SHA-256, item counts) |
| [`planning/issue-map.json`](planning/issue-map.json) | Stable `DATA-*` ID to GitHub issue number mapping (`#1`–`#73`) |
| [`planning/taxonomy.json`](planning/taxonomy.json) | Proposed `DATA-01.02` vocabulary: a definition and scope note for each of the 96 Project field options, and proposed `task_families` and `domains` record terms; not an acceptance decision |
| [`planning/issues/DATA.md`](planning/issues/DATA.md) | Generated issue bodies for `DATA`, `DATA-01`–`DATA-12`, and `DATA-01.01`–`DATA-12.06` (`73` files total in `planning/issues/`) |
| [`examples/synthetic-dataset-record.json`](examples/synthetic-dataset-record.json) | Explicitly synthetic (`synthetic: true`) fixture illustrating `dataset-record.schema.json` structure and `size` unit example (`"examples"`) |
| [`catalog/proposals/README.md`](catalog/proposals/README.md) | Staging directory rules for real JSON dataset/benchmark proposals (empty until research begins) |
| [`evidence/README.md`](evidence/README.md) | Rules for URL/checksum/access-date evidence manifests (`DATA-09.02`; none collected yet) |
| [`research/README.md`](research/README.md) | Organization rules for Markdown research notes by work package |
| [`research/EXISTING_RESEARCH.md`](research/EXISTING_RESEARCH.md) | Proposed, unaccepted `DATA-01.05` ownership audit: pinned upstream Research, Papers and Applications snapshots, T5/T6 and `DATA-10.01`/`DATA-10.03` boundaries, and non-duplicative dataset gaps |
| [`research/consumer/information-architecture.md`](research/consumer/information-architecture.md) | Unaccepted `DATA-11.01` directory information architecture: pages, fields, evidence, navigation and state rules |
| [`research/consumer/search.md`](research/consumer/search.md) | Unaccepted `DATA-11.02` search proposal: candidate set, controlled facets, relevance contract |
| [`research/consumer/comparison-export.md`](research/consumer/comparison-export.md) | Unaccepted `DATA-11.03` comparison preconditions and labels, publisher-credit citation format, deny-unless-reviewed per-field export policy |
| [`research/consumer/accessibility-localization.md`](research/consumer/accessibility-localization.md) | Unaccepted `DATA-11.04` accessibility and localization requirements and preservation rules |
| [`templates/dataset-proposal.md`](templates/dataset-proposal.md) | Contributor template for proposing a dataset or benchmark record |
| [`templates/work-package-acceptance.md`](templates/work-package-acceptance.md) | Template for recording work-package acceptance evidence, reviews, and handoffs |
| [`templates/source-use-review.md`](templates/source-use-review.md) | Unaccepted source-use review template: scope and identity, evidence inventory, proposed method and controls, review and disposition |

## Validators, Renderer & Tests

| Path | What it defines / holds |
| --- | --- |
| [`scripts/validate_catalog.py`](scripts/validate_catalog.py) | Offline validator for `catalog/proposals/` and `examples/`: schema, IDs, `unversioned`, rights/publication gates, acyclic lineage, personal contact data |
| [`scripts/validate_plan.py`](scripts/validate_plan.py) | Offline (and optional `--live` read-only) validator for planning JSONs, automation-account rejection in `DEC-NNN`, and Project options |
| [`scripts/render_docs.py`](scripts/render_docs.py) | Deterministic generator and `--check` gate for `docs/DELIVERY_PLAN.md`, `docs/DEPENDENCIES.md`, and `planning/issues/*.md` |
| [`scripts/planlib.py`](scripts/planlib.py) | Shared planning helpers (`ID_PATTERN`, `project_values`, `topological_cycle`) |
| [`scripts/schemalib.py`](scripts/schemalib.py) | Network-free JSON Schema subset validator (`SUPPORTED` keywords, `date` and credential-free `https://` `uri` checks) |
| [`scripts/identity_model.py`](scripts/identity_model.py) | Offline `DATA-04.01`/`DATA-04.02` identity checks (`child_identity`, `identity_basis`); never infers entity equivalence |
| [`scripts/reviewlib.py`](scripts/reviewlib.py) | Review and decision consistency checks (`ReviewEvent`, `DecisionAcceptance`, `is_automation_account`, `record_reviews`, `decision_errors`) |
| [`scripts/recovery_drill.py`](scripts/recovery_drill.py) | Local recovery drill that restores one tracked file in a disposable clone; never fetches or pushes |
| [`scripts/json_registry.py`](scripts/json_registry.py) | Fail-closed offline JSON registration and schema checks for checkout `.json` artifacts (`PLAN_SCHEMAS`, strict parsing that rejects duplicate keys and non-finite numbers, symlink and non-regular file rejection); run first by `validate_plan.py` and `validate_catalog.py` |
| [`scripts/taxonomy.py`](scripts/taxonomy.py) | `DATA-01.02` vocabulary checks: exact Project-option coverage, nonblank unpadded definitions, and registered `task_families`/`domains` record terms with `unknown` alone |
| [`tests/test_catalog.py`](tests/test_catalog.py) | Regression tests for identity, versioning, sources, lineage, rights/publication gates, and synthetic-record placement |
| [`tests/test_plan.py`](tests/test_plan.py) | Regression tests for planning hierarchy, dependency cycles, automation-account checks, and manifest drift |
| [`tests/test_validator_coverage.py`](tests/test_validator_coverage.py) | Regression tests for coverage denominators, decision register acceptance rules, and schema rejections |
| [`tests/test_acceptance_consistency.py`](tests/test_acceptance_consistency.py) | Synthetic acceptance regressions: self-review, automation reviewers, future reviews, change-request ordering |
| [`tests/test_contact_diagnostics.py`](tests/test_contact_diagnostics.py) | Contact-data checks that diagnose without echoing values (reserved synthetic values only) |
| [`tests/test_https_authority_independent.py`](tests/test_https_authority_independent.py) | Independent `https://` authority checks for host, IPv6 and port boundaries through the API and CLIs |
| [`tests/test_identity_model.py`](tests/test_identity_model.py) | `DATA-04.01`/`DATA-04.02` identity and version contracts on synthetic records |
| [`tests/test_planning_nonblank.py`](tests/test_planning_nonblank.py) | Rejection of blank or whitespace-only planning evidence and fields through the planning CLI |
| [`tests/test_planning_nonblank_independent.py`](tests/test_planning_nonblank_independent.py) | Independent planning title regressions using disposable synthetic edits |
| [`tests/test_recovery.py`](tests/test_recovery.py) | Recovery drill regressions on synthetic Git repositories (exact bytes, pinned commits, unsafe paths, symlinks) |
| [`tests/test_schema_equality.py`](tests/test_schema_equality.py) | JSON instance equality for `enum`, `const` and `uniqueItems` through validation and the catalog CLI |
| [`tests/test_source_identity.py`](tests/test_source_identity.py) | Duplicate and distinct `source_id` regressions in disposable roots |
| [`tests/test_index_freshness.py`](tests/test_index_freshness.py) | Freshness gate for this index: every in-scope file has a row and every row's path exists |
| [`tests/test_agent_inoculation.py`](tests/test_agent_inoculation.py) | Guards for `#105`: the shared inoculation block in `llms.txt`, `AGENTS.md` and `docs/AGENT_INOCULATION.md`, local links, hidden-text scan, and the Pullfrog `workflow_dispatch`-only trigger |
| [`tests/test_existing_research.py`](tests/test_existing_research.py) | Offline guards for the `DATA-01.05` audit: every upstream blob link matches its pinned repository snapshot, and ownership and receiving-decision wording stays intact |
| [`tests/test_glossary.py`](tests/test_glossary.py) | Citation and enumeration checks for `GLOSSARY.md`: cited line ranges, term mentions, upper classes, and enum parity with the schema and Project fields |
| [`tests/test_json_registry.py`](tests/test_json_registry.py) | `DATA-09.01` registry regressions in disposable checkout copies: unregistered and case-variant JSON, symlinks, invalid JSON, optional configuration, and local `$ref` evaluation |
| [`tests/test_json_registry_cli.py`](tests/test_json_registry_cli.py) | Registry regressions through the `validate_plan.py` and `validate_catalog.py` entry points, including semantic catalog checks after registration passes |
| [`tests/test_taxonomy.py`](tests/test_taxonomy.py) | `DATA-01.02` regressions: missing and duplicate terms, invalid definitions, unregistered record tags, `unknown`-alone semantics, and catalog-entrypoint enforcement |

## Workflows & GitHub Templates

| Path | What it defines / holds |
| --- | --- |
| [`.github/workflows/validate.yml`](.github/workflows/validate.yml) | Required `validate` CI job running `validate_plan.py`, `validate_catalog.py`, `render_docs.py --check`, and `unittest` |
| [`.github/workflows/pullfrog.yml`](.github/workflows/pullfrog.yml) | Manually dispatched Pullfrog agent workflow (`workflow_dispatch`) |
| [`.github/workflows/pullfrog-routine.yml`](.github/workflows/pullfrog-routine.yml) | Runs targeted reviews of pull request changes and publishes code findings. |
| [`.github/workflows/pullfrog-final.yml`](.github/workflows/pullfrog-final.yml) | Runs independent reviews of the merge candidate and reports the final verdict. |
| [`.github/workflows/brand-check.yml`](.github/workflows/brand-check.yml) | Pick Your AI brand kit check (reusable workflow at `v1`, warn mode) |
| [`.brand-check.yml`](.brand-check.yml) | Brand-check configuration: full scope, empty `ignore` and `allow` lists |
| [`.github/showcase.yml`](.github/showcase.yml) | Showcase card metadata: icon path and `key`/`attrs` chips |
| [`assets/PROMPTS.md`](assets/PROMPTS.md) | Generation record (prompt, tool and checksum) for `assets/icon.png` |
| [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md) | PR checklist enforcing validation commands, primary sources, and independent review |
| [`.github/ISSUE_TEMPLATE/dataset-proposal.yml`](.github/ISSUE_TEMPLATE/dataset-proposal.yml) | Issue form for proposing a dataset or benchmark record |
| [`.github/ISSUE_TEMPLATE/correction.yml`](.github/ISSUE_TEMPLATE/correction.yml) | Issue form for reporting corrections to metadata or rights claims |
| [`.github/ISSUE_TEMPLATE/work-package.yml`](.github/ISSUE_TEMPLATE/work-package.yml) | Issue form for proposing a new work package under an epic |
| [`.github/ISSUE_TEMPLATE/config.yml`](.github/ISSUE_TEMPLATE/config.yml) | Issue chooser configuration disabling blank issues and pointing to `SECURITY.md` |

## External Single Source of Truth

- **Knowledge-Base dictionary (pinned commit `2927363c509d91bd800086ca124be5f181ae9a02`):**
  - [Upper ontology (`dictionary/upper.json`)](https://github.com/Pick-Your-AI/Knowledge-Base/blob/2927363c509d91bd800086ca124be5f181ae9a02/dictionary/upper.json)
  - [Concept dictionary (`dictionary/terms.json`)](https://github.com/Pick-Your-AI/Knowledge-Base/blob/2927363c509d91bd800086ca124be5f181ae9a02/dictionary/terms.json)
  - [Paired hand-back (`vocab/pick-your-ai-datasets.yaml`)](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/vocab/pick-your-ai-datasets.yaml) (pending consolidation in `Pick-Your-AI/Knowledge-Base#5`)
