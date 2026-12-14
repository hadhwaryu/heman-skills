# Code Review

[All skills](../../../README.md#catalog) / [Situational](../README.md)

Get a verdict on a change and the smallest concrete example that explains each finding.

**Use when**<br>
You want a read-only check of a diff, branch, pull request or named files.

**Not for**<br>
Choosing a system design. Use [Architecture Review](../architecture-review/README.md).

**Invoke**<br>
Name the revision or supply the diff. Include the expected behavior and any linked acceptance criteria.

## What would break?

> Review this pagination diff. A user should see each result exactly once, including when several records share a timestamp.

**Illustrative finding · Request changes**

**Blocker** · `results.py:42` sorts by timestamp alone and fetches records strictly older than the last timestamp on the page. If three records share a timestamp and the page holds two, the third disappears.

**Suggested fix** · Order by timestamp and a unique ID. Use both in the cursor and test that all three IDs appear once across two pages.

## Standalone and delivery reviews

A standalone review can focus on named files. An independent delivery review needs a fresh reviewer who did not contribute, the target branch and verified full base and head commit IDs. It covers the whole change. An incomplete or stale comparison requires a new review.

[Independent review procedure](../../heman-dev/references/independent-review.md) · [Skill instructions](SKILL.md)
