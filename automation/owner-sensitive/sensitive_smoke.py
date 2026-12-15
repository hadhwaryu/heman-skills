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
                state["phase"] = "shipped"
                grant["pull_request"] = dict(repository=R, number=7, head=H)
                with patch.object(prodgate, "check", side_effect=AssertionError("reached provider")):
                    for mode in ("check", "deliver", "check-app", "deliver-app"):
                        with self.assertRaisesRegex(ValueError, "route mismatch"):
                            deliver.run([mode, args[0], session, "7", *args[3:]])
                state["phase"] = "verify"
                grant.pop("pull_request")
                signed.unlink()
                with self.assertRaises(OSError):
                    deliver.run(["verify-sensitive", *args])



    def test_delivery(self):
        for scenario in ("success", "withdraw", "uncounted", "duplicate", "docs"):
            with self.subTest(scenario=scenario):
                self.exercise(scenario)

    def exercise(self, scenario):
        import json
        import sys
        import tempfile
        import time
        from contextlib import nullcontext
        from pathlib import Path
        from types import SimpleNamespace
        from unittest.mock import patch
        from test_prodgate import B, H, R
        import owner_sensitive

        session = "1" * 32
        now = int(time.time())
        grant = dict(repository=R, session=session, base_branch="main", base_commit=B,
                     scope="owner-sensitive-v1 Update login", mode="autonomous",
                     operations=["merge-request", "publish", "remediate"], eligible_merge=True,
                     issued_at=now - 1, expires_at=now + 300)
        state = dict(workspace=str(Path.cwd()), verified=True, held=False, revision=1,
                     phase="verify", branch="update/foo",
                     coordination={"checks": {"suite": [1, "main", B, H, "test"]}})
        args = ["engineering-portfolio", session, "0", B, H, T, "independent"]
        profile, data = evidence()
        profile.update(app_id=6219893, reviewer_id=369138152, supplement=23)
        data["/rulesets/23"] = {}
        if scenario != "docs":
            data[F][0]["filename"] = "src/auth.ts"
            for tree in (U, T):
                key = "/git/trees/" + tree
                data[key]["tree"][0]["path"] = "src/auth.ts"
                data[key + "?recursive=1"] = data[key]
        data[P + "/reviews"] = data[V]
        writes = []

        def gh(*command):
            if command[0] == "pr":
                if scenario == "uncounted":
                    return {"reviewDecision": "REVIEW_REQUIRED"}
                return dict(reviewDecision="APPROVED", mergeStateStatus="CLEAN",
                            baseRefOid=B, headRefOid=H)
            return data[command[1].removeprefix("repos/" + R)]

        def api(path, role, method, body):
            writes.append((role, method))
            if path.endswith("/reviews"):
                row = dict(body, id=9, state="APPROVED", user=dict(type="Bot", id=369138152))
                data[V].append(row)
                if scenario == "withdraw":
                    signed.unlink()
                return row
            if path.endswith("/check-runs"):
                row = dict(body, id=10, app=dict(id=6219893))
                data[C]["check_runs"].append(row)
                data[C]["total_count"] += 1
                data[P]["mergeable_state"] = "clean"
                return row
            self.assertEqual(path, "repos/" + R + P + "/merge")
            self.assertEqual(body, dict(sha=H, merge_method="squash"))
            sha = "1" * 40
            data[P].update(merged=True, merge_commit_sha=sha, merged_by=dict(id=369138438))
            data["/git/commits/" + sha] = dict(parents=[dict(sha=B)], tree=dict(sha=T))
            data["/git/ref/heads/main"]["object"]["sha"] = sha
            return dict(merged=True, sha=sha)

        def read(cmd, **kw):
            if cmd[0] == "/usr/bin/ssh-keygen":
                return
            return SimpleNamespace(stdout=json.dumps(state if cmd[3] == "status" else grant))

        config = SimpleNamespace(gh=gh, verify=lambda *a: None, g=prodgate)
        auth = SimpleNamespace(identity=lambda role, *a: nullcontext(role), api=api)
        with tempfile.TemporaryDirectory() as tmp, patch.dict(sys.modules, config=config, auth=auth):
            import deliver
            root = Path(tmp)
            (root / "engineering-portfolio.config").write_text(json.dumps(profile))
            directory = root / "engineering-portfolio"
            directory.mkdir()
            signed = directory / (session + ".json")
            signed.write_text(json.dumps(dict(grant, paths=["src/auth.ts"])))
            with (patch.object(deliver, "D", root), patch.object(owner_sensitive, "ROOT", root),
                  patch.object(deliver.subprocess, "run", read), patch.object(routine, "local_check"),
                  patch.object(time, "sleep")):
                if scenario == "docs":
                    signed.unlink()
                else:
                    deliver.run(["attest-sensitive", *args])
                state["phase"] = "shipped"
                grant["pull_request"] = dict(repository=R, number=7, head=H)
                args[2] = "7"
                if scenario == "docs":
                    with self.assertRaisesRegex(ValueError, "route mismatch"):
                        deliver.run(["deliver", *args])
                    self.assertEqual(writes, [])
                    return
                deliver.run(["check-sensitive", *args])
                self.assertEqual(writes, [])
                if scenario == "duplicate":
                    (root / ("started-" + H)).touch()
                receipt = root / ("verified-" + H)
                if scenario == "success":
                    deliver.run(["deliver-sensitive", *args])
                    self.assertEqual(json.loads(receipt.read_text())["merge"], "1" * 40)
                    self.assertEqual(writes, [("review", "POST")] * 2 + [("merge", "PUT")])
                else:
                    error, count = {"withdraw": (FileNotFoundError, 1), "uncounted": (ValueError, 2),
                                    "duplicate": (FileExistsError, 0)}[scenario]
                    with self.assertRaises(error):
                        deliver.run(["deliver-sensitive", *args])
                    self.assertFalse(receipt.exists())
                    self.assertEqual(writes, [("review", "POST")] * count)


class NativeHotkeys(unittest.TestCase):
    def test_signed_whisper_only(self):
        repo = "hadhwaryu/heman-whisper"
        for path in ("src-tauri/src/shortcut/native_keys.rs",
                     "src-tauri/src/shortcut/native_keys/finish.rs",
                     "src-tauri/src/transcription_coordinator.rs"):
            self.assertTrue(routine.eligible(repo, path, set(), {path}))
            self.assertFalse(routine.eligible(repo, path, set()))
            self.assertFalse(routine.eligible(repo, path, set(), {"other"}))
            self.assertFalse(routine.eligible("hadhwaryu/claimiq", path, set(), {path}))
        for path in ("src-tauri/src/shortcut/other.rs", "src-tauri/src/shortcut/native_keys/other.rs"):
            self.assertFalse(routine.eligible(repo, path, set(), {path}))

    def test_companion(self):
        coordinator = "src-tauri/src/transcription_coordinator.rs"
        with self.assertRaises(ValueError):
            routine.check_companion({coordinator})
        routine.check_companion({coordinator, "src-tauri/src/shortcut/native_keys.rs"})


if __name__ == "__main__":
    unittest.main()
