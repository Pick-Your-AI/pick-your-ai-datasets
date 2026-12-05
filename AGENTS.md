# Datasets contributor and agent instructions

Before changing files, read:
- `CONTRIBUTING.md`
- `docs/charter.md`
- `docs/RESEARCH_METHOD.md`
- `docs/SOURCE_RIGHTS.md`
- `docs/PUBLICATION_POLICY.md`
- the applicable issue

Follow the current [organization rules](https://github.com/Pick-Your-AI/.github/blob/main/CONTRIBUTING.md).

## Scope and authority

- This repository researches dataset and benchmark metadata. It does not authorize downloading, hosting or redistributing datasets. It does not authorize running benchmarks, paid compute, or contacting dataset authors.
- Preserve existing owners. T5 training-dataset research (research #32) and T6 evaluation research (research #36) keep their decision rules. The frozen T0–T6 builder contract changes only through its owning process.
- Inspect current issues, pull requests, native parents, blockers, assignees, Project fields and comments before any remote change. Preserve concurrent human triage. Never assign someone who has not agreed to the work.
- Stable `DATA-*` identifiers are independent of GitHub issue numbers. Read actual issue numbers back from GitHub.

## Evidence integrity

- Never invent dataset names, versions, licenses, sizes, splits, consent statements, checksums, benchmark scores or access grants.
- A dataset, each of its versions, its splits, a benchmark, a benchmark run and a benchmark result are distinct identities.
- Record unknowns explicitly. Missing evidence is not evidence of absence, and an unknown size is never zero.
- Public accessibility is not a license. A license is not consent, and a checksum is not a redistribution grant.
- Never commit dataset contents, samples, personal data, credentials or restricted material. Synthetic fixtures belong in `examples/` or `tests/` and must say so.

## Validation and delivery

Run the four commands in `README.md#validate` and report actual results.

Edit `planning/project-backlog.json`, then run `python3 scripts/render_docs.py`. Never hand-edit generated files.

Use a `contrib/` branch and a pull request. An agent or bot review is analysis, not the required approval from someone other than the author. Do not bypass review, rulesets or required checks.

## Automated review

Pullfrog reviews every pull request and every new issue in this repo, running
`deepseek-v4.1-flash-fast` through the Coral Bricks gateway. Two workflows:
`.github/workflows/pullfrog-review.yml` for pull requests and
`.github/workflows/pullfrog-issue-review.yml` for issues. Both post as `pullfrog[bot]`.

**Both reviewers are advisory.** Neither is a required check and neither blocks a merge.
Their threads still get resolved, but nobody waits on them and nobody has to act on a
finding.

Add the `no-review` label to a pull request or an issue to skip it. Pullfrog reviews a
pull request once, when it opens or becomes ready for review, so pushing a fix does not
trigger another round.

### Handling review feedback

1. Poll the pull request for new reviewer comments.
2. For each finding, decide whether it is real and in scope. Fix it if so. If it is not,
   say why in a reply (wrong, out of scope, or already handled) and move on.
3. Commit the fix and push.
4. Reply on the thread naming what changed (for example `fixed in <sha>`), or give the
   reason you are declining, then resolve the thread either way.

On issues, Pullfrog posts at most one comment, and only when something would change what
a maintainer does next. Most issues get no comment at all. It never labels, closes or
edits an issue, so there is nothing to resolve there.
