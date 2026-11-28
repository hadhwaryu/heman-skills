# Plan: unified skills pack

## Goal

Implement [docs/features/unified-skills-pack.md](../../docs/features/unified-skills-pack.md): one private `heman-skills` pack with sectioned skills, `heman-dev` owning spec+ship+Karpathy, situational skills absorbed, `plan-and-loop` archived, and `heman-agent-skills` stubbed.

## Done when

- R1 → `tests/test_unified_pack_layout.py::test_product_skills_live_under_allowed_sections`
- R2 → `tests/test_unified_pack_layout.py::test_heman_dev_embeds_spec_ship_karpathy`
- R3 → `tests/test_unified_pack_layout.py::test_install_docs_symlink_skills_not_karpathy_rules`
- R4 → `tests/test_unified_pack_layout.py::test_no_installable_spec_or_ship_skills`
- R5 → `tests/test_unified_pack_layout.py::test_situational_skills_present`
- R6 → `tests/test_unified_pack_layout.py::test_plan_and_loop_archived_not_installed`
- R7 → `tests/test_humanizer_scale.py` (path `skills/human/humanizer/`)
- R8 → `tests/test_unified_pack_layout.py::test_extras_under_skills_extras`
- R9 → `tests/test_unified_pack_layout.py::test_repo_root_references_checklists_remain`
- R10 → `tests/test_unified_pack_layout.py::test_docs_describe_one_pack`
- R11 → `tests/test_unified_pack_layout.py::test_agent_skills_stub_readme` (fixture/path check) + stub file in sibling repo
- R12 → `tests/test_unified_pack_layout.py::test_old_feature_docs_deprecated_or_aligned`
- R13 → same layout/install tests fail on regressions

## Design

Two options for physical layout:

1. **Nested section dirs** (`skills/extras/<name>/`, …) with install walking to flat symlinks — matches the approved spec; discoverable names stay flat.
2. Flat `skills/<name>/` with sections only in docs — simpler globs, weaker inventory enforcement.

Recommendation: **(1)** per approved R1/R3.

```mermaid
flowchart TB
  subgraph pack [heman-skills]
    HD[skills/heman-dev]
    EX[skills/extras/*]
    SIT[skills/situational/*]
    HU[skills/human/humanizer]
    REF[references/]
    ARC[archive/plan-and-loop]
  end
  HD --> Install["~/.cursor/skills flat names"]
  EX --> Install
  SIT --> Install
  HU --> Install
  ARC -.->|not installed| Install
```

## Security

Covered by the spec (absorbed skill text, symlink trust, no always-on Karpathy, archived plan-and-loop). No new secrets or network clients. Category: prompt injection / supply chain — tests in R13 inventory.

## Tasks

- [x] **T1.** Write failing tests for section inventory, no top-level `spec`/`ship`, extras/human paths, root `references/`, install docs without Karpathy rules symlink (R1, R3, R4, R7, R8, R9, R13).
  - Check: `pytest -q tests/test_unified_pack_layout.py` fails for the right asserts; update `test_skill_frontmatter.py` / `test_humanizer_scale.py` expectations in the same test task so they fail on old paths then pass after moves.

- [x] **T2.** [parallel] Write failing tests for heman-dev embedding markers (R2), situational list (R5), archived plan-and-loop (R6), one-pack docs (R10), deprecated feature docs (R12), agent-skills stub pointer (R11).
  - Check: those tests fail against current tree.

- [x] **T3.** Move coding extras into `skills/extras/<name>/` and `humanizer` into `skills/human/humanizer/`; fix frontmatter discovery helper used by tests.
  - Check: `pytest -q tests/test_skill_frontmatter.py tests/test_humanizer_scale.py::test_humanizer_exists_as_its_own_skill` — humanizer path asserts progress; layout section tests for extras/human pass.

- [x] **T4.** ⚠ Fold `skills/spec`, `skills/ship`, and Karpathy craft into `skills/heman-dev/` (SKILL.md + `references/`); remove installable `skills/spec` and `skills/ship`; stop shipping always-on rules install (keep or relocate `rules/karpathy-guidelines.mdc` only as non-installed source if needed).
  - Check: `pytest -q tests/test_unified_pack_layout.py::test_heman_dev_embeds_spec_ship_karpathy tests/test_unified_pack_layout.py::test_no_installable_spec_or_ship_skills tests/test_heman_dev_loop.py`

- [x] **T5.** Copy custom situational skills from `heman-agent-skills` into `skills/situational/<name>/`; move `plan-and-loop` into `archive/plan-and-loop/` (not installed).
  - Check: `pytest -q tests/test_unified_pack_layout.py::test_situational_skills_present tests/test_unified_pack_layout.py::test_plan_and_loop_archived_not_installed`

- [x] **T6.** Update `AGENTS.md`, `README.md`, `docs/architecture.md` for one pack + section model + heman-dev owns spec/ship/Karpathy; deprecate or align `docs/features/{spec-skill,ship-skill,install-and-karpathy}.md` (R10, R12).
  - Check: `pytest -q tests/test_unified_pack_layout.py::test_docs_describe_one_pack tests/test_unified_pack_layout.py::test_install_docs_symlink_skills_not_karpathy_rules tests/test_unified_pack_layout.py::test_old_feature_docs_deprecated_or_aligned`

- [x] **T7.** Stub `heman-agent-skills` root README to “moved to heman-skills” (R11); ensure pack test for stub pointer passes (checked-in copy or documented path under this repo if sibling edit is separate commit).
  - Check: sibling README states move; `pytest -q tests/test_unified_pack_layout.py::test_agent_skills_stub_readme`

- [x] **T8.** Run full suite; fix remaining layout/frontmatter/humanizer/docs failures until green.
  - Check: `python3 -m venv .venv && .venv/bin/pip install -e ".[dev]" && .venv/bin/python -m pytest -q`

## Docs to update

`docs/features/unified-skills-pack.md` (built), `docs/architecture.md`, `docs/security.md` (threats for absorbed skills / no Karpathy rule), `AGENTS.md`, README (via T6), deprecate listed feature docs; `/ship` fills How it works / Tests / History.

## Notes

Empty at first.
