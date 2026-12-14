# One example across the README and site

Keep a short brief in the conversation unless the user requests a file. Include audience, promise, first example, next action and constraints. Attach a revision and source location to each claim. Record where it appears, whether it was observed, measured, simulated, planned or unverified, and any limitation. For media include the source, permitted use, accessible description and associated facts. Never carry private paths, secrets or unapproved material into public output.

## Worked example

A Mac user wants to dictate into an editor. On Heman Whisper revision 71afe82, check the default shortcut in src-tauri/src/settings.rs and the model readiness and cleanup deadlines in src-tauri/src/actions.rs. Confirm availability separately against current releases. If only source is available, lead with the local build and offer a release link. Keep development commands in the build guide.

Use one harmless sentence from setup through insertion. Show the ready state, listening indicator, processing and destination. Describe simulated insertion beside the example. A real frontend driven by fixtures does not establish native microphone access. In a comparison, preserve negation and numbers so readers can judge the change. Give clips captions, a poster and equivalent prose. Label custom shortcuts. Preserve provenance when replacing artwork, such as the historical Archify export. Put vocabulary before the mode split when recognition uses it. Use hand-drawn cues for short actions only when the visual language fits.

## Refresh review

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
