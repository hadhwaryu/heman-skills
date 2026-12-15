# Project Showcase

[![Engineering](../../../docs/images/nav/extras.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Build a local page where visitors can try one feature. In the [offline Whisper example](assets/whisper.html), a switch shows what changes when a transcript is cleaned up.

## Try the example locally

Open `skills/extras/project-showcase/assets/whisper.html` from your checkout in a browser. Switch between **Raw** and **Smart**. The example uses stored text and needs no microphone or account.

| Mode | Opening words in the simulation |
|---|---|
| Raw | Can you, can you explain how temporal handles retries? |
| Smart | Can you explain how Temporal handles retries? |

The repeated phrase disappears and the product name gains a capital letter. The correction from 50 seconds to 15 stays intact in both versions.

## Build a preview for your project

> $project-showcase Build a local preview for our CLI. Let visitors choose a sample file and compare the command with its expected output. Show me how to open it on my machine.

Supply the repository or a brief, one supported example and any approved assets. Name an output location if it matters. A CLI preview can switch between fixed samples without running visitor input in a shell. Simulations carry a visible label.

Expect a local page, preview instructions and a record of checks covering the main interaction, keyboard access, phone and desktop layouts, and fallback content. The report flags environments that couldn’t be tested.

## Keep a release page current

Ask for an audit to identify stale screenshots, download links and claims without editing files. For shared evidence across a site and README, see the [release impact guide](../heman-readme/references/refresh.md).

**Use when** you want a local product demo, portfolio page or site review.

**Not for** deployment, visibility changes or replacing an existing site without permission.

**Invoke** `$project-showcase` with the project and the visitor’s main task. For README-only work, use [Heman README](../heman-readme/README.md).

[Skill instructions](SKILL.md)
