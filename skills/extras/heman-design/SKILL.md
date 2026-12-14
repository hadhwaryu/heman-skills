---
name: heman-design
description: >-
  Use only on explicit invocation of He-Man Design, Heman Design, heman-design,
  /heman-design or @heman-design (case insensitive). Inspect, choose Impeccable
  or Hallmark plus Impeccable by surface, apply fixes and verify websites,
  dashboards, native apps, repository READMEs and product UI. Respect review-only requests.
---

# Heman Design

A bare invocation runs a complete design pass on the active surface. Treat
a focus phrase as the boundary. A question about the skill, “review only”,
critique or advice means read-only. Never trigger on an ordinary CSS task.
Follow the project's workflow and approval gates. Do not publish or ship.

## Choose by user task

Inspect the current view, project brief, existing tokens and platform patterns.
Identify what someone needs to notice and do first. If the target is clear,
choose without a menu. Ask only when the missing answer changes the work.

| Surface | Default direction | Priority |
| --- | --- | --- |
| Dashboard, trading tool, SaaS workspace | Impeccable Operate | Compare real values, find exceptions, act quickly. |
| Native app, menu bar, settings | Impeccable Operate | Platform controls, keyboard access, clear state and recovery. |
| Landing or pricing page, new marketing site | Hallmark + Impeccable Persuade | One distinctive idea, credible evidence and an obvious action. |
| Portfolio, gallery, creative showcase | Hallmark + Impeccable Experience | Let the work lead. Keep navigation predictable. |
| Repository README or project profile | readme-engineering + Impeccable Read | Show the first useful result before the catalog or internals. |
| Documentation, article, long report | Impeccable Read | Legible measure, wayfinding and sustained reading. |
| Trade Researcher desk | Impeccable Operate | Also apply the desk profile below. |

- For existing UI, default to Impeccable refinement, even on a landing page.
  Preserve identity, content and behavior. A request for polish is sufficient
  to fix issues within scope. It does not authorize a replacement identity.
- For a full web redesign use both, choosing the Impeccable mode by task.
  On existing work use Hallmark's redesign workflow only when explicitly
  authorized by the request and specialist rules. Otherwise use Impeccable.
  Keep native screens platform-specific. Keep the desk profile on the desk.
- Split mixed products by surface. For example, a dictation website may need
  persuasive imagery while its recording overlay needs unmistakable listening,
  processing and failure states. Share identity without sharing every layout.

## Repository README

Distinguish a repository landing page from reference documentation. For a
review, report findings without edits. For a focused fix, keep the existing
identity. For a full redesign, inspect the project, the reference the user
named and the current opening. Identify a reader, a task and an outcome
the repository can demonstrate. Preserve accurate setup steps and notices.

Use the installed readme-engineering playbook for evidence and structure.
Respect explicit invocation requirements. Use heman-readme when named,
Hallmark for an explicitly requested Hallmark redesign, Archify only on
explicit request and project-showcase for a requested interactive demo.
Never turn a README request into a website or publication.

Lead with a specific promise, a working example and a short path to setup.
For a flagship page, consider a distinctive wordmark, an example with a
visible result and an architecture diagram that explains a real decision.
Label simulations. Provide a text equivalent and respect reduced motion.
Keep long indexes searchable and easy to open. Use GitHub-compatible markup.

Render the full README including the opening, assets and expanded sections.
Inspect desktop and phone layouts in light and dark themes. Check keyboard
navigation, local links, anchors and setup commands. Record which renderer
you used and any gaps. Passing tests alone cannot establish visual quality.

## Use the installed specialists

Resolve the selected skills through the host catalog. Follow applicable freshness
checks and read each live SKILL.md and required references before use.
Never execute archived copies under references/. If a specialist is unavailable,
use the remaining applicable guidance, disclose the gap and skip unsupported
claims. If required guidance blocks a step, pause that step.

When using both, let Hallmark establish composition and visual direction.
Use Impeccable for task flow, typography, interaction, copy and accessibility
within that direction. Follow each applicable setup and verification procedure.
Make one coherent implementation. Resolve conflicts in favor of the user's
brief, project constraints, platform conventions and the primary task.
Use expressive motion only when it serves that task. Respect reduced motion.

## Inspect, fix and verify

1. Capture a baseline at real sizes with representative content. Identify the
   most consequential friction. For a new screen start from the brief.
2. Choose one direction. Prioritize broken workflows and inaccessible controls,
   then hierarchy, spacing, type, color and finishing details. Apply relevant
   corrections directly within approved scope. Keep factual claims intact.
   Follow test-first requirements for behavior changes. Avoid unrelated edits.
3. Check the rendered result at relevant widths or window sizes. Exercise the
   primary action, keyboard focus, contrast, text scaling, overflow, empty,
   loading and error states where applicable. Run existing relevant tests.
   For native UI use native tools. Avoid exposing private data in captures.
