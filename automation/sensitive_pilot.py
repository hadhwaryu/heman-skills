"""Disposable README pilot only. Never install beside the production operator."""
import re
from pathlib import Path

if __package__:
    from . import owner_sensitive as consent
else:
    import owner_sensitive as consent

ROOT = Path("/etc/heman-sensitive-pilot")
REPO = "hadhwaryu/heman-personal-merge-pilot"
PREFIX = "owner-sensitive-pilot-v1 "
SCOPE = PREFIX + "Qualify synthetic README fixture in pilot 1496609423"


def proposal(grant):
    session, base = grant["session"], grant["base_commit"]
    consent.require(grant["repository"] == REPO and grant["scope"] == SCOPE
                    and re.fullmatch("[a-f0-9]{32}", session)
                    and re.fullmatch("[a-f0-9]{40}", base))
    payload = dict({k: grant[k] for k in consent.FIELDS}, paths=["README.md"])
    consent.validate(payload.copy(), grant, REPO, session, base, required_prefix=PREFIX)
    return payload


def authorize(grant):
    expected = proposal(grant)
    record = ROOT / (grant["session"] + ".json")
    signed = consent.read_signed(record, "heman-sensitive-pilot-v1")
    consent.require(signed == expected)
    consent.validate(signed, grant, REPO, grant["session"], grant["base_commit"],
                     required_prefix=PREFIX)


def check_candidate(grant, state, job):
    authorize(grant)
    consent.require(state["id"] == job["session"] == grant["session"]
                    and state["phase"] == "shipped" and state["branch"] == job["branch"]
                    and grant["base_commit"] == job["base"] and job["repository"] == REPO
                    and grant["pull_request"] == state["pr"] == dict(
                        number=job["number"], head=job["head"], repository=REPO)
                    and job["verdict"] == "Approve" and job["expires"] == grant["expires_at"])
    consent.review(grant, state, job["head"], job["tree"], job["reviewer"], {"README.md"})
