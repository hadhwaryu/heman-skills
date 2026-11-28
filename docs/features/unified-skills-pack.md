# Feature: unified skills pack

- Status: built
- Risk: high
- Key files: `skills/heman-dev/`, `skills/extras/`, `skills/situational/`, `skills/human/`, `archive/plan-and-loop/`, `docs/stubs/heman-agent-skills-README.md`, `tests/test_unified_pack_layout.py`, `AGENTS.md`, `README.md`, `docs/architecture.md`

## Problem and goal

Himanshu maintains two private packs (`heman-skills` coding, `heman-agent-skills` situational). That split forces two installs and keeps `spec`, `ship`, and Karpathy outside the main coding skill. This feature makes **`heman-skills` the single private pack**: sectioned inventory, **`heman-dev` as the only coding skill** (loop + spec + ship + Karpathy craft inside it), extras/situational/human beside it, and the sibling agent-skills repo retired to a stub.

## Requirements

- R1. When the pack is inventoried, every product skill shall live under exactly one section path: `skills/heman-dev/` (core), `skills/extras/<name>/`, `skills/situational/<name>/`, or `skills/human/<name>/`, each with a `SKILL.md`.
- R2. When `heman-dev` is the coding skill, its tree shall contain the full loop procedure plus the former `spec` and `ship` procedures (as sections or `references/` under that skill), and shall include the Karpathy craft floor text agents must follow during coding work.
- R3. When the pack is installed per README, the installer (or documented commands) shall symlink every product skill by **flat** name into both `~/.cursor/skills/<name>` and `~/.claude/skills/<name>`, and shall **not** install `rules/karpathy-guidelines.mdc` (or any Karpathy file) into `~/.cursor/rules/`.
- R4. When agents discover skills after install, there shall be no separate top-level skills named `spec` or `ship`; those behaviors shall be reachable only via `heman-dev`.
- R5. When situational skills are absorbed, the custom skills from `heman-agent-skills` (architecture-review, code-review, exec-summary, incident-rca, linkedin-profile-writer, meeting-followup, migration-runbook, star-story-bank, tech-doc) shall appear under `skills/situational/<name>/` with working `SKILL.md` files.
- R6. When `plan-and-loop` is handled, it shall not be installed as a product skill; it shall live under an in-repo `archive/` (or equivalent) path and README/AGENTS shall forbid using it beside `heman-dev` on onboarded repos.
- R7. When `humanizer` is placed, it shall live under `skills/human/humanizer/` and remain slash-only (`/humanizer`), not a heman-dev extra.
- R8. When coding extras are placed, the existing specialists (idea-refine, context-engineering, doubt-driven-development, incremental-implementation, security-and-hardening, frontend-ui-engineering, accessibility-engineering, performance-optimization, heman-design) shall live under `skills/extras/<name>/` and their descriptions shall still deepen a phase only, never replace `heman-dev`.
- R9. When Craft needs shared DoD / testing / security / perf / a11y checklists, agents shall still read the matching files under the repo-root `references/` directory (not moved into `heman-dev`).
- R10. When docs describe the pack, `AGENTS.md`, `README.md`, and `docs/architecture.md` shall describe one private pack with the section model above, `heman-dev` as the sole coding orchestrator (including spec/ship/Karpathy), and no sibling coding pack.
- R11. When `heman-agent-skills` is retired, its repo (or root README) shall state that the pack moved to `heman-skills` and shall not remain an active second skills tree for new work.
- R12. When existing feature docs for separate `spec`, `ship`, or always-on Karpathy install conflict with this pack, those docs shall be marked deprecated or updated so docs and layout agree.
- R13. When hygiene tests run, they shall fail if a product `SKILL.md` exists outside the allowed section paths, if top-level `skills/spec` or `skills/ship` still exist as installable skills, or if install docs still require a Karpathy rules symlink.

## Out of scope

