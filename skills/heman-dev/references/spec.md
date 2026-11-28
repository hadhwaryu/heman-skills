---
name: spec
description: >-
  Interview the user about a new feature and write its spec to
  docs/features/<feature>.md for approval before any planning or code. Use when
  the user types /spec, says spec out a feature, or asks to build a new
  capability (not a small fix) in an onboarded repo. Prefer heman-dev when they
  already said feature / hotfix and want the full loop.
---

# Spec a feature

Output: one file, `docs/features/<feature>.md`, written from the template in `docs/features/_template.md`, with status `proposed`. No plan, no code. This is the "what and why"; the plan comes after `specs approved` via `heman-dev`.

Run in Agent mode (it writes one file). If the repo has no AGENTS.md, suggest `/onboard-repo` first.

## 1. Read before asking
Read AGENTS.md, docs/architecture.md, docs/security.md, the backlog item if there is one, and existing feature docs this feature touches. Skim the relevant code. Don't ask anything these already answer.

## 2. Interview
Understand the real job. Ask creative, pointed questions — not a generic checklist. Infer intent from what they said, then probe the hard parts they may not have named. Batch at most 5 numbered questions per round. Cover only what applies:

- Who uses it, and what problem it solves on day one
- The main flow, and empty / error / edge cases
- What is explicitly out of scope
- Data stored, changed, or exposed
- External services, secrets, or new inputs and outputs
- What would make it feel wrong when they try it
- How they will know it worked in one glance or one command

Offer a recommended answer when you have one; they can reply "yes". Stop when the requirements are testable, usually after 1–2 rounds. Don't drag it out.

## 3. Write the spec
Fill the top half of the template (above the `---` line):
- **Requirements** numbered R1, R2… in the form "When <situation>, the app shall <behavior>." Each must be testable by a unit, security, or UI test. Split any requirement that needs two tests to check.
- **Out of scope**: at least one line. It keeps the build small.
- **Security**: every new input, output, secret, or external write, with its docs/security.md category. "None" needs a reason.
- **Verification**: which tests prove it, plus one manual check.
- **Open questions**: anything still undecided.
Keep it to about one screen. If it's growing past ~15 requirements, propose splitting into two features.

## 4. Hand back
Show the spec. Leave status `proposed`. Stop. Do not switch modes, do not write a plan, and do not write code.

End with a status list. If `.cursor/work.md` already records this chat's worktree, use the `heman-dev` New list for Waiting `specs approved` and tick Parked. If it does not, do not tick Parked and do not invent a `wip/<id>`. Use this list instead:

```markdown
**New** · no worktree yet

- ✅ Spec proposed

### <span style="color:#3fb950">🟢 **Next:** say `specs approved`</span>

- Worktree
- Plan
- Build
- Ship
- Merge
```

That word marks the spec approved and writes the plan. `heman-dev` then opens the worktree before `feat/<slug>`. Then `plan approved` / `let's build` starts the build. Then `ship` lands the PR.
