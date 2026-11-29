# Feature: famous phase skills

- Status: built
- Risk: medium
- Key files: `skills/extras/{debugging-and-error-recovery,test-driven-development,code-simplification,api-and-interface-design,browser-testing-with-devtools,domain-modeling}/`, `skills/situational/{handoff,prototype}/`, `skills/extras/idea-refine/SKILL.md`, `skills/extras/frontend-ui-engineering/SKILL.md`, `skills/heman-dev/SKILL.md`, `tests/`, `README.md`, `docs/architecture.md`

## Problem and goal

Famous community skills (Matt Pocock, obra/superpowers, Anthropic webapp-testing, Vercel React craft) cover phases this pack lacks. Add **our** rewritten versions as extras/situational deepeners so the pack stays complete without installing a second orchestrator.

## Requirements

- R1. When a new extra skill under this feature is opened, the app shall show the heman-dev orchestration banner (loop owner; specialist must not replace heman-dev / spec / ship).
- R2. When the pack is listed, the app shall include these extras with `SKILL.md` + README card: `debugging-and-error-recovery`, `test-driven-development`, `code-simplification`, `api-and-interface-design`, `browser-testing-with-devtools`, `domain-modeling`.
- R3. When the pack is listed, the app shall include these situational skills with `SKILL.md` + README card: `handoff`, `prototype`.
- R4. When any new skill from R2/R3 is read, the app shall include a short attribution line naming the upstream inspiration (rewrite, not a verbatim dump of another repo’s full skill text).
- R5. When `debugging-and-error-recovery` is used, the app shall require a tight failing feedback loop before hypotheses and a regression test before claiming fixed.
- R6. When `test-driven-development` is used, the app shall require an agreed test seam, then red → green vertical slices (one failing test, then minimal code).
- R7. When `handoff` is used, the app shall produce a compact handoff document another agent can continue from without re-deriving the job.
- R8. When `idea-refine` is used for alignment grilling, the app shall support a relentless interview mode (frontier questions in rounds) before converging.
- R9. When `frontend-ui-engineering` is used for React/Next work, the app shall include a production React craft section (composition, waterfalls, bundle pitfalls) without becoming a second UI skill.
- R10. When `heman-dev` Extra skills table is read, the app shall point at the new extras (and leave situational discoverable as today).
- R11. When a new skill from this feature is checked, the app shall not claim ownership of lanes, wait-words, branching, or ship/merge gates.

## Out of scope

Second coding orchestrator; HyperFrames/video/reddit automation; find-skills; Anthropic office formats (docx/pdf/pptx/xlsx); installing upstream packages into this repo via `npx skills add`; empty stub-dir cleanup (separate backlog PR).

## Experience

N/A — markdown skills invoked by name / slash. README cards list Use when / Not for / Invoke.

## Data and interfaces

New skill directories under `skills/extras/` and `skills/situational/`; catalog rows in root and section READMEs; Extra skills table rows in `heman-dev`; architecture module list. No new env vars, scripts, or network clients required for day one.

## Security

- New skill markdown is an instruction surface (prompt-injection / harmful-procedure category in docs/security.md). Mitigation: rewrite (no blind paste of untrusted upstream), PR review, R1 banner + R11 no-gate-ownership, attribution for provenance.
- No new secrets, scripts, or external writes in day-one scope.

## Verification

- Automated: layout/frontmatter/README tests extended for new names; new tests for R1–R11 markers.
- Manual: open one new extra and one situational `SKILL.md`; confirm banner (extras), attribution, and install symlink names.

## Open questions

None.

---

## How it works

Six new extras and two situational skills (rewritten from famous upstreams) live under `skills/extras/` and `skills/situational/`. Extras keep the heman-dev orchestration banner. `idea-refine` gained grill mode; `frontend-ui-engineering` gained a React production craft section. `heman-dev` Extra skills table and catalogs list them. No second orchestrator.

## Tests

| Req | Test |
|---|---|
| R1 | `tests/test_famous_phase_skills.py::test_new_extras_have_orchestration_banner` |
| R2 | `tests/test_unified_pack_layout.py::test_extras_under_skills_extras` + README cards |
| R3 | `tests/test_unified_pack_layout.py::test_situational_skills_present` + README cards |
| R4 | `tests/test_famous_phase_skills.py::test_new_skills_have_attribution` |
| R5 | `tests/test_famous_phase_skills.py::test_debugging_requires_feedback_loop` |
| R6 | `tests/test_famous_phase_skills.py::test_tdd_requires_seam_and_red_green` |
| R7 | `tests/test_famous_phase_skills.py::test_handoff_produces_document_shape` |
| R8 | `tests/test_famous_phase_skills.py::test_idea_refine_has_grill_mode` |
| R9 | `tests/test_famous_phase_skills.py::test_frontend_ui_has_react_craft` |
| R10 | `tests/test_famous_phase_skills.py::test_heman_dev_table_lists_new_extras` |
| R11 | `tests/test_famous_phase_skills.py::test_new_skills_do_not_own_gates` |

## History

2026-11-29 · `.cursor/plans/archive/famous-phase-skills.md` · (PR pending)
