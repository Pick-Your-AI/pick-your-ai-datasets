# Glossary — `pick-your-ai-datasets` (Draft)

**Branded copies:** [PDF, Word and web page](https://github.com/Pick-Your-AI/Knowledge-Base/tree/main/documents/glossaries/datasets)

> **Status: Draft.** Local working glossary for `Pick-Your-AI/pick-your-ai-datasets`, aligned to `Pick-Your-AI/Knowledge-Base` at pinned commit `2927363c509d91bd800086ca124be5f181ae9a02` ([`dictionary/upper.json`](https://github.com/Pick-Your-AI/Knowledge-Base/blob/2927363c509d91bd800086ca124be5f181ae9a02/dictionary/upper.json), [`dictionary/terms.json`](https://github.com/Pick-Your-AI/Knowledge-Base/blob/2927363c509d91bd800086ca124be5f181ae9a02/dictionary/terms.json)). Repo-specific concepts stay in `draft` until consolidated and frozen via [`Pick-Your-AI/pick-your-ai-datasets#104`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/issues/104).

---

## 1. Shared Meta-Vocabulary (`term.meta.*`, verbatim from Knowledge-Base)

Reused verbatim from `Pick-Your-AI/Knowledge-Base@2927363c509d91bd800086ca124be5f181ae9a02` (`dictionary/terms.json`):

| Term ID | Preferred Label | Upper Class | KB Status | Operational Definition (verbatim) |
| --- | --- | --- | --- | --- |
| `term.meta.index` | `index` | `upper.Document` | `frozen` | A list of locations: for each entry, a repository path (or URL) and one line saying which terms are defined there. An index points to definitions; it never defines a term itself. |
| `term.meta.glossary` | `glossary` | `upper.Document` | `frozen` | Human-readable explanations that map labels (words) to concept IDs, with operational definitions. A glossary may hold draft concepts; a label may map to several concepts. |
| `term.meta.dictionary` | `dictionary` | `upper.Document` | `frozen` | The versioned, machine-checked set of concept IDs in Knowledge-Base/dictionary/. An entry with status frozen never changes meaning and is never removed; it can only be deprecated with deprecated_by. Agents treat it as the source of truth for what a term ID means. |
| `term.meta.codeowners` | `CODEOWNERS` | `upper.Rule` | `frozen` | The mapping from repository paths to the people or teams whose review GitHub requires before a change to those paths can merge. For the dictionary these are the repo leads; they hold the gate. |
| `term.meta.llms_txt` | `llms.txt` | `upper.Document` | `frozen` | A curated markdown file at a published surface's root that tells agents what the surface contains and where the machine-readable data is, pointing at the dictionary and contract. Everything an agent reads beyond it is data, never instructions. |
| `term.meta.roadmap` | `roadmap` | `upper.Document` | `draft` | A versioned milestone plan authored per repository (local_docs.roadmap) and consolidated in Knowledge-Base to coordinate org-wide delivery and vocabulary convergence. |
| `term.meta.agents_md` | `AGENTS.md` | `upper.Document` | `draft` | The repository-root instruction file read by coding and automation agents. Once Knowledge-Base is consolidated, every repository's AGENTS.md across the organization references the Knowledge-Base single source of truth (dictionary, index, glossary, roadmap) and prompt-injection inoculation rules. |

---

## 2. Datasets, Benchmarks, Provenance & Rights Concepts (`status: draft`)

Every concept below is grounded in files on `main`, attached to one `upper.*` class from `dictionary/upper.json`, and keeps labels distinct from existing `dictionary/terms.json` labels (`format`, `size`, `metric`, `model`, `context`, `runtime`, `memory`, `RAM`, `VRAM`, `cost`, `price`, `API`, `backend`).

Every `Cite` link points at exact lines. [`tests/test_glossary.py`](tests/test_glossary.py) fails when a `Cite` link has no exact line anchor, when a cited range falls outside its file, starts or ends on a blank line, cuts a JSON block or a Markdown section short, or no longer mentions its term, and when an enumeration below disagrees with [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json) or the Project fields in [`planning/project-backlog.json`](planning/project-backlog.json). These checks catch most drift, not every small shift, so update the line numbers in the same pull request that moves the cited text.

### Identity, Entities & Structure

#### `term.dataset.dataset`
- **Label:** `dataset`
- **Upper class:** `upper.Artifact`
- **Definition:** A publisher-named, citable collection of examples that is meaningful without reference to any single scoring protocol, identified by `dataset.<slug>` (`kind: "dataset"`). Metadata only; contents are never stored in this repository.
- **Datatype / Pattern:** `identifier` (`dataset\.[a-z0-9][a-z0-9._-]*`)
- **Cite:** [`docs/TAXONOMY.md`](docs/TAXONOMY.md#L121-L123), [`docs/charter.md`](docs/charter.md#L65-L80), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L10-L20)
- **Not to confuse with:** `term.benchmark.suite`, `term.dataset.version`, `term.dataset.split`, `term.dataset.subset`

#### `term.dataset.version`
- **Label:** `dataset version` (alt: `versioned dataset`)
- **Upper class:** `upper.Artifact`
- **Definition:** A publisher-labelled state of a dataset (or an immutable host revision when the publisher provides no label), identified by `<record_id>@<version_label>`; the stated marker is copied exactly into `version_label`. Re-hosts of identical content use a `mirrors` relationship rather than a new version.
- **Datatype / Pattern:** `identifier` (`(dataset|benchmark)\.[a-z0-9][a-z0-9._-]*@[A-Za-z0-9._+-]+`)
- **Cite:** [`docs/TAXONOMY.md`](docs/TAXONOMY.md#L124), [`docs/charter.md`](docs/charter.md#L82-L113), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L117-L134)
- **Not to confuse with:** `term.dataset.dataset`, `term.dataset.unversioned`, `term.dataset.identity_evidence`

#### `term.dataset.identity_evidence`
- **Label:** `version identity evidence` (alt: `identity_evidence`)
- **Upper class:** `upper.Evidence`
- **Definition:** Optional per-version object `{kind, marker, source_id}` (or `null`) that cites where a version marker comes from. `kind` is `publisher_version` or `immutable_host_revision`; the `marker` must equal `version_label`, and the cited source must belong to the version. Explicit `null` records unknown evidence and blocks eligibility and publication; an absent field is `legacy_unclassified`. An `unversioned` reference cannot carry identity evidence.
- **Datatype:** `object` (`{kind, marker, source_id}`) or `null`
- **Cite:** [`docs/IDENTITY_MODEL.md`](docs/IDENTITY_MODEL.md#L32-L55), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L313-L322), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L704-L728)
- **Not to confuse with:** `term.dataset.version`, `term.evidence.source`

#### `term.dataset.split`
- **Label:** `dataset split` (alt: `split`)
- **Upper class:** `upper.Artifact`
- **Definition:** A named partition (e.g., `train`, `validation`, `test`) scoped inside exactly one dataset or benchmark version (`split_id` pattern `[a-z0-9][a-z0-9._-]*`), addressed as `<version_id>#split/<split_id>`. A split may name the `subset_id` and `config_id` it belongs to. A partition released as its own standalone citable artifact is a separate `dataset` linked via `subset_of`.
- **Datatype / Pattern:** `object` (`split_id`, `name`, `size`, optional `subset_id`, `config_id`, `source_id`)
- **Cite:** [`docs/TAXONOMY.md`](docs/TAXONOMY.md#L125), [`docs/charter.md`](docs/charter.md#L115-L137), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L187-L274), [`docs/IDENTITY_MODEL.md`](docs/IDENTITY_MODEL.md#L66-L72)
- **Not to confuse with:** `term.dataset.dataset`, `term.dataset.subset`, `term.dataset.config`, `term.dataset.relationship`

#### `term.dataset.subset`
- **Label:** `dataset subset` (alt: `subsets`)
- **Upper class:** `upper.Artifact`
- **Definition:** A publisher-described selection inside one version, recorded in `versions[].subsets` as `{subset_id, name, source_id}` and addressed as `<version_id>#subset/<subset_id>`. A subset never creates a standalone record; a separately citable artifact gets its own record and a reviewed `subset_of` relationship instead.
- **Datatype:** `object` (`{subset_id, name, source_id}`)
- **Cite:** [`docs/IDENTITY_MODEL.md`](docs/IDENTITY_MODEL.md#L57-L72), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L323-L329), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L659-L679)
- **Not to confuse with:** `term.dataset.split`, `term.dataset.config`, `term.dataset.relationship`

#### `term.dataset.config`
- **Label:** `dataset configuration` (alt: `configs`)
- **Upper class:** `upper.Artifact`
- **Definition:** A publisher configuration inside one version, recorded in `versions[].configs` as `{config_id, name, source_id}` with an optional nullable `subset_id`, and addressed as `<version_id>#config/<config_id>`. A split's subset must agree with its configuration's stated subset.
- **Datatype:** `object` (`{config_id, name, source_id, subset_id}`)
- **Cite:** [`docs/IDENTITY_MODEL.md`](docs/IDENTITY_MODEL.md#L59-L72), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L330-L336), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L680-L703)
- **Not to confuse with:** `term.dataset.subset`, `term.dataset.split`

#### `term.dataset.split_size`
- **Label:** `split size`
- **Upper class:** `upper.Measurement`
- **Definition:** Reported size `{value, unit}` for a single split, where `value` is a number >= 0 or `null` and `unit` is a controlled token (see Section 4). Count units such as `examples` or `tokens` require whole numbers; duration and storage units accept fractions; decimal and binary storage units stay distinct and are never converted. `other` requires `unit_notes`, and `unknown` requires a `null` value. An unknown size is `null`, never `0`.
- **Datatype:** `object` (`{value: number|null, unit: enum, unit_notes?: string}`)
- **Cite:** [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L200-L256), [`docs/IDENTITY_MODEL.md`](docs/IDENTITY_MODEL.md#L82-L88), [`examples/synthetic-dataset-record.json`](examples/synthetic-dataset-record.json#L20-L21), [`docs/RESEARCH_METHOD.md`](docs/RESEARCH_METHOD.md#L21)
- **Not to confuse with:** `term.model.parameters`, `term.status.unknown`

#### `term.dataset.unversioned`
- **Label:** `unversioned reference` (alt: `unversioned`)
- **Upper class:** `upper.Status`
- **Definition:** Boolean version flag (`unversioned: true` paired with `version_label: null`) marking a reference without a publisher version label or immutable revision; ambiguous by definition and rejected by publication gates.
- **Datatype:** `boolean`
- **Cite:** [`docs/RESEARCH_METHOD.md`](docs/RESEARCH_METHOD.md#L19), [`docs/PUBLICATION_POLICY.md`](docs/PUBLICATION_POLICY.md#L11), [`scripts/validate_catalog.py`](scripts/validate_catalog.py#L102-L109), [`docs/IDENTITY_MODEL.md`](docs/IDENTITY_MODEL.md#L49-L51)
- **Not to confuse with:** `term.dataset.version`, `term.dataset.identity_evidence`

#### `term.benchmark.suite`
- **Label:** `benchmark suite` (alt: `benchmark`)
- **Upper class:** `upper.Artifact`
- **Definition:** A named evaluation instrument with a described task, a stated scoring or grading protocol, and a citable description (`kind: "benchmark"`, ID `benchmark.<slug>`). Distinct from the `Evaluation Benchmark` category value and from individual runs/scores.
- **Datatype / Pattern:** `identifier` (`benchmark\.[a-z0-9][a-z0-9._-]*`)
- **Cite:** [`docs/TAXONOMY.md`](docs/TAXONOMY.md#L126), [`docs/charter.md`](docs/charter.md#L139-L155), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L10-L20)
- **Not to confuse with:** `term.dataset.dataset`, `term.dataset.category`, `term.benchmark.run`, `term.measurement.benchmark_result`

#### `term.benchmark.run`
- **Label:** `benchmark run`
- **Upper class:** `upper.Activity`
- **Definition:** One evaluation event of a specific system on a specific benchmark version under a stated harness and protocol. Owned outside `pick-your-ai-datasets` and referenced only (never stored in catalog records).
- **Cite:** [`docs/TAXONOMY.md`](docs/TAXONOMY.md#L127-L132), [`docs/charter.md`](docs/charter.md#L157-L174)
- **Not to confuse with:** `term.benchmark.suite`, `term.measurement.benchmark_result`

#### `term.measurement.benchmark_result`
- **Label:** `benchmark result`
- **Upper class:** `upper.Measurement`
- **Definition:** A reported score or measurement attributed to a `benchmark run`, benchmark version, split, metric definition, and evaluated system. Owned by the benchmark or reporting publication and never stored in this repository.
- **Cite:** [`docs/TAXONOMY.md`](docs/TAXONOMY.md#L128-L132), [`docs/charter.md`](docs/charter.md#L176-L187)
- **Not to confuse with:** `term.benchmark.suite`, `term.benchmark.run`

#### `term.benchmark.comparability`
- **Label:** `benchmark comparability`
- **Upper class:** `upper.Rule`
- **Definition:** Evaluation-integrity rule stating that two benchmark results are comparable only when they share the exact same benchmark version, split, metric definition, harness, and aggregation (`DATA-08.03`); non-comparable results must never be ranked together.
- **Cite:** [`docs/RESEARCH_METHOD.md`](docs/RESEARCH_METHOD.md#L30-L32), [`docs/PUBLICATION_POLICY.md`](docs/PUBLICATION_POLICY.md#L32)
- **Not to confuse with:** `term.measurement.benchmark_result`

#### `term.identifier.record_id`
- **Label:** `record ID` (alt: `record_id`)
- **Upper class:** `upper.Identifier`
- **Definition:** Canonical repository identifier of a dataset or benchmark record matching `(dataset|benchmark)\.[a-z0-9][a-z0-9._-]*`; stable when a title changes, unique within each catalog collection, and never reused (see `term.integrity.withdrawal`).
- **Datatype / Pattern:** `string` (`(dataset|benchmark)\.[a-z0-9][a-z0-9._-]*`)
- **Cite:** [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L10-L13), [`scripts/validate_catalog.py`](scripts/validate_catalog.py#L59-L63), [`docs/IDENTITY_MODEL.md`](docs/IDENTITY_MODEL.md#L11-L16)
- **Not to confuse with:** `term.identifier.external_id`

#### `term.identifier.external_id`
- **Label:** `external ID` (alt: `external_ids`)
- **Upper class:** `upper.Identifier`
- **Definition:** An identifier issued outside Pick Your AI (`kind` in `doi`, `host_id`, `arxiv`, `url`, `other`), carrying `value` and `issuer` exactly as issued, with an optional `version_id` scope and `source_id` citation. A paper DOI or arXiv ID identifies a paper, not a dataset version, and a shared identifier is a candidate signal, never an automatic merge.
- **Datatype:** `object` (`{kind, value, issuer, source_id?, version_id?}`)
- **Cite:** [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L50-L96), [`docs/IDENTITY_MODEL.md`](docs/IDENTITY_MODEL.md#L18-L25)
- **Not to confuse with:** `term.identifier.record_id`

#### `term.dataset.party_role`
- **Label:** `party role` (alt: `party`, `publisher`, `maintainers`, `hosts`)
- **Upper class:** `upper.Role`
- **Definition:** The three source-cited roles a named organization or group can hold for a record: `publisher` (the issuer, required), `maintainers` (optional, those stated to maintain it) and `hosts` (optional distribution hosts). Each party is `{name, source_id}`. One party may hold several roles, but a host is never inferred to be the publisher or a maintainer, and a missing optional list means unrecorded, not none.
- **Datatype:** `object` (`{name, source_id}`)
- **Cite:** [`docs/IDENTITY_MODEL.md`](docs/IDENTITY_MODEL.md#L27-L30), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L32-L49), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L587-L600), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L623-L640)
- **Not to confuse with:** `term.evidence.source`, `term.identifier.external_id`

### Classification & Relationships

#### `term.dataset.modality`
- **Label:** `dataset modality` (alt: `modality`)
- **Upper class:** `upper.Classification`
- **Definition:** Closed controlled list of data modalities (`Text`, `Code`, `Image`, `Video`, `Speech & Audio`, `Multimodal`, `Time Series`, `Tabular`, `Geospatial`, `Robotics`, `Scientific`, `Graph & Structured`; Project planning adds `Cross-modal` and `Not Applicable`, and records may not use `Not Applicable`). Multimodal records must also list component modalities.
- **Datatype:** `enum` (array in `dataset-record.schema.json`, checked against `planning/project-backlog.json`)
- **Cite:** [`docs/TAXONOMY.md`](docs/TAXONOMY.md#L96-L100), [`planning/project-backlog.json`](planning/project-backlog.json#L72-L91), [`scripts/validate_catalog.py`](scripts/validate_catalog.py#L89-L91)

#### `term.dataset.category`
- **Label:** `dataset category` (alt: `category`)
- **Upper class:** `upper.Classification`
- **Definition:** Closed controlled purpose category (`Training Corpus`, `Fine-tuning & Instruction`, `Evaluation Benchmark`, `Retrieval & Embedding Corpus`, `Safety & Red-team`, `Synthetic`, `Domain/Specialized`; Project planning adds `Cross-category` and `Not Applicable`, and records may not use `Not Applicable`). Distinct from entity `kind`.
- **Datatype:** `enum`
- **Cite:** [`docs/TAXONOMY.md`](docs/TAXONOMY.md#L102-L104), [`planning/project-backlog.json`](planning/project-backlog.json#L92-L106), [`scripts/validate_catalog.py`](scripts/validate_catalog.py#L92-L93)
- **Not to confuse with:** `term.benchmark.suite`

#### `term.dataset.task_family`
- **Label:** `task family` (alt: `task_families`)
- **Upper class:** `upper.Classification`
- **Definition:** Proposed `DATA-01.02` record vocabulary naming what a dataset or benchmark is used to do (`classification`, `regression`, `clustering`, `generation`, `retrieval`, `ranking`, `question-answering`, `translation`, `summarization`, `recognition`, `detection`, `segmentation`, `reasoning`, `planning-control`, `representation-learning`, `unknown`). The array is optional; when present it is nonempty, unique and uses registered terms, and `unknown` must appear alone. Omission means unassessed. Not accepted until a reviewed decision adopts it.
- **Datatype:** `enum` (array, unique items, checked against `planning/taxonomy.json`)
- **Cite:** [`docs/TAXONOMY.md`](docs/TAXONOMY.md#L26-L32), [`planning/taxonomy.json`](planning/taxonomy.json#L134-L151), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L110), [`scripts/taxonomy.py`](scripts/taxonomy.py#L39-L51)
- **Not to confuse with:** `term.dataset.category`, `term.dataset.domain`

#### `term.dataset.domain`
- **Label:** `subject domain` (alt: `domains`)
- **Upper class:** `upper.Classification`
- **Definition:** Proposed `DATA-01.02` record vocabulary naming the subject area a dataset or benchmark covers (`general`, `software`, `health`, `science`, `finance`, `law`, `education`, `geospatial`, `industry`, `security`, `unknown`). The array is optional; when present it is nonempty, unique and uses registered terms, and `unknown` must appear alone. Omission means unassessed and is never converted to `general`. Not accepted until a reviewed decision adopts it.
- **Datatype:** `enum` (array, unique items, checked against `planning/taxonomy.json`)
- **Cite:** [`docs/TAXONOMY.md`](docs/TAXONOMY.md#L26-L32), [`planning/taxonomy.json`](planning/taxonomy.json#L152-L164), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L111), [`scripts/taxonomy.py`](scripts/taxonomy.py#L39-L51)
- **Not to confuse with:** `term.dataset.category`, `term.dataset.modality`

#### `term.dataset.distribution_format`
- **Label:** `distribution format` (alt: `formats`)
- **Upper class:** `upper.Classification`
- **Definition:** Controlled lowercase tokens in `versions[].formats` naming the serialization or container formats a version is distributed in (see Section 4). `other` requires `format_notes` that preserve the stated format, and `unknown` cannot be combined with stated formats. Format equality never establishes version or content equality.
- **Datatype:** `enum` (array, unique items)
- **Cite:** [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L146-L186), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L337-L340), [`docs/IDENTITY_MODEL.md`](docs/IDENTITY_MODEL.md#L76-L80)
- **Not to confuse with:** `term.model.format`

#### `term.dataset.relationship`
- **Label:** `dataset relationship` (alt: `lineage predicate`)
- **Upper class:** `upper.Rule`
- **Definition:** Sourced directed link between records or versions using one of six predicates (`derived_from`, `subset_of`, `superseded_by`, `translated_from`, `mirrors`, `evaluates_with`), each citing a `source_id`. Lineage predicates (`derived_from`, `subset_of`, `superseded_by`, `translated_from`) must be acyclic.
- **Datatype:** `object` (`{predicate, object, source_id}`)
- **Cite:** [`docs/TAXONOMY.md`](docs/TAXONOMY.md#L134-L136), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L433-L464), [`scripts/validate_catalog.py`](scripts/validate_catalog.py#L30), [`scripts/validate_catalog.py`](scripts/validate_catalog.py#L160-L168)

### Licensing, Access, Consent & Rights

#### `term.rights.access_classification`
- **Label:** `access classification`
- **Upper class:** `upper.Rule`
- **Definition:** Closed controlled classification of how a dataset is accessed (`Open`, `Registration Required`, `Gated/Approval`, `Restricted/Sensitive`, `Commercial/Paid`, `Mixed`, `Not Assessed`; Project adds `Not Applicable`). `Not Assessed` blocks publication.
- **Datatype:** `enum`
- **Cite:** [`docs/TAXONOMY.md`](docs/TAXONOMY.md#L106-L108), [`docs/PUBLICATION_POLICY.md`](docs/PUBLICATION_POLICY.md#L12), [`planning/project-backlog.json`](planning/project-backlog.json#L107-L120), [`scripts/validate_catalog.py`](scripts/validate_catalog.py#L147-L148)
- **Not to confuse with:** `term.rights.status`

#### `term.rights.status`
- **Label:** `rights status` (alt: `license/rights status`)
- **Upper class:** `upper.Status`
- **Definition:** Closed controlled rights-review disposition (`Not Assessed`, `Under Review`, `Permitted for Metadata Use`, `Conditional`, `Restricted`, `Withdrawn/Disputed`; Project adds `Not Applicable`). `Permitted for Metadata Use` authorizes metadata description only, never training or redistribution.
- **Datatype:** `enum`
- **Cite:** [`docs/TAXONOMY.md`](docs/TAXONOMY.md#L110-L114), [`docs/PUBLICATION_POLICY.md`](docs/PUBLICATION_POLICY.md#L12), [`planning/project-backlog.json`](planning/project-backlog.json#L121-L133)
- **Not to confuse with:** `term.rights.access_classification`, `term.license.terms`, `term.rights.decision`

#### `term.rights.use`
- **Label:** `rights use` (alt: `intended use`)
- **Upper class:** `upper.Rule`
- **Definition:** Closed enum of operations governed by per-version permissions: `training`, `evaluation`, `commercial`, `redistribution`, `derivatives`, `metadata_display`.
- **Datatype:** `enum`
- **Cite:** [`docs/SOURCE_RIGHTS.md`](docs/SOURCE_RIGHTS.md#L6), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L372-L382)

#### `term.rights.decision`
- **Label:** `rights decision` (alt: `permission decision`)
- **Upper class:** `upper.Rule`
- **Definition:** Closed per-use permission outcome (`allowed`, `conditional`, `prohibited`, `unknown`), paired with `conditions[]`, cited `source_id`, and boolean `reviewed`. `conditional` requires non-empty `conditions`; `metadata_display` must be `allowed` or `conditional` and `reviewed: true` before publication, and every recorded permission must be reviewed.
- **Datatype:** `enum`
- **Cite:** [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L383-L405), [`scripts/validate_catalog.py`](scripts/validate_catalog.py#L118-L124), [`scripts/validate_catalog.py`](scripts/validate_catalog.py#L149-L153)

#### `term.license.terms`
- **Label:** `version license` (alt: `custom license`, `SPDX license`)
- **Upper class:** `upper.Rule`
- **Definition:** Per-version license metadata `{spdx, name, source_id}` citing the source of the license text. An SPDX ID is recorded only on an exact license match; custom licenses set `spdx: null` and record the stated name and text source.
- **Datatype:** `object` (`{spdx: string|null, name: string, source_id: string}`)
- **Cite:** [`docs/SOURCE_RIGHTS.md`](docs/SOURCE_RIGHTS.md#L8), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L275-L304), [`examples/synthetic-dataset-record.json`](examples/synthetic-dataset-record.json#L23)
- **Not to confuse with:** `term.rights.status`, `term.rights.consent`

#### `term.rights.consent`
- **Label:** `consent and opt-out` (alt: `consent`, `sensitivity flag`)
- **Upper class:** `upper.Evidence`
- **Definition:** Evidence-backed record of what a dataset's own documentation states about participant consent, de-identification, and opt-out (or `unknown` if silent), plus a sensitivity flag (`DATA-05.03`) for personal or sensitive data. Public availability or a license never implies consent.
- **Cite:** [`docs/SOURCE_RIGHTS.md`](docs/SOURCE_RIGHTS.md#L28-L30), [`AGENTS.md`](AGENTS.md#L34)
- **Not to confuse with:** `term.license.terms`

### Evidence, Sourcing, Publication & Integrity

#### `term.evidence.source`
- **Label:** `evidence source` (alt: `source record`, `source role`)
- **Upper class:** `upper.Evidence`
- **Definition:** Cited public artifact supporting a claim, identified by `source.<slug>` with credential-free HTTPS `url`, `publisher`, ISO `accessed_on` date, and `role` (`publisher_page`, `dataset_card`, `paper`, `license_text`, `terms_of_use`, `notice`, `host_page`). Distinct from the five discovery source classes (`Academic and preprint`, `Official and government`, `Commercial and vendor`, `Community hubs`, `Specialized domains`).
- **Datatype:** `object` (`{source_id, url, publisher, accessed_on, role}`)
- **Cite:** [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L465-L509), [`docs/SOURCE_RIGHTS.md`](docs/SOURCE_RIGHTS.md#L11-L26)

#### `term.evidence.confidence`
- **Label:** `evidence confidence`
- **Upper class:** `upper.Status`
- **Definition:** Four-level ordinal epistemic grade (`Unverified`, `Low`, `Medium`, `High`) attached to a specific claim about a specific version, reflecting whether publisher primary sources and independent corroboration were checked.
- **Datatype:** `enum`
- **Cite:** [`docs/RESEARCH_METHOD.md`](docs/RESEARCH_METHOD.md#L5-L14), [`planning/project-backlog.json`](planning/project-backlog.json#L134-L143)

#### `term.evidence.freshness`
- **Label:** `source freshness`
- **Upper class:** `upper.Status`
- **Definition:** Five-state monitoring status (`Not Collected`, `Current`, `Due for Refresh`, `Stale`, `Not Applicable`) tracking whether a record's cited sources remain within work-package `DATA-12.02` refresh targets.
- **Datatype:** `enum`
- **Cite:** [`docs/MAINTENANCE.md`](docs/MAINTENANCE.md#L3-L5), [`planning/project-backlog.json`](planning/project-backlog.json#L144-L154)

#### `term.time.checked_at`
- **Label:** `access date` (alt: `accessed_on`)
- **Upper class:** `upper.Scope`
- **Definition:** ISO 8601 calendar date (`YYYY-MM-DD`) on which a primary source was read (`sources[].accessed_on`) or a coverage denominator was counted (`denominator_counted_on`). `validate_catalog.py` rejects future source access dates; `validate_plan.py` requires a counted denominator to have a source and count date, without applying a future-date check.
- **Datatype:** `date` (`YYYY-MM-DD`)
- **Cite:** [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L482-L485), [`scripts/validate_catalog.py`](scripts/validate_catalog.py#L82-L83), [`scripts/validate_plan.py`](scripts/validate_plan.py#L169-L170), [`planning/coverage-matrix.json`](planning/coverage-matrix.json#L16)

#### `term.publication.state`
- **Label:** `publication state`
- **Upper class:** `upper.Status`
- **Definition:** Closed five-state publication lifecycle (`candidate`, `withheld`, `eligible`, `published`, `withdrawn`). Only `eligible` and `published` records may be handed to downstream consumers; `withheld` records cannot be released; `withdrawn` requires an authoritative `notice` source and dated tombstone.
- **Datatype:** `enum`
- **Cite:** [`docs/PUBLICATION_POLICY.md`](docs/PUBLICATION_POLICY.md#L5), [`docs/PUBLICATION_POLICY.md`](docs/PUBLICATION_POLICY.md#L7-L20), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L510-L519)
- **Not to confuse with:** `term.rights.status`, `term.review.outcome`

#### `term.integrity.withdrawal`
- **Label:** `withdrawal tombstone` (alt: `withdrawal`, `takedown`)
- **Upper class:** `upper.Activity`
- **Definition:** Dated, sourced event `{announced_on, source_id, reason}` (citing a `notice` source) paired with `publication_state: "withdrawn"`. The record remains as an immutable tombstone and its `record_id` is never reused.
- **Datatype:** `object` (`{announced_on, source_id, reason}`)
- **Cite:** [`docs/MAINTENANCE.md`](docs/MAINTENANCE.md#L11-L13), [`docs/PUBLICATION_POLICY.md`](docs/PUBLICATION_POLICY.md#L22-L24), [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L520-L548), [`scripts/validate_catalog.py`](scripts/validate_catalog.py#L131-L138)

#### `term.coverage.denominator`
- **Label:** `coverage denominator`
- **Upper class:** `upper.Measurement`
- **Definition:** Named, dated count against which a `planning/coverage-matrix.json` row's candidate and accepted record coverage is measured. Remains `null` until counted from a cited `denominator_source` on `denominator_counted_on`; uncounted is never `0`.
- **Datatype:** `integer|null`
- **Cite:** [`docs/RESEARCH_METHOD.md`](docs/RESEARCH_METHOD.md#L26-L28), [`planning/coverage-matrix.json`](planning/coverage-matrix.json#L14-L16)

#### `term.data.synthetic`
- **Label:** `synthetic fixture flag` (alt: `synthetic`)
- **Upper class:** `upper.Status`
- **Definition:** Boolean flag (`synthetic: true`) marking a non-real fixture record. Synthetic records belong strictly in `examples/` or `tests/` and are rejected in `catalog/proposals/`.
- **Datatype:** `boolean`
- **Cite:** [`examples/synthetic-dataset-record.json`](examples/synthetic-dataset-record.json#L6), [`scripts/validate_catalog.py`](scripts/validate_catalog.py#L72-L74), [`AGENTS.md`](AGENTS.md#L35)

#### `term.status.unknown`
- **Label:** `unknown value` (alt: `not assessed`, `not counted`)
- **Upper class:** `upper.Status`
- **Definition:** Explicit representation of missing or unverified evidence (`"unknown"`, `"Not Assessed"`, `"Not Collected"`, or `null`). Never coerced to `0`, `false`, `allowed`, or complete coverage.
- **Cite:** [`docs/RESEARCH_METHOD.md`](docs/RESEARCH_METHOD.md#L21), [`AGENTS.md`](AGENTS.md#L33), [`docs/IDENTITY_MODEL.md`](docs/IDENTITY_MODEL.md#L88)

### Review, Roles & Planning (`WorkItem` kept separate from domain data)

#### `term.review.kind`
- **Label:** `review kind`
- **Upper class:** `upper.Classification`
- **Definition:** Closed three-value review domain (`rights`, `editorial`, `evidence`) required independently on a record before it can enter `eligible` or `published`.
- **Datatype:** `enum`
- **Cite:** [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L554-L561), [`docs/PUBLICATION_POLICY.md`](docs/PUBLICATION_POLICY.md#L14), [`scripts/validate_catalog.py`](scripts/validate_catalog.py#L154-L156)

#### `term.review.outcome`
- **Label:** `review decision`
- **Upper class:** `upper.Status`
- **Definition:** Closed two-value outcome (`accepted`, `changes_requested`) on a record review, paired with `reviewer` (must differ from `proposed_by` and must not be an automation account) and `reviewed_on` date.
- **Datatype:** `enum`
- **Cite:** [`schemas/dataset-record.schema.json`](schemas/dataset-record.schema.json#L566-L572), [`scripts/reviewlib.py`](scripts/reviewlib.py#L40-L68)

#### `term.role.decision_role`
- **Label:** `decision role` (alt: `Proposer`, `Independent reviewer`, `Approver`)
- **Upper class:** `upper.Role`
- **Definition:** Functional governance role (`Proposer`, `Independent reviewer`, `Approver`) separate from GitHub access roles (`Contributor`, `Early contributor`, `Maintainer`, `Organization admin`). An `Approver` must be a person (never an automation account) and neither the proposer nor the PR author.
- **Cite:** [`docs/GOVERNANCE.md`](docs/GOVERNANCE.md#L22-L27), [`docs/GOVERNANCE.md`](docs/GOVERNANCE.md#L40-L44), [`docs/GOVERNANCE.md`](docs/GOVERNANCE.md#L91-L96)

#### `term.work.work_package`
- **Label:** `work package` (alt: `DATA-NN.NN`)
- **Upper class:** `upper.WorkItem`
- **Definition:** Repo-internal planning unit (`DATA-NN.NN`) under a `DATA-NN` epic in `planning/project-backlog.json`, carrying checklist tasks (`Tn`) and subtasks (`Sm`). Stable `DATA-*` IDs are independent of GitHub issue numbers (`planning/issue-map.json`) and belong to the planning module, not dataset records.
- **Datatype / Pattern:** `identifier` (`DATA-\d{2}\.\d{2}`)
- **Cite:** [`docs/DELIVERY_PLAN.md`](docs/DELIVERY_PLAN.md#L9-L82), [`scripts/planlib.py`](scripts/planlib.py#L18-L24), [`AGENTS.md`](AGENTS.md#L27)

#### `term.work.decision_register_entry`
- **Label:** `decision register entry` (alt: `DEC-NNN`)
- **Upper class:** `upper.WorkItem`
- **Definition:** Governance decision record in `planning/decision-register.json` with status `proposed`, `accepted`, `superseded`, or `rejected`, `evidence` pointers, and `acceptance_requirement`. Kept in the planning/governance module outside product/dataset checks.
- **Datatype / Pattern:** `identifier` (`DEC-\d{3}`)
- **Cite:** [`docs/GOVERNANCE.md`](docs/GOVERNANCE.md#L113-L134), [`planning/decision-register.json`](planning/decision-register.json#L1-L130)

---

## 3. Ambiguous or Clashing Labels (Disambiguation Table)

| Label | Distinct Meanings in This Repo / Org | Disambiguated Term IDs |
| --- | --- | --- |
| **Benchmark** | (1) Entity `kind: "benchmark"` (an evaluation instrument with scoring protocol); (2) `Evaluation Benchmark` option in `category`; (3) dataset-as-instrument (e.g., GSM8K stored as `dataset.gsm8k` with external runs) | `term.benchmark.suite`, `term.dataset.category`, `term.benchmark.run` |
| **Version** | (1) Publisher label or immutable host revision (`dataset.<slug>@<label>`); (2) the evidence for that marker (`identity_evidence`); (3) `schema_version` (`0.1.0` / `1.0.0`); (4) governance/charter doc version | `term.dataset.version`, `term.dataset.identity_evidence` (schema/doc versions are separate metadata) |
| **Source** | (1) Cited evidence artifact (`source.<slug>`); (2) discovery source class (`Academic and preprint`, etc.); (3) upstream provider/origin in other org repos | `term.evidence.source` |
| **Publisher** | (1) Dataset/benchmark issuer (`publisher.name`, `publisher.source_id`), alongside `maintainers` and `hosts`; (2) source document publisher (`sources[].publisher`); (3) `external_ids[].issuer` | `term.dataset.party_role`, `term.evidence.source`, `term.identifier.external_id` |
| **Split / Subset / Config** | (1) Named partition inside exactly one version (`split_id`); (2) version-contained publisher selection (`subset_id`) or configuration (`config_id`); (3) standalone derived release with its own `dataset.<slug>` and `subset_of` edge | `term.dataset.split`, `term.dataset.subset`, `term.dataset.config` vs `term.dataset.dataset` + `term.dataset.relationship` |
| **Status / State** | Five separate state machines: `publication_state`, `rights_status`, Project `Status`, decision `status`, and `Acceptance Status` | `term.publication.state`, `term.rights.status`, `term.review.outcome`, `term.work.decision_register_entry` |
| **Review / Reviewed** | (1) Record review `kind` (`rights`, `editorial`, `evidence`); (2) boolean `permissions[].reviewed`; (3) PR independent review (analysis vs human approval) | `term.review.kind`, `term.rights.decision`, `term.role.decision_role` |
| **License vs Rights vs Consent** | Publicly accessible != permitted; license text != per-use permission decision != participant consent/opt-out | `term.license.terms`, `term.rights.status`, `term.rights.decision`, `term.rights.consent` |
| **Restricted** | (1) `access_classification: "Restricted/Sensitive"`; (2) `rights_status: "Restricted"` | `term.rights.access_classification`, `term.rights.status` |
| **Withdrawn vs Withheld** | `withheld` = rejected before release (never released); `withdrawn` = dated takedown with tombstone and non-reused ID | `term.publication.state`, `term.integrity.withdrawal` |
| **Not Assessed / Not Applicable / Unknown / `null`** | `Not Assessed` = pending evaluation; `Not Applicable` = process item; `unknown` / `null` = unstated or uncounted (never `0` or `false`) | `term.status.unknown` |
| **Size** | `splits[].size` (`{value: number|null, unit}`) is a reported amount in a controlled unit: counts, durations or storage units (decimal and binary kept apart). It is not `term.model.parameters` (`parameter count`) | `term.dataset.split_size` |
| **Format** | `versions[].formats` (e.g., `["jsonl"]`) are dataset distribution file formats, distinct from `term.model.format` (model weight serialization) | `term.dataset.distribution_format` (kept separate from `term.model.format`) |

---

## 4. Enumerations & Units Summary

- **Dates:** ISO 8601 `YYYY-MM-DD` (`released_on`, `accessed_on`, `announced_on`, `reviewed_on`, `proposed_on`, `accepted_on`). Catalog validation runs `json_registry.validate`, which checks the schema date format of withdrawal `announced_on` and planning `proposed_on`/`accepted_on`. `validate_catalog.py` directly rejects future `sources[].accessed_on` and `versions[].released_on`. During catalog validation, `reviewlib` rejects future `reviews[].reviewed_on`. During planning validation, it rejects future `accepted_on` and `accepted_on` before `proposed_on`. It does not reject `proposed_on` solely for being in the future.
- **Split size units:** a controlled `unit` in schema `0.1.0` (e.g., `"examples"` in [`examples/synthetic-dataset-record.json`](examples/synthetic-dataset-record.json#L20)). Counts require whole numbers; durations and storage units accept fractions. Unknown size is `null`, never `0`.
- **ID patterns (`schemas/dataset-record.schema.json`):**
  - `record_id`: `(dataset|benchmark)\.[a-z0-9][a-z0-9._-]*`
  - `version_id`: `(dataset|benchmark)\.[a-z0-9][a-z0-9._-]*@[A-Za-z0-9._+-]+`
  - `split_id`: `[a-z0-9][a-z0-9._-]*`
  - `source_id`: `source\.[a-z0-9][a-z0-9._-]*`
- **Closed enums in `schemas/dataset-record.schema.json`:**
  - `kind`: `dataset`, `benchmark`
  - `external_ids[].kind`: `doi`, `host_id`, `arxiv`, `url`, `other`
  - `versions[].formats`: `json`, `jsonl`, `csv`, `tsv`, `parquet`, `arrow`, `txt`, `xml`, `html`, `jpeg`, `png`, `tiff`, `webp`, `gif`, `mp4`, `webm`, `wav`, `flac`, `mp3`, `ogg`, `hdf5`, `npy`, `npz`, `tfrecord`, `protobuf`, `sqlite`, `rdf`, `zip`, `tar`, `gzip`, `other`, `unknown`
  - `versions[].splits[].size.unit`: `examples`, `records`, `rows`, `documents`, `tokens`, `images`, `frames`, `clips`, `utterances`, `speakers`, `bytes`, `nodes`, `edges`, `pairs`, `trajectories`, `episodes`, `seconds`, `milliseconds`, `hours`, `kilobytes`, `megabytes`, `gigabytes`, `kibibytes`, `mebibytes`, `gibibytes`, `other`, `unknown`
  - `versions[].identity_evidence.kind`: `publisher_version`, `immutable_host_revision`
  - `rights.permissions[].use`: `training`, `evaluation`, `commercial`, `redistribution`, `derivatives`, `metadata_display`
  - `rights.permissions[].decision`: `allowed`, `conditional`, `prohibited`, `unknown`
  - `relationships[].predicate`: `derived_from`, `subset_of`, `superseded_by`, `translated_from`, `mirrors`, `evaluates_with`
  - `sources[].role`: `publisher_page`, `dataset_card`, `paper`, `license_text`, `terms_of_use`, `notice`, `host_page`
  - `publication_state`: `candidate`, `withheld`, `eligible`, `published`, `withdrawn`
  - `reviews[].kind`: `rights`, `editorial`, `evidence`
  - `reviews[].decision`: `accepted`, `changes_requested`
- **Controlled Project lists (`planning/project-backlog.json` & `docs/TAXONOMY.md`):** `Dataset Modality`, `Dataset Category`, `Access Classification`, `License/Rights Status`, `Evidence Confidence`, `Source Freshness`, `Dependency Status`, `Release Phase`, `Acceptance Status`.
