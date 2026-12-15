"""Run beside the staged production operator and its test_prodgate fixtures."""
import unittest

import prodgate
import routine
from test_prodgate import evidence, F, T, U, C, P, V


class Sensitive(unittest.TestCase):
    def test_gate(self):
        path = "src/auth.ts"
        for final in (False, True):
            job, data = evidence(final)
            job["kind"] = "application"
            data[F][0]["filename"] = path
            for tree in (U, T):
                key = "/git/trees/" + tree
                data[key]["tree"][0]["path"] = path
                data[key + "?recursive=1"] = data[key]
            self.assertFalse(routine.eligible(job["repo"], path, set()))
            with self.assertRaises(ValueError):
                prodgate.check(job, data.__getitem__, final)
            for allowed in ({path}, {"src/other.ts"}, set()):
                if allowed == {path}:
                    self.assertTrue(prodgate.check(job, data.__getitem__, final, owner_paths=allowed))
                else:
                    with self.assertRaises(ValueError):
                        prodgate.check(job, data.__getitem__, final, owner_paths=allowed)
            for row, key, bad in [(data[P]["base"], "ref", "other"),
                                  (data[C]["check_runs"][0], "conclusion", "failure"),
                                  (data, V, [] if final else [{}]),
                                  (data[F][0], "sha", "2"*40)]:
                old = row[key]
                row[key] = bad
                with self.assertRaises(ValueError):
                    prodgate.check(job, data.__getitem__, final, owner_paths={path})
                row[key] = old


    def test_attest_and_recheck(self):
        import json
        import sys
        import tempfile
        import time
        from pathlib import Path
        from types import SimpleNamespace
        from unittest.mock import patch
        from test_prodgate import B, H, R, T

        import owner_sensitive

        session = "1" * 32
        now = int(time.time())
        grant = dict(repository=R, session=session, base_branch="main", base_commit=B,
                     scope="owner-sensitive-v1 Update login", mode="autonomous",
                     operations=["merge-request", "publish", "remediate"], eligible_merge=True,
                     issued_at=now - 1, expires_at=now + 300)
        state = dict(workspace=str(Path.cwd()), verified=True, held=False, revision=1,
                     phase="verify", branch="feat/login",
                     coordination={"checks": {"suite": [1, "main", B, H, "test"]}})
        args = ["engineering-portfolio", session, "0", B, H, T, "independent"]
        profile = dict(repo=R, app_id=6219893, reviewer_id=369138152)
        config = SimpleNamespace(gh=lambda *a: {"object": {"sha": B}}, verify=None, g=prodgate)
        auth = SimpleNamespace(identity=None, api=None)

        def read(cmd, **kw):
            if cmd[0] == "/usr/bin/ssh-keygen":
                return
            return SimpleNamespace(stdout=json.dumps(state if cmd[3] == "status" else grant))

        with tempfile.TemporaryDirectory() as tmp, patch.dict(sys.modules, config=config, auth=auth):
            import deliver
            root = Path(tmp)
            (root / "engineering-portfolio.config").write_text(json.dumps(profile))
            directory = root / "engineering-portfolio"
            directory.mkdir()
            signed = directory / (session + ".json")
            signed.write_text(json.dumps(dict(grant, paths=["src/auth.ts"])))
            with (patch.object(deliver, "D", root), patch.object(owner_sensitive, "ROOT", root),
                  patch.object(deliver.subprocess, "run", read), patch.object(routine, "local_check") as local):
                with self.assertRaises((ValueError, OSError)):
                    deliver.run(["verify-sensitive", *args])
                deliver.run(["attest-sensitive", *args])
                local.assert_called_with(R, B, H, T, prodgate.DOCS, {"src/auth.ts"})
                deliver.run(["verify-sensitive", *args])
                with self.assertRaises(ValueError):
                    deliver.run(["verify-sensitive", *args[:-1], "someone-else"])
                signed.unlink()
                with self.assertRaises(OSError):
                    deliver.run(["verify-sensitive", *args])


if __name__ == "__main__":
    unittest.main()
