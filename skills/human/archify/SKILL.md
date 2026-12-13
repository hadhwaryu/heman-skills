---
name: archify
description: Create local interactive architecture diagrams with upstream Archify. Invoke on demand with /archify, /archify slice, /archify project, or an explicit request to use Archify. Supports source-backed walkthroughs, PR change diagrams, and explicitly requested Architecture Diagnosis.
---

# Archify

Use this Human skill for architecture visuals. For repository changes, follow
HEMAN DEV's existing approval, review, shipping and merge workflow.

Archify’s renderer, viewer, and diagnosis come from [tt-a1i/Archify](https://github.com/tt-a1i/archify). This entry defines how to use them in HEMAN DEV.

## Choose a scope

| Request | Outcome |
| --- | --- |
| `/archify slice <flow, folder, or component>` | Trace one path, its boundaries and important failure or recovery behavior. |
| `/archify project [repository]` or `/archify whole project` | Map the current repository's runtime roles, stores, external services and trust boundaries. Add drill-downs when they clarify the primary path. |
| `/archify changes <PR URL or named branch>` | Show the runtime components, paths and evidence changed by that diff. |
| `/archify diagnose [scope]` | Run local Architecture Diagnosis on the named scope or the current repo. |
| `/archify` | Use the scope from the request. If no scope is given, map the current repository's runtime. |

A request to map a project authorizes the visual. Start diagnosis, publish
artifacts, or attach a diagram to a PR only when explicitly requested.

## Generate and verify

1. Resolve the target repository and intended revision. Use the current commit
   unless the user specifies another ref. Inspect tracked files from a clean
   checkout of that revision. Exclude local secrets, ignored runtime data and
   uncommitted work. Use credential-free source links where supported.
2. Use the [upstream Archify package](https://github.com/tt-a1i/archify) and
   follow its `archify/SKILL.md`, relevant authoring guide, and CLI validation.
   The HEMAN wrapper and upstream skill share a name. Keep the upstream package
   outside the agent's skill search path and invoke its CLI by path. Prefer a
   previously reviewed local copy. If unavailable, obtain a pinned reviewed
   revision in a temporary directory. Revision
   `e49d268e89f10970039b2e14975a2da39720fa73` was used for the StreamOps pilot.
   Preserve any existing skill installation and ask before installing new
   dependencies or changing global setup.
3. For changes, resolve the base and head and use upstream Archify's PR
   walkthrough guide with the three-dot diff. Pin both revisions, show the
   affected path, and distinguish observed code changes from unverified runtime
   effects. Keep the preview local unless the user authorizes attaching it.
4. Verify each claim against the cited source lines. For walkthroughs,
   distinguish measured results from synthetic or illustrative input. Run
   Archify's validation and browser checks, and fix concrete failures.
5. Deliver the local HTML and note the pinned revision and checks performed.
   When diagnosis is requested, run it on the same snapshot and provide the
   report, coverage limits and findings. The HTML viewer can be opened locally
   by recipients without Archify. Screenshots and PDFs are static previews.
   Review the HTML and source excerpts before any authorized publication,
   attachment, or hosting.

Example: `/archify slice Kafka lag detection through investigation and recovery`.
For the big picture, use `/archify project`.
