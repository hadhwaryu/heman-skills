# Heman README

[![Personal](../../../docs/images/nav/personal.svg)](../../../README.md#personal) · [Engineering](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Turn a working example from your repository into a quick start. Show readers what to run, what success looks like and how to recover if it fails.

> Heman README, update the README with the latest changes.

One request covers research, copy, diagrams, rendered checks and reader feedback.
If the last release only refactored internals, the best result may be no edit.

## Ask for a redesign

> Heman README, redesign this guide for someone evaluating the CLI. Show one command and its output. Check the logo, diagrams and phone layout. Aim for 95/100 and explain any deductions.

The skill compares two ways to tell the story, checks the current artwork and tests the result with a new reader when available. A diagram can stay if it helps the reader make a decision. A row of badges cannot stand in for a working example.

For example, a guide that says “supports offline search” leaves a user guessing whether it needs the network. A stronger version asks the reader to save *Cedar trail*, disconnect, search for `cedar` and check that the saved note appears. This is an illustrative acceptance test. Run it against the actual product before claiming it works.

> Heman README, audit the rendered GitHub homepage. Can a reader recognize the logo at icon size, trace the workflow and safely paste the first example? Leave files alone.

The review names the revision and views inspected. A local preview gives a provisional assessment. A 95/100 rating requires at least 14/15 for visual storytelling and verification on the target page. A short library guide can earn full credit with a clear example alone.

See the [design review](references/redesign.md) and [acceptance exercises](evals/README.md). The score is an editorial assessment with evidence and deductions. The offline checker only catches structural problems.

## What a new reader should learn

A dictation guide can explain every model and still leave someone wondering how to cancel a recording. Heman README checks what a reader can do from the page. It puts verified everyday actions near the first example, separates optional setup and keeps advanced exceptions out of the way.

## How the header adapts

A desktop app might show its release and supported platforms in compact badges, with **Download** and **View demo** on a separate line. A command-line tool might lead with a single copyable command. Heman README draws colors from the project, checks where each link goes and reviews the layout on small and large screens in both themes.

## From a finding to a fix

For this pack, a reader can check the installation from the repository root with the same [installer](../../heman-dev/scripts/install.py) that created the links.

```bash
python3 skills/heman-dev/scripts/install.py doctor --agent codex
```

A line such as `codex heman-dev: ok` means that link points to the expected skill. A conflict needs investigation. The check covers the local installation. Your client’s routing rules still determine when a skill runs.

If the check passes but the skill is missing, restart the client and try naming the skill directly. For automatic coding requests, check [Heman Dev routing](../../heman-dev/README.md#automatic-routing).

## Choose how much to change

| Request | Result |
|---|---|
| “Heman README audit” | Findings, evidence and recommendations. Files stay untouched. |
| “Heman README, update only the quick start” | A focused edit with verified steps and any untested assumptions called out. |
| “Heman README” | A refresh of the current README or a first draft if it’s missing. |

**Use when** you want a personal shortcut for creating or maintaining a repository README.

**Not for** publishing, building a website or changing application behavior.

**Invoke** `/heman-readme` or say “Heman README”.

## Upgrading

Heman README includes the [playbook](references/playbook.md), [refresh
review](references/refresh.md) and offline checks. Existing installations
can retire the old README Engineering link after verifying that it points
to this pack. Preserve custom files and unrelated links. Restart the client
to refresh discovery.

[Skill instructions](SKILL.md)
