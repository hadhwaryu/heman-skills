from automation.merge_target import matches_target

HEAD = "a" * 40
BASE = "b" * 40
GRANT = {"repository_id": 17, "number": 1, "base_ref": "main", "base_sha": BASE,
         "head_ref": "fix/docs", "head_sha": HEAD}
PR = {"state": "open", "draft": False, "number": 1,
      "head": {"repo": {"id": 17}, "ref": "fix/docs", "sha": HEAD},
      "base": {"repo": {"id": 17}, "ref": "main", "sha": BASE}}


def test_same_commit_on_different_branch_is_not_the_authorized_destination():
    assert matches_target(GRANT, PR)
    assert not matches_target(GRANT, PR | {"base": PR["base"] | {"ref": "alternate"}})


def test_wrong_head_fork_draft_or_missing_evidence_is_denied():
    assert not matches_target(GRANT, PR | {"head": PR["head"] | {"sha": BASE}})
    assert not matches_target(GRANT, PR | {"head": PR["head"] | {"repo": {"id": 18}}})
    assert not matches_target(GRANT, PR | {"draft": True})
    assert not matches_target(GRANT, {})
