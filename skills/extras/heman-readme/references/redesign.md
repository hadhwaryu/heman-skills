# Design around the first result

Use this review for substantial work. Keep a narrow edit narrow. In an audit, describe the findings without editing or creating files. Keep working notes in context unless the user requests a report.

## 1. Establish a baseline

Read the page at phone width before reading the implementation. Write down what you think it does, the next action and what you expect to see. Now verify those answers against the shipping revision. Score the baseline with the [same rubric](playbook.md#quality-rubric) you will use at the end. For a new page record “no baseline”.

Inventory the wordmark, logo, badges, screenshots, posters, motion, diagrams, embedded demos, downloads and desktop/mobile variants. For each, record the reader’s question, source revision, what the asset actually shows and a decision with a reason.

| Decision | Evidence |
|---|---|
| Keep | Accurate, distinctive and legible at the actual display size. |
| Repair | A stale label, missing caption, clipped detail or contrast problem has a local fix. |
| Redraw | The visual hides the outcome, omits the important branch or repeats the navigation. |
| Remove | It answers no reader question and contains no unique information or required credit. |

An unchanged filename says nothing about quality. Compare actual renders. Preserve identity, credits and source material. Update dependent exports together or identify the mismatch. Never quietly replace an official mark with an invented one.

## 2. Compare two directions

Study three to five relevant public READMEs when permitted. Record the source, a specific choice, its effect and where it would fail here. Check current pages. These are starting points, not a required template.

| Reference | What to learn | Where it can go wrong |
|---|---|---|
| [uv](https://github.com/astral-sh/uv) | A chart immediately grounds a speed claim and names the workload and cache condition. | Never borrow performance numbers or invent a benchmark. |
| [bat](https://github.com/sharkdp/bat#git-integration) | A caption tells readers where to see the change in a screenshot. | A large screenshot of small text needs a crop or text equivalent. |
| [Superpowers](https://github.com/obra/superpowers#how-it-works) | Follow one person through successive decisions. | Verify which steps are automatic for this product. |
| [Mermaid](https://github.com/mermaid-js/mermaid#examples) | Pair a small source example with the result a reader can reproduce. | A gallery can bury the first useful example. |
| [Anthropic Skills](https://github.com/anthropics/skills) | Separate examples from guarantees and setup by client. | Avoid repeating installation steps when clients share a command. |

Sketch two materially different openings in context. For instance, lead with a result for someone deciding whether to install, or a decision tree for someone choosing between tools. Compare at the same width against the same task. Choose the one that gets to a credible result sooner without hiding a condition. Explain the rejected direction briefly. A palette swap is one direction.

## 3. Build a small demonstration

Use one real input throughout. Show the initial state, the action, the observable difference and what to do if it fails. Put the most consequential limit next to the action. Distinguish measured output, expected output and illustration in captions. Use a safe scratch fixture to verify commands. Keep the copyable input and expected result in text.

- For software, show one task before internals. For a library, show a return value. For an agent, show how a different request changes the artifact or permission boundary. For a collection, let someone choose by desired output.
- Draw a diagram around a decision, handoff or failure. Label the arrows or actions. Trace the same example end to end and check every transition against source. If removing the graphic loses nothing, simplify or replace it.
- Check the brand at its smallest size. Favor a distinctive silhouette, readable type and strong contrast. Keep key text outside the artwork. Use motion only to clarify sequence, with a static equivalent and reduced-motion behavior.
- Put prerequisites, setup, success, recovery and any irreversible effects on the main path. Link optional integrations, architecture, contribution, security, support and license where applicable and verified. Do not invent missing policies.

## 4. Verify before and after

Render the old and new first screen under the same conditions. At 320px and desktop width in both themes, inspect the first result and every changed visual family. Test disclosures, fragments, downloads, narrow tables, reduced motion and images disabled. Check SVG text bounds, fallback sources, long commands and text contrast. Verify the actual target renderer when available. Label local approximations and unverified surfaces.

Have an independent reader see the page without the plan. Ask what changed, how to start, what persists, and how to recover. Give a visual reviewer the renders without the intended score. Ask what they noticed first, where they hesitated, and which graphic could disappear without losing information. Verify technical objections against source. Fix the highest-impact gap and repeat affected checks within the authorized budget.

### Inspect what readers actually see

For a GitHub repository homepage, open the repository on the candidate revision
and scroll to the README. Record URL, revision, width and theme for each view.
Check the README column with the sidebar present. A file preview, PR diff or
local render can expose bugs but cannot verify the homepage. If the candidate
is local or access fails, name the missing views. Never publish to obtain a score.
Recheck after authorized publication. Keep the evidence for a linked guide separate.

- **Mark.** Hide the name and inspect the symbol at 24px and in the banner.
  Which feature distinguishes it from a generic icon? Look for merged strokes,
  clipped letters and disappearing edges in both themes. Keep a readable
  text name if a symbol adds nothing.
- **Diagram.** At normal zoom read the smallest arrow labels and trace one
  success, a failure and any optional handoff. Can readers locate the stop
  without color? Use the same shapes and colors for equivalent steps across
  diagrams. If labels shrink, shorten the path or stack the steps. Preserve
  credited originals separately when simplifying.
- **Demonstration.** Try the first copyable example verbatim in safe isolation.
  Include the intended stopping point inside the prompt. Pair the input with
  observed output and name what changed. Keep a reproducible reference to the
  run without exposing private data. Label expected output and illustrations
  explicitly when a run is unavailable. Never present either as captured proof.

## 5. Decide whether the result earns 95/100

Use all eight [rubric dimensions](playbook.md#quality-rubric) with fixed weights. Record points, one observable reason and each deduction per dimension. A passing checker earns no design points. Unknown evidence cannot earn credit. Report self-assessment separately from independent scores. Never average away a failed requirement.

Require at least 14/15 for visual storytelling to award 95/100 or higher.
Apply the [rubric](playbook.md#quality-rubric) to the page under review.
Do not claim the target if the first result is missing or misleading, setup fails, a consequential limit is hidden, an essential visual is unreadable, or required rendering remains unverified. Apply the playbook’s blockers at every score. When the target is unmet, give the actual score and the highest-value remaining correction. On a second pass retain a verified page unless new evidence warrants a change.
