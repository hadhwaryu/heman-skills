"""Exercise only a disposable patched pilot with synthetic identities and REST data."""
import json
import sys
import tempfile
import time
import unittest
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import sensitive_pilot as pilot


class Worker(unittest.TestCase):
    def test_delivery_boundaries(self):
        for case in ("check", "success", "withdraw", "duplicate", "late"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                self.exercise(Path(tmp), case)

    def exercise(self, directory, case):
        repo = pilot.REPO
        root = "repos/" + repo
        head, base, tree, blob, merged = (c * 40 for c in "abcde")
        now = int(time.time())
        pr = dict(repository=repo, number=3, head=head)
        grant = dict(repository=repo, session="f"*32, base_branch="main", base_commit=base,
                     mode="autonomous", operations=["publish", "remediate", "merge-request"],
                     eligible_merge=True, scope=pilot.SCOPE, issued_at=now, expires_at=now+900,
                     pull_request=pr)
        state = dict(id=grant["session"], phase="shipped", pr=pr, revision=1, held=False,
                     verified=True, branch="update/fixture",
                     coordination={"checks": {"suite": [1, "main", base, head, "tests"]}})
        candidate = dict(pr, session=state["id"], branch=state["branch"], base=base, tree=tree,
                         blob=blob, expires=now+900, reviewer="independent", verdict="Approve")
        record = directory / (state["id"] + ".json")
        record.write_text(json.dumps(pilot.proposal(grant)))
        reviews, writes = [], []
        ref = {"sha": base}
        pull = dict(number=3, state="open", draft=False, auto_merge=None, changed_files=1,
                    user=dict(login="hadhwaryu"),
                    base=dict(repo=dict(id=1496609423), sha=base, ref="main"),
                    head=dict(repo=dict(id=1496609423), sha=head, ref=state["branch"]))
        data = {"/pulls/3": pull, "/pulls?per_page=100": [pull],
                "/collaborators?per_page=100": [dict(login="hadhwaryu", role_name="admin")],
                "/git/ref/heads/main": dict(object=ref), "/git/commits/"+head: dict(tree=dict(sha=tree)),
                "/git/trees/"+tree: dict(tree=[dict(path="README.md", sha=blob)]),
                "/pulls/3/reviews?per_page=100": reviews, "/commits/"+head+"/check-runs": dict(total_count=0)}

        def session(args, **kwargs):
            if args[0] == "/usr/bin/ssh-keygen":
                self.assertIn("heman-sensitive-pilot-v1", args)
                return
            return SimpleNamespace(stdout=json.dumps({"check-delivery": grant, "status": state}[args[3]]))

        def api(path, token, method, body):
            writes.append(method)
            if (case, len(writes)) in {("withdraw", 1), ("late", 3)}:
                record.unlink()
            if path == root + "/check-runs":
                return dict(app=dict(id=6214458))
            if path == root + "/pulls/3/reviews":
                reviews.append(dict(user=dict(id=369062465, type="Bot"), state="APPROVED",
                                    commit_id=head, body=body["body"]))
                return reviews[0]
            self.assertEqual(path, root + "/pulls/3/merge")
            ref["sha"] = merged
            return merged

        def merge(grant, read, submit):
            return submit(root + "/pulls/3/merge", dict(sha=head, merge_method="squash"))

        auth = SimpleNamespace(D=directory, repo=repo, root=root, api=api, identity=nullcontext)
        counted = dict(reviewDecision="APPROVED", mergeStateStatus="CLEAN", baseRefOid=base, headRefOid=head)
        with patch.dict(sys.modules, {"auth": auth}), patch.object(pilot, "ROOT", directory):
            sys.modules.pop("job", None)
            import job
            with (patch("subprocess.run", session),
                  patch.object(job, "read", lambda path: data[path.removeprefix(root)]),
                  patch.object(job, "gh", return_value=counted),
                  patch.object(job.gate, "_protected", return_value=True),
                  patch.object(job.gate, "_readme_only", return_value=True),
                  patch.object(job.gate, "merge_once", merge),
                  patch.object(sys, "argv", ["job.py", "check"] if case == "check" else ["job.py"])):
                if case == "duplicate":
                    (directory / ("started-" + head)).touch()
                if case == "check":
                    self.assertEqual(job.run(candidate), "preflight")
                    self.assertFalse((directory / ("started-" + head)).exists())
                elif case == "success":
                    self.assertEqual(job.run(candidate)["merge_sha"], merged)
                else:
                    with self.assertRaises(FileExistsError if case == "duplicate" else FileNotFoundError):
                        job.run(candidate)
                expected = {"success": 4, "withdraw": 1, "late": 3}.get(case, 0)
                self.assertEqual(writes, ["POST", "POST", "POST", "PUT"][:expected])
                self.assertEqual((directory / ("attempt-" + head)).exists(), case == "success")
