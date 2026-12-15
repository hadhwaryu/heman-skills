"""Lead-only observations under the session lock. Nothing here grants permission."""
import re
from time import time

LABEL = re.compile(r"[a-z0-9][a-z0-9_.-]{0,63}")
SHA = re.compile(r"[a-f0-9]{40}(?:[a-f0-9]{24})?")


def valid_result(state, revision, key):
    """Assignment revisions survive only documented, unrelated decisions."""
    job = state.get("coordination", {}).get("active", {}).get(key)
    if not job or revision not in (job["revision"], state["revision"]):
        return False
    if job["revision"] == state["revision"]:
        return True
    history = state.get("decisions", [])
    if len(history) != state["revision"] - 1:
        return False
    for event in history[job["revision"] - 1:]:
        if event["action"] == "hold":
            return False
        if event["action"] == "narrow" and key in event.get("affected", [key]):
            return False
    return True


def worker_details(state):
    """Summarize active assignments without changing ownership or inferring progress."""
    now = int(time())

    def age(stamp):
        return now - stamp if type(stamp) is int and 0 <= stamp <= now else None

    details = {}
    for key, job in state.get("coordination", {}).get("active", {}).items():
        stale = not valid_result(state, state["revision"], key)
        idle = age(job.get("last_progress_at"))
        details[key] = {
            "elapsed_seconds": age(job.get("assigned_at")),
            "idle_seconds": idle,
            "stale": stale,
            "attention": stale or (idle is not None and idle >= 300),
        }
    return details


def ledger(state):
    return state.setdefault("coordination", {"active": {}, "closed": {}, "attempts": {},
                                             "limits": {"pr": 0, "review": 0}, "checks": {}})


def reserved_fix(state, candidate):
    """Operator attempts retain the exact SHA across labels and cancellation."""
    attempts = state.get("coordination", {}).get("attempts", {})
    return any(item["approach"] == candidate and "pr" in item["budgets"]
               for history in attempts.values() for item in history)


def migrate_limits(state, args):
    # Pre-402 writers did not enforce a reservation for each replacement.
    # Only verified historical totals supplied at migration can restore capacity.
    log = ledger(state)
    limits = log["limits"]
    counts = {"pr": args.pr_used, "review": args.review_used}
    if all(value is None for value in counts.values()):
        counts = {"pr": 3, "review": 3}
    for name, count in counts.items():
        recorded = sum(name in attempt["budgets"] for history in log["attempts"].values()
                       for attempt in history)
        if (type(count) is not int or type(limits[name]) is not int
                or not 0 <= limits[name] <= count <= 3 or recorded > count):
            raise ValueError("supply both prior totals without reducing recorded attempts")
    limits.update(counts)
    state.pop("lead_retry", None)


def suite_after_notes(state):
    """Return a prior suite eligible for explicit confirmation, never a grant."""
    check = state.get("coordination", {}).get("checks", {}).get("suite")
    history = state.get("decisions", [])
    if (state.get("phase") != "verify" or state.get("verified") is not True
            or not isinstance(check, list) or len(check) != 5
            or type(check[0]) is not int or not 1 <= check[0] < state["revision"]
            or check[1] != state.get("base_branch") or len(history) != state["revision"] - 1
            or not all(isinstance(value, str) for value in check[2:])
            or not SHA.fullmatch(check[2]) or not SHA.fullmatch(check[3])
            or not LABEL.fullmatch(check[4])):
        return None
    if all(event["action"] == "note" for event in history[check[0] - 1:]):
        return check[2:]
    return None


def record(state, revision, action, key, values):
    if (state.get("held") and action != "stop") or (state["revision"] != revision and action != "finish"):
        raise ValueError("paused or stale assignment")
    if state["phase"] not in {"spec", "plan", "build", "verify", "shipped"}:
        raise ValueError("inactive session")
    if not LABEL.fullmatch(key) or len(values) > 16 or not all(map(LABEL.fullmatch, values)):
        raise ValueError("expected bounded resource identifiers")
    log = ledger(state)
    active = log["active"]
    if action == "assign":
        if not values or key in active or key in log["closed"] or len(active) >= 4 or len(log["closed"]) >= 128:
            raise ValueError("expected a fresh assignment within capacity")
        if any(set(values).intersection(job["resources"]) for job in active.values()):
            raise ValueError("resource already assigned")
        now = int(time())
        active[key] = {"revision": revision, "resources": values,
                       "assigned_at": now, "last_progress_at": now}
    elif action == "progress":
        if values or not valid_result(state, revision, key):
            raise ValueError("unknown assignment or stale progress")
        active[key]["last_progress_at"] = int(time())
    elif action in ("finish", "stop"):
        if values or key not in active or (action == "finish" and not valid_result(state, revision, key)):
            raise ValueError("unknown assignment or stale result")
        log["closed"][key] = {**active.pop(key), "outcome": action}
    elif action == "retry":
        attempts = log["attempts"]
        previous = attempts.get(key, [])
        limits = log["limits"]
        budgets = set(values[1:])
        if state.get("pr"):
            budgets.add("pr")
        if not values or len(values) > 3 or not budgets <= limits.keys():
            raise ValueError("expected an approach and optional review/pr budgets")
        if (len(previous) >= 3 or any(item["approach"] == values[0] for item in previous)
                or any(limits[name] >= 3 for name in budgets)
                or (key not in attempts and len(attempts) >= 128)):
            raise ValueError("duplicate approach or retry budget exhausted")
        for name in budgets:
            limits[name] += 1
        attempts.setdefault(key, []).append({"approach": values[0], "budgets": sorted(budgets)})
    elif action in ("verified", "reuse"):
        if len(values) != 3 or not all(map(SHA.fullmatch, values[:2])):
            raise ValueError("expected base, candidate and environment")
        checks = log["checks"]
        evidence = [revision, state.get("base_branch"), *values]
        if action == "reuse" and checks.get(key) != evidence:
            if key != "suite" or suite_after_notes(state) != values:
                raise ValueError("no matching lead evidence")
        if key not in checks and len(checks) >= 128:
            raise ValueError("check capacity exceeded")
        checks[key] = evidence
    else:
        raise ValueError("unknown coordination action")
