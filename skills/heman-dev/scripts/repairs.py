"""Record operator repairs under the same writer lock and PR budget as lead fixes."""
import re

import cleanup
from cleanup import github_pr, github_repository
from coordination import record, reserved_fix
from session import check_delivery, git, require_visible_index


def operate(state, args, workspace):
    require_visible_index(workspace)
    pr = state["pr"]
    fix = args.fix
    if (state["phase"] != "shipped" or not re.fullmatch("[0-9a-f]{40}", fix)
            or not pr or pr["repository"] != github_repository(workspace)
            or git(workspace, "rev-parse", "HEAD") != fix
            or git(workspace, "status", "--porcelain", "--untracked-files=all")):
        raise ValueError("expected a clean matching shipped repair checkout")
    pending = state.get("pending_repair")
    if args.command == "reserve-repair":
        grant = check_delivery(state, workspace, args.id, "remediate")
        if (pending or "publish" not in grant["operations"] or args.old_head != pr["head"]
                or not re.fullmatch("[0-9a-f]{40}", args.base)
                or reserved_fix(state, fix)
                or not 0 <= args.floor < 3
                or git(workspace, "--no-replace-objects", "rev-list", "--parents", "-1", fix).split()
                != [fix, pr["head"]]):
            raise ValueError("invalid repair or budget")
        budgets = ["pr", "review"] if args.review else ["pr"]
        record(state, state["revision"], "retry", args.defect, [fix, *budgets])
        limits = state["coordination"]["limits"]
        limits["pr"] = max(limits["pr"], args.floor + 1)
        state.pop("lead_retry", None)
        state.pop("cancelled_fix", None)
        state["pending_repair"] = dict(fix=fix, base=args.base, previous=pr.copy())
        return

    if not pending and args.command == "recover-repair" and pr["head"] == fix:
        return  # Already recorded. No new write to the provider.
    if not pending or pending["previous"] != pr or pending["fix"] != fix:
        raise ValueError("repair does not match reservation")
    evidence = github_pr(pr["repository"], pr["number"], state["base_branch"], state["branch"])
    expected = fix if args.command == "recover-repair" else pr["head"]
    if evidence["head"] != expected:
        raise ValueError("live PR differs from reserved submission")
    if evidence["state"] == "MERGED" and args.command == "recover-repair":
        cleanup.verified_result(workspace, state["base_branch"], fix, evidence["result"])
    else:
        reviewed = args.reviewed_base or pending["base"]
        if (evidence["state"] != "OPEN" or not re.fullmatch("[0-9a-f]{40}", reviewed)
                or evidence["base_sha"] != reviewed):
            raise ValueError("live PR differs from reserved submission")
        state["reconciled_base"] = reviewed
    if args.command == "cancel-repair":
        state["cancelled_fix"] = fix
    pr["head"] = expected
    del state["pending_repair"]
