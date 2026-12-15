# One example across the README and site

Keep a short brief in the conversation unless the user requests a file. Include audience, promise, first example, next action and constraints. Attach a revision and source location to each claim. Record where it appears, whether it was observed, measured, simulated, planned or unverified, and any limitation. For media include the source, permitted use, accessible description and associated facts. Never carry private paths, secrets or unapproved material into public output.

## Verify the active path

For every command, shortcut and UI label, trace the shipping platform and fresh profile through initialization, binding registration and the action handler. Compare with tests and current UI. A migration, alternate backend, fixture or personal setting cannot establish a default. Keep alternate key combinations out of the main path. Point customized users to their displayed binding. Verify spoken examples, captions, badge values, diagrams and alt text against the same facts. When sources disagree, narrow the claim or flag it for confirmation.

## Find what the page forgot

Start from the user interface, registered actions, CLI help or public API and their tests. Trace one ordinary path, one interruption and one failure. Record each consequential action, its observable result and the closest README passage. Check omissions even when the implementation has not changed. Prioritize gaps that could cost work, privacy or a successful first attempt. Link rarely used controls to a reference.

For example, a Mac guide that mentions starting and finishing a take may omit the Escape binding for cancellation. Once confirmed in code and tests, check the public labels in the target language from this skill directory.

```sh
python3 scripts/readme_tool.py check /path/to/repo --require-label Control --require-label Option --require-label Escape
```

Supply only known public labels as literal arguments. The optional check looks for case-insensitive text outside code examples. A label in markup, a link or an unrelated paragraph can pass. Inline code can be missed. Read the passage and check the actual outcome. Do not require a literal label when a verified synonym or a different platform is appropriate.

## Worked example

A Mac user wants to dictate into an editor. On Heman Whisper revision 71afe82, check the default shortcut in src-tauri/src/settings.rs and the model readiness and cleanup deadlines in src-tauri/src/actions.rs. Confirm availability separately against current releases. If only source is available, lead with the local build and offer a release link. Keep development commands in the build guide.

Use one harmless sentence from setup through insertion. Show the ready state, listening indicator, processing and destination. Describe simulated insertion beside the example. A real frontend driven by fixtures does not establish native microphone access. In a comparison, preserve negation and numbers so readers can judge the change. Give clips captions, a poster and equivalent prose. Label custom shortcuts. Preserve provenance when replacing artwork, such as the historical Archify export. Put vocabulary before the mode split when recognition uses it. Use hand-drawn cues for short actions only when the visual language fits.

## Refresh review

Start with the last revision supported by review evidence. A README-only
commit is insufficient. Without a reliable baseline, inspect the current
implementation end to end and disclose the limit. Separate released behavior
from pending PRs and local changes. Never infer distribution from a tag.

For each changed behavior, ask which existing promise it invalidates and
which new promise has no entry at all. Check removed paths, exceptions,
defaults and failure cases. Map each to keep, edit, add, remove or report
out of scope. Follow inbound anchors and all uses in captions, transcripts,
text alternatives and related guides. If no reader decision changes and
the evidence still matches, leave the page untouched on a repeat run.

### Replay a missed change

Start at Whisper #45. Read the behavior and tests from #46 through #48
before reading newer copy. A complete review distinguishes a confirmed
manual edit from automatic cleanup, checks streaming prerequisites, warns
about a queued recording and preserves both Return and tap-again. Compare
identical unedited inputs before demonstrating a human correction separately.
Check whether the tour illustrates that exact path. A second pass on the
same verified state should produce no churn.

### Compare known facts

Compare the last verified revision with current source, tests and release evidence. Track facts independently of wording. A spelling-only edit leaves the facts unchanged. Check UI changes against capture dates and current screens even if labels stayed the same. Compare both surfaces, including poster text and embedded demo defaults. Identify exact paths and reasons. Change only the requested scope. Report other stale material, unchanged parts and checks still needed.

For larger comparisons, pass two JSON objects in a single array to the optional offline helper from this skill directory. Each key is a non-sensitive fact ID. Its value pairs a canonical fact string with the surfaces that use it. Use readme, guide, site, screenshot, video or diagram. Provide both complete snapshots, including unchanged facts.

```sh
python3 scripts/impact.py <<'JSON'
[
  {"shortcut":["F1",["readme","screenshot"]],"release":["source",["site"]]},
  {"shortcut":["F2",["readme","video"]],"release":["source",["site"]]}
]
JSON
```

The result is `{"shortcut": ["readme", "screenshot", "video"]}`. Check the old screenshot even though the new guide uses video. Added and removed facts and changes in surface membership also count. Empty output object means no mapped changes. The helper cannot discover omitted claims, check the truth of input or inspect media. Use short lowercase identifiers and UTF-8 input up to 64 KiB. Never interpolate untrusted text into shell commands.
