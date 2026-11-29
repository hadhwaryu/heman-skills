# Plan: skill-readmes

## Goal
Make the pack browsable for a cold open: catalog-first root `README.md`, a short index under each section (`extras`, `situational`, `human`), and a human-facing card `README.md` beside every product skill. Maintainer-brief tone. Agents keep using `SKILL.md`; READMEs do not duplicate procedures.

## Done when
- Root README opens with a per-section skill catalog (one-liner + path); loop/install stay below.
- `skills/extras/README.md`, `skills/situational/README.md`, and `skills/human/README.md` each list their skills with one-liners.
- Every product skill directory that has a `SKILL.md` also has a `README.md` with: title, one-liner, **Use when**, **Not for**, **Invoke** (and install note only where slash skills need it).
- Existing `humanizer` and `heman-design` READMEs match that card shape.
- Hygiene tests assert the above and pass with the suite: `.venv/bin/python -m pytest -q`

## Design
None: docs-only, single-pack browse surface. No new runtime, no install behavior change beyond documenting the same flat symlinks.

## Security
| Surface | Threat | Mitigation | Category |
|---|---|---|---|
| New README markdown under `skills/**` | Misleading invoke guidance that bypasses slash-only or loop boundaries | Cards copy boundaries from frontmatter (`/humanizer`, `/heman-design`, extras never replace heman-dev); PR review | Prompt injection (agent procedure) |
| No new inputs, secrets, or network | — | — | — |

No `docs/security.md` change required (no new trust boundary).

## Tasks
- [x] 1. Write failing tests for root catalog, section indexes, and per-skill README cards  
  Check: `.venv/bin/python -m pytest -q tests/test_skill_readmes.py` fails on missing files / missing headings
- [x] 2. Add section index READMEs (`skills/extras/README.md`, `skills/situational/README.md`, `skills/human/README.md`)  
  Check: section tests in `tests/test_skill_readmes.py` pass; task 1 still fails on per-skill cards if not done yet is OK if ordered after tests land green incrementally — prefer implement indexes so section assertions pass
- [x] 3. [parallel] Add/refresh skill cards for `heman-dev` + all `skills/extras/*` (including align `heman-design/README.md`)  
  Check: those paths satisfy card shape in `tests/test_skill_readmes.py`
- [x] 4. [parallel] Add/refresh skill cards for all `skills/situational/*` + `skills/human/humanizer`  
  Check: those paths satisfy card shape in `tests/test_skill_readmes.py`
- [x] 5. Rewrite root `README.md` catalog-first (maintainer-brief); keep install + loop as later sections  
  Check: root catalog assertions in `tests/test_skill_readmes.py` pass
- [x] 6. Full suite green  
  Check: `python3 -m venv .venv && .venv/bin/pip install -e ".[dev]" && .venv/bin/python -m pytest -q`

## Docs to update
- `README.md` (this change)
- `docs/architecture.md` — one line that human-facing skill cards live beside each `SKILL.md` and section indexes exist (if structure section lists docs only)
- Not AGENTS.md / security / feature specs unless a sentence already claims there are no per-skill READMEs (verify during build; backlog if conflict)

## Notes
- Do **not** edit `skills/heman-dev/SKILL.md` or other high-risk procedure bodies; README cards only.
- Out of scope: renaming leftover "Ami Skills specialist" banners inside specialist `SKILL.md` files (already backlog).
- Primary checkout may still hold unrelated `update/drop-heman-dev-worktrees` / stash; this job stays in this worktree only.
