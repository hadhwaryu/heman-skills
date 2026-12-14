"""Exercise time-based worker hints without sleeping or running agents."""
import sys
from copy import deepcopy
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/heman-dev/scripts"))
import coordination


@pytest.fixture
def job(monkeypatch):
    clock = [1000]
    monkeypatch.setattr(coordination, "time", lambda: clock[0], raising=False)
    state = {"revision": 1, "phase": "build"}
    coordination.record(state, 1, "assign", "ui", ["form"])
    return state, clock


def test_idle_warning_preserves_ownership_and_progress_resets_only_idle(job):
    state, clock = job
    worker = state["coordination"]["active"]["ui"]
    assert worker["assigned_at"] == worker["last_progress_at"] == 1000
    before = deepcopy(state)
    clock[0] += 299
    assert not coordination.worker_details(state)["ui"]["attention"]
    clock[0] += 1
    assert coordination.worker_details(state)["ui"] == {
        "elapsed_seconds": 300, "idle_seconds": 300, "stale": False, "attention": True,
    }
    assert state == before
    with pytest.raises(ValueError, match="resource already assigned"):
        coordination.record(state, 1, "assign", "other", ["form"])
    coordination.record(state, 1, "progress", "ui", [])
    clock[0] += 5
    assert coordination.worker_details(state)["ui"] == {
        "elapsed_seconds": 305, "idle_seconds": 5, "stale": False, "attention": False,
    }
    coordination.record(state, 1, "finish", "ui", [])
    assert coordination.worker_details(state) == {}


def test_progress_requires_current_revision_and_valid_active_worker(job):
    state, clock = job
    clock[0] += 10
    state.update(revision=2, decisions=[{"action": "note"}])
    coordination.record(state, 2, "progress", "ui", [])
    clock[0] += 20
    for rev, key, values in [(1, "ui", []), (2, "unknown", []), (2, "ui", ["extra"])]:
        with pytest.raises(ValueError):
            coordination.record(state, rev, "progress", key, values)
    state.update(revision=3, held=True)
    state["decisions"].append({"action": "hold"})
    with pytest.raises(ValueError):
        coordination.record(state, 3, "progress", "ui", [])
    state.update(revision=4, held=False)
    state["decisions"].append({"action": "release"})
    with pytest.raises(ValueError):
        coordination.record(state, 4, "progress", "ui", [])
    assert coordination.worker_details(state)["ui"] == {
        "elapsed_seconds": 30, "idle_seconds": 20, "stale": True, "attention": True,
    }


@pytest.mark.parametrize("stamp", [None, True, -1, 1001, "123", {}])
def test_unknown_or_bad_timestamps_cannot_trigger_a_timeout(job, stamp):
    state, _ = job
    worker = state["coordination"]["active"]["ui"]
    for key in ("assigned_at", "last_progress_at"):
        if stamp is None:
            del worker[key]
        else:
            worker[key] = stamp
    assert coordination.worker_details(state)["ui"] == {
        "elapsed_seconds": None, "idle_seconds": None, "stale": False, "attention": False,
    }
    coordination.record(state, 1, "progress", "ui", [])
    assert coordination.worker_details(state)["ui"]["idle_seconds"] == 0