4. Recheck after corrections. If needed make one more focused pass within
   specialist budgets. Report the selected approach, concrete changes,
   verification and remaining limitations. If rendering was unavailable,
   distinguish source checks from visual verification. Never invent a score.

## Trade Researcher desk only

The rest of this file applies exclusively to the Trade Researcher desk.
Inspect the local board and one ticker, or use rendered HTML/CSS if offline.
Score before and after using the scale below. Aim for 4+ with fewer than two
rejects. Keep the desk quiet. Skip bolder, delight and overdrive here.
Shell plus report first-screen restyling or changes to what appears first
require an approved spec before editing. Run existing end-to-end tests where
available. Report the observed score change and any remaining issues.


Trade Researcher is a one-person local research desk. Chance, bias, and action are computed in code. The screen makes the call readable in one second, then shows evidence.

Shell: `trade_researcher/desk/dashboard.py`. Board / workspace: `desk_home.py`. Report: `html_report.py`. Tokens: `desk_css.py`. One visual system — no second theme in the iframe.

**Mode:** Operate. Never Persuade.

## Leading words

- **First glance** — ~3 seconds, no hover.
- **Monitor** — overview → attention → closer look → act. Attention = call + kill line.
- **Quiet** — calm until something is wrong.
- **Honest** — same number everywhere; missing = gap (`—` / muted gap), never a fake zero.
- **Wordless enough** — no welcome copy; research prose on the card is fine.

## The scale

Ship at **4+**. Two+ reject-list tells → mark capped at **2**.

| Mark | Name | What you see |
| --- | --- | --- |
| 1 | Template | Gradient, purple, one sans, equal cards, greeting copy, decorative icons. |
| 2 | Skinned template | Real data, system stack only, pills, radii >8px, colour as brand, equal weight. |
| 3 | Readable tool | Setup findable, colour mostly semantic, still feels generated. |
| 4 | Desk | Setup first; words vs numbers; strict alignment; density for a scan. |
| 5 | Heman | Second ticker comparable without relearning; appendix quiet; honesty + salience on a real look. |

## Reject list

Any two = still AI chrome:

- Inter / Roboto / Arial / system stack as the only face
- Purple / violet / blue-purple gradient or glow
- `backdrop-filter`, glass, shadow on every block
- `border-radius` > 8px on data blocks
- Three identical metric tiles as the hero
- Emoji / icon rows / sparkles as structure
- Centered marketing header or wordmark larger than the call
- Uppercase micro-labels on every field
- Rainbow badges; second accent for boredom
- Ticker in brand red (red = down, or the shell product name once)
- Sentences restating a number already on screen
- Two places disagreeing on the same figure

## What a 4 looks like

- **Type.** Call / setup: `"Iowan Old Style", Palatino, "Palatino Linotype", Georgia`. Chrome: `"Avenir Next", "Helvetica Neue", sans-serif`. Figures: `"SF Mono", ui-monospace, Menlo` + `tabular-nums`. No font CDN. No new package.
- **Color = fact.** Up blue, down red, pass green, gap muted ink. Brand red once on the shell name.
- **Shape.** Hairlines. Radius 0–2px. No card shadows (chart tip may keep one).
- **Order.** Ticker → setup → `chance · bias · action` → invalidation → evidence. Appendix last.
- **Board.** Table, not card grid.
- **Shell.** Narrow run list + report. No logo farm.
- **Copy.** Name the thing. No "Welcome" / "Here's your overview".
- **Selection.** Soft tint + faint ring.
- **Motion.** State only, 150–250 ms.

## QA checklist

- [ ] Chance / bias / action match code-computed values everywhere
- [ ] Missing sources are gaps, not blank calm
- [ ] First glance: ticker + setup + call without scrolling the workspace
- [ ] Board is a table; not three equal hero metric cards
- [ ] Eye lands on call or problem first, not chrome
- [ ] Fewer than two reject-list tells; mark **4+**
- [ ] Escape tests still pass — never weaken them

## Hard limits

- Escape vendor/model text before HTML.
- Layout must not imply the model chose chance, bias, or action.
- Missing source = gap on the page.
- No new dependency, icon font, CSS framework, or remote stylesheet.
- Dashboard on `127.0.0.1` only.
- Extend existing light/dark tokens; no third theme.
- Do not weaken escaping tests for a visual win.

## Example

Fail (2): rounded card, ticker in brand red, three CHANCE/BIAS/ACTION tiles, pill setup, Roboto everywhere.

Pass (4): hairline row; ticker in ink; serif setup; mono `chance 62 · bias long · action stalk`; kill line in quieter ink; 2px up/down rule on the block edge.
