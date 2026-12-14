"""Lead-only observations under the session lock. Nothing here grants permission."""
import re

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


def record(state, revision, action, key, values):
    if state.get("held") or (state["revision"] != revision and action != "finish"):
        raise ValueError("paused or stale assignment")
    if state["phase"] not in {"spec", "plan", "build", "verify", "shipped"}:
        raise ValueError("inactive session")
    if not LABEL.fullmatch(key) or len(values) > 16 or not all(map(LABEL.fullmatch, values)):
        raise ValueError("expected bounded resource identifiers")
    log = state.setdefault("coordination", {"active": {}, "closed": {}, "attempts": {},
                                            "limits": {"pr": 0, "review": 0}, "checks": {}})
    active = log["active"]
    if action == "assign":
        if not values or key in active or key in log["closed"] or len(active) >= 4 or len(log["closed"]) >= 128:
            raise ValueError("expected a fresh assignment within capacity")
        if any(set(values).intersection(job["resources"]) for job in active.values()):
            raise ValueError("resource already assigned")
        active[key] = {"revision": revision, "resources": values}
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
            raise ValueError("no matching lead evidence")
        if key not in checks and len(checks) >= 128:
            raise ValueError("check capacity exceeded")
        checks[key] = evidence
    else:
        raise ValueError("unknown coordination action")
