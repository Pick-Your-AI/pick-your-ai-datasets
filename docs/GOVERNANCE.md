# Governance, roles and decision process

**Branded copies:** [PDF, Word and web page](https://github.com/Pick-Your-AI/Knowledge-Base/tree/main/documents/charters-and-governance/datasets-governance)

Version 0.1.0, proposed under `DATA-01.04`. Until a decision in
[`planning/decision-register.json`](../planning/decision-register.json) accepts this page, it
records a proposal and not established authority.

The organization owner separately adopted the
[vacant-specialty fallback](#vacant-specialties-delegation-and-placeholders).

This page answers three questions: who may do what here, who proposes, reviews and accepts each
kind of decision, and how a decision is recorded so that it can be checked later. It implements
the [organization contribution policy at revision `ce32a4f1f7586886da81b421baefeb15974868bb`](https://github.com/Pick-Your-AI/.github/blob/ce32a4f1f7586886da81b421baefeb15974868bb/CONTRIBUTING.md)
(2026-10-30).

## Access roles

Access roles come from the organization policy. They grant permission to act on files and
pull requests; they do not appoint anyone to decide research questions.

| Access role | Who | Here |
| --- | --- | --- |
| Contributor | Anyone with a GitHub account | Open issues and pull requests from a fork. Propose a record with the proposal form. |
| Early contributor | Members of the organization `early-contributors` team | Push branches under `contrib/`, open issues and pull requests, and review pull requests. Cannot push to `main` or merge. |
| Maintainer | The repository maintainer team | Push any branch and merge approved pull requests. |
| Organization admin | Organization owners | Everything above, including bypassing the review requirement. Reserved for emergencies, and the bypass must be explained in the pull request. |

A team name is not a permission. GitHub team and repository grants remain authoritative, and the
`Research Maintainers` and `Lead Maintainers - Datasets & Benchmarks` teams are the current
organization teams for this area. Membership, team-management status and repository access do not
by themselves establish accepted operational ownership of a work package.

## Decision roles

Decision roles are separate from access roles. Someone may hold merge permission and still not be
the right approver for a decision; conversely, a contributor may propose a decision they cannot
merge.

| Decision role | Filled by |
| --- | --- |
| Proposer | The person, or the agent acting for a person, who writes the decision, its rationale and its evidence. Recorded in `proposed_by`. |
| Independent reviewer | Someone other than the proposer or author, with the subject knowledge the decision needs. May comment and may approve a pull request, but does not set `accepted_by`. |
| Approver | The role named for the decision type below. Record the approver in `accepted_by` with `accepted_on`. The approver must be independent of the proposer and pull request author. |

## Decision types

Each decision type names its proposer, independent reviewer and approver.

| Decision type | Proposer | Independent reviewer | Approver | Approver if specialty is vacant |
| --- | --- | --- | --- | --- |
| Repository charter and scope | Maintainer | Independent research reviewer | Lead maintainer, Datasets & Benchmarks | Organization owner |
| Taxonomy vocabulary, including entity kinds and relationships | Maintainer | Reviewer for each affected workstream | Lead maintainer, Datasets & Benchmarks | Organization owner |
| Inclusion and exclusion rules | Maintainer | Independent research reviewer | Lead maintainer, Datasets & Benchmarks | Organization owner |
| Evidence, rights or publication policy | Maintainer | Independent rights reviewer | Lead maintainer, Datasets & Benchmarks | Organization owner |
| Record admission, `candidate` to `accepted` | The researcher proposing the record | Rights reviewer and evidence reviewer | Lead maintainer, Datasets & Benchmarks | Organization owner |
| Record publication | Maintainer | Rights, editorial and evidence reviewers | Lead maintainer, Datasets & Benchmarks | Organization owner |
| Correction or retraction | Anyone, through the correction form | Independent reviewer of the affected claim | Lead maintainer, Datasets & Benchmarks | Organization owner |
| Governance and process | Maintainer | Independent maintainer | Lead maintainer, Datasets & Benchmarks | Organization owner |
| Emergency or bypass | Any maintainer | Organization admin | Organization admin | Not applicable |

Where a work package names further reviewer roles in its own review requirements, those roles
also apply. This table does not remove a requirement; it names the minimum.

### Vacant specialties, delegation and placeholders

Until the Datasets & Benchmarks lead role is staffed, its gate is **not** met by "any GitHub
approver", and it is never silently assigned to a wider team, a placeholder account or an
automation credential. Record the vacancy and obtain both the organization owner's explicit
consent for the affected decision and independent human review of the exact pull request head.
The owner acts as the scope approver without claiming to be a specialist, and must be independent
of the proposer and PR author. `Research Maintainers` supplies independent evidence review, not
specialty approval by itself. Keep any narrower scope identified by interim Research coverage tied
to its own decision evidence.

When the organization owner is also the proposer or the pull request author, the owner cannot
approve that decision and no other account substitutes for the owner. The decision stays
`proposed` until a separate human organization owner consents, the Datasets & Benchmarks lead
role is staffed and its lead approves, or a later governance decision formally adopts a separate
non-owner delegation. This blocks `DEC-001` through `DEC-005` and `DEC-008`, which
`CompleteDotTech` proposed; `DEC-008` also records the blocker in its `acceptance_requirement`.

The [organization's staffing record](https://github.com/Pick-Your-AI/.github/issues/18) documents
the Datasets & Benchmarks vacancy and interim Research Project administration. The
[owner's adoption of the fallback](https://github.com/Pick-Your-AI/pick-your-ai-datasets/pull/79#pullrequestreview-6163277465)
reserves separate consent for each decision, including `DEC-006` and `DEC-007`. Use the decision
register to track their status and record the actual approval evidence.

## Independent review

An approval satisfies the independent-review requirement only when all of the following hold:

1. The approver is not the author of the pull request and not the proposer of the decision.
2. The approver is a person. An automation account, GitHub App, or a delegate acting for a person
   is analysis, not approval, and cannot satisfy this requirement.
3. The approval was submitted after the most recent push to the branch.

The `Review required: default branch` ruleset requires one approving review and approval after
the most recent push. The offline validator checks that acceptance names an acceptor distinct
from the proposer after identity normalization and gives a date from the proposal date through
today. It rejects recognized automation-account names.

Neither check can prove that a human approved: an automation account writing a review through a
person's credentials looks the same as that person at the API. A green `validate_plan.py` run is
therefore not proof of human approval.

The maintainer verifies the approval on the latest push, the reviewer's human identity and
independence from the PR author and proposer, and the approver's authority for the decision.
Apply any additional reviewer requirements in the work package. Under the vacancy fallback,
`Research Maintainers` may supply independent evidence review and the organization owner supplies
consent for the affected decision.

## Decision register

Decisions live in `planning/decision-register.json` and are validated against
`schemas/planning-decisions.schema.json` by `scripts/validate_plan.py`.

| Field | Meaning |
| --- | --- |
| `id` | `DEC-NNN`, unique and never reused. |
| `title` | One line, stated as the decision, not as the topic. |
| `rationale` | Why this decision, in one or two sentences. |
| `status` | `proposed`, `accepted`, `superseded` or `rejected`. |
| `proposed_on`, `proposed_by` | Date and proposer. |
| `accepted_on`, `accepted_by` | Date and approver, or `null` while proposed. |
| `evidence` | At least one pointer to a public artifact. Paths in this repository or public URLs. |
| `acceptance_requirement` | The gate this decision must clear before `accepted`. |

A decision moves from `proposed` to `accepted` in a later commit that names the approver and the
date, once that approval exists. It is not accepted by the pull request that proposes it, and a
proposed decision that records an acceptor is rejected by the validator.

Superseding a decision adds a new decision and sets `status` to `superseded` on the old one; the
old entry keeps its text. History is not rewritten, and corrections follow the same rule.

## Escalation

Use the organization [escalation guide](https://github.com/Pick-Your-AI/.github/blob/main/docs/governance/ESCALATION.md)
and its [routing policy](https://github.com/Pick-Your-AI/.github/blob/main/governance/escalation-policy.json)
rather than a copied contact list. The order is repository team, repository maintainer, repository
lead maintainer, applicable parent teams, then CompleteDotTech.

Routing identifies a contact for an unresolved decision. It does not grant access, appoint an owner,
authorize publication, or waive a review, evidence or release requirement. Record the disposition at
each level, including roles that are vacant, unresolved or inaccessible, and do not treat a proposed
mapping as an accepted one.

Keep private rosters, snapshots and raw API responses out of this repository and out of public
issues. A public issue carries only the decision needed, the current responsible role, the prior
disposition and the proposed next recipient.

## Changing this page

Governance changes are a decision of their own. Open a pull request that proposes the change, add
the corresponding register entry, and let an independent maintainer approve it. This page and the
register change together; a change to one without the other is incomplete.