- Community / pinned upstream skills (Matt, Addy, Anthropic office, trading) and `skills.lock` / community `install.sh` behavior — later feature.
- Making the pack public or splitting a public subset.
- Changing heman-dev lane/wait-word semantics beyond folding spec/ship/Karpathy in.
- Deleting the `heman-agent-skills` GitHub remote.
- Empty stub-directory cleanup (already backlog).
- Rewriting situational skill content (move as-is aside from path/frontmatter fixes).

## Experience

Maintainer clones/pulls `heman-skills`, runs the documented install, sees one flat skill list in Cursor/Claude. Coding chats load `heman-dev` and get craft + spec + ship without separate skills or a Karpathy Cursor rule. Non-coding jobs load situational skills. `/humanizer` still only via slash. Opening `heman-agent-skills` shows a moved-to stub.

## Data and interfaces

- Layout: `skills/heman-dev/` (+ internal references), `skills/extras/*`, `skills/situational/*`, `skills/human/humanizer/`, repo-root `references/`, `archive/plan-and-loop/`.
- Remove or stop shipping: top-level `skills/spec`, `skills/ship`, install of `rules/karpathy-guidelines.mdc` as always-on.
- Docs: AGENTS, README, architecture, this feature; deprecate/update `docs/features/spec-skill.md`, `ship-skill.md`, `install-and-karpathy.md`.
- Sibling repo: stub README (also mirrored at `docs/stubs/heman-agent-skills-README.md`).
- No new env vars or runtime APIs.

## Security

| Surface | Threat | Mitigation | Category |
|---|---|---|---|
| Absorbed situational `SKILL.md` text | Prompt-injection / harmful procedures enter the coding pack | Move only known custom skills; PR review; no community pins in this feature | Prompt injection; supply chain |
| Install symlinks | Symlink to untrusted checkout | Document that targets must be this git checkout | Supply chain |
| Removing always-on Karpathy rule | Coding chats miss craft floor if `heman-dev` not loaded | Craft text required inside `heman-dev` (R2); intentional for non-coding chats (option A) | Prompt injection (agent procedure) |
| `archive/plan-and-loop` still discoverable | Competing loop on onboarded repos | Not installed; AGENTS forbids use beside heman-dev (R6) | Prompt injection |

No new secrets. No new network clients in this feature.

## Verification

- Automated: `tests/test_unified_pack_layout.py` (+ updated frontmatter/humanizer/heman-dev loop tests).
- Manual: reinstall flat symlinks; confirm no `spec`/`ship` skills and no Karpathy rules symlink from this pack.

## Open questions

None.

---

## How it works

Product skills live under section directories. Install walks those dirs and symlinks flat names. `heman-dev` carries the coding loop plus `references/{spec,ship,karpathy-guidelines}.md`. Situational skills were copied from the retired agent-skills pack; `plan-and-loop` sits in `archive/` and is not installed.

## Tests

- R1 → `tests/test_unified_pack_layout.py::test_product_skills_live_under_allowed_sections`
- R2 → `tests/test_unified_pack_layout.py::test_heman_dev_embeds_spec_ship_karpathy`
- R3 → `tests/test_unified_pack_layout.py::test_install_docs_symlink_skills_not_karpathy_rules`
- R4 → `tests/test_unified_pack_layout.py::test_no_installable_spec_or_ship_skills`
- R5 → `tests/test_unified_pack_layout.py::test_situational_skills_present`
- R6 → `tests/test_unified_pack_layout.py::test_plan_and_loop_archived_not_installed`
- R7 → `tests/test_humanizer_scale.py` + `test_humanizer_under_skills_human`
- R8 → `tests/test_unified_pack_layout.py::test_extras_under_skills_extras`
- R9 → `tests/test_unified_pack_layout.py::test_repo_root_references_checklists_remain`
- R10 → `tests/test_unified_pack_layout.py::test_docs_describe_one_pack`
- R11 → `tests/test_unified_pack_layout.py::test_agent_skills_stub_readme`
- R12 → `tests/test_unified_pack_layout.py::test_old_feature_docs_deprecated_or_aligned`
- R13 → layout/install tests above

## History

- 2026-11-28 · `.cursor/plans/unified-skills-pack.md` · PR pending
