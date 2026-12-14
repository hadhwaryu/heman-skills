# Heman README

[All skills](../../../README.md#catalog) / [Extras](../README.md)

Help a new reader get one useful result from your repository. Name the reader and what they should be able to do.

> Heman README, audit the setup guide for someone installing this skills pack in Codex. Can they tell whether installation worked?

## From a finding to a fix

For this pack, a reader can check the installation from the repository root with the same [installer](../../heman-dev/scripts/install.py) that created the links.

```bash
python3 skills/heman-dev/scripts/install.py doctor --agent codex
```

A line such as `codex heman-dev: ok` means that link points to the expected skill. A conflict needs investigation. The check covers the local installation. Your client’s routing rules still determine when a skill runs.

An audit could flag an install guide that omits this check. A refresh could put the command and expected result beside the install step.

## Choose how much to change

| Request | Result |
|---|---|
| “Heman README audit” | Findings, evidence and recommendations. Files stay untouched. |
| “Heman README, update only the quick start” | A focused edit with verified steps and any untested assumptions called out. |
| “Heman README” | A refresh of the current README or a first draft if it’s missing. |

**Use when** you want a personal shortcut for creating or maintaining a repository README.

**Not for** publishing, building a website or changing application behavior.

**Invoke** `/heman-readme` or say “Heman README”. The command requires the installed [README Engineering v2](../readme-engineering/README.md) skill. It stops if the installed version is missing or incompatible.

[Skill instructions](SKILL.md)
