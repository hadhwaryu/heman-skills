# Humanizer

[![Human](../../../docs/images/nav/human.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Paste a sentence for a rewrite in chat. Naming a file instead edits it in place, so use pasted text if you want to compare drafts first.

## Try it with a sentence

```text
/humanizer
I just wanted to take a moment to let you know that I'll send the draft on Friday.
```

The reply can be as short as this.

> I'll send the draft on Friday.

The writer still owns the promise, and the deadline stays Friday. By default you get the final wording alone. Ask for notes if you want to see what changed.

## Keep the details that matter

> /humanizer Keep this casual. We’re hoping to send the draft on Friday, provided that the client has signed off by Thursday.

One possible edit is “We’re hoping to send the draft Friday if the client signs off by Thursday.” The uncertainty matters. Changing *hoping to* to *will* would turn a tentative date into a commitment.

A short sample of your own writing helps the editor match your rhythm. Name the recipient if it affects the tone.

## Work on a file

Save the first sentence in `draft.md` and ask for `/humanizer draft.md`. Humanizer edits that file in place. It preserves code blocks, inline code, commands, paths, frontmatter, data and link targets.

**Use when** you want a second pass on pasted prose or a named draft.

**Not for** automatic editing during coding or review. For a development document, identify the exact file to edit.

**Invoke** `/humanizer`, `@humanizer` or “humanizer” explicitly.

[Skill instructions](SKILL.md)
