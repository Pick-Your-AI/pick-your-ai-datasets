"""Offline consistency checks for schema-validated review metadata, not human authentication."""
from __future__ import annotations

import datetime as dt
from typing import Final, Literal, TypedDict

AUTOMATION_LOGINS: Final = frozenset({'github-actions', 'dependabot', 'renovate', 'github-actions[bot]'})
AUTOMATION_SUFFIXES: Final = ('[bot]', '-bot', '_bot', '.bot', '-automation', '-agent')
AUTOMATION_PREFIXES: Final = ('bot-', 'bot_', 'automation-')


class ReviewEvent(TypedDict):
    kind: str
    reviewer: str
    decision: Literal['accepted', 'changes_requested']
    reviewed_on: str


class DecisionAcceptance(TypedDict):
    id: str
    status: str
    proposed_by: str
    proposed_on: str
    accepted_by: str | None
    accepted_on: str | None


def normalize_identity(login: str) -> str:
    return login.strip().removeprefix('@').strip().casefold()


def is_automation_account(login: str) -> bool:
    """Apply existing repository naming conventions after identity normalization."""
    name = normalize_identity(login)
    return (name in AUTOMATION_LOGINS
            or name.endswith(AUTOMATION_SUFFIXES)
            or name.startswith(AUTOMATION_PREFIXES))


def record_reviews(reviews: list[ReviewEvent], proposer: str, today: dt.date) -> tuple[set[str], list[str]]:
    """Require independent dated events and unanimity among a role's latest-day events."""
    errors: list[str] = []
    latest: dict[str, tuple[dt.date, set[str]]] = {}
    proposer_id = normalize_identity(proposer)
    if not proposer_id:
        errors.append('proposed_by must name a nonblank proposer')
    for index, review in enumerate(reviews):
        location = f'reviews[{index}]'
        reviewer = normalize_identity(review['reviewer'])
        date = dt.date.fromisoformat(review['reviewed_on'])
        valid = True
        if not reviewer or is_automation_account(reviewer):
            errors.append(location + '.reviewer must name a nonblank, non-automation reviewer')
            valid = False
        if reviewer == proposer_id:
            errors.append(location + ': self-review cannot accept an independent review')
            valid = False
        if date > today:
            errors.append(location + '.reviewed_on must not be a future date')
            valid = False
        previous = latest.get(review['kind'])
        decisions = {review['decision']} if valid else {'invalid'}
        if previous is None or date > previous[0]:
            latest[review['kind']] = (date, decisions)
        elif date == previous[0]:
            previous[1].update(decisions)
    accepted = {kind for kind, (_, decisions) in latest.items() if decisions == {'accepted'}}
    return accepted, errors


def decision_errors(decision: DecisionAcceptance, today: dt.date) -> list[str]:
    """Validate recorded acceptance, including retained historical acceptance metadata."""
    errors: list[str] = []
    proposer = normalize_identity(decision['proposed_by'])
    acceptor = normalize_identity(decision['accepted_by'] or '')
    accepted_on = decision['accepted_on']
    recorded = decision['accepted_by'] is not None or accepted_on is not None
    if not proposer:
        errors.append('proposed_by must name a nonblank proposer')
    if decision['status'] == 'proposed' and recorded:
        errors.append('a proposed decision cannot record acceptance')
    if decision['status'] == 'accepted' or recorded:
        if not acceptor or not accepted_on or acceptor == proposer:
            errors.append('acceptance requires a different, dated acceptor')
        if is_automation_account(acceptor):
            errors.append('an automation account cannot accept a decision')
        if accepted_on:
            accepted_date = dt.date.fromisoformat(accepted_on)
            if accepted_date < dt.date.fromisoformat(decision['proposed_on']) or accepted_date > today:
                errors.append('accepted_on must be on or after proposed_on and not in the future')
    return [f'{decision["id"]}: {error}' for error in errors]
