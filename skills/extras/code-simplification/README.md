# Code Simplification

[![Engineering](../../../docs/images/nav/extras.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Pin the edge cases with tests, then remove duplicate logic. Here, two checks become one expression that still accepts zero.

## Keep the meaning of zero

> Simplify the page size logic. Zero means show all rows. Only a missing value should use the default.

Start with the existing tests and a sample of the accepted inputs. Pin uncovered cases before editing.

**Example in JavaScript**

```js
// Before
if (size === undefined) return 25
if (size === null) return 25
return size

// After
return size ?? 25
```

Check that `undefined` and `null` still produce 25, while 0 and 10 pass through unchanged. The shorter-looking `size || 25` would break the zero case. Keep unrelated renames out of this pass.

[Design a regression test](../test-driven-development/README.md)

## When to use this skill

**Use when**<br>
A passing change is hard to follow or repeats the same rule.

**Not for**<br>
Changing the rule itself or redesigning a public API.

**Invoke**<br>
Ask to simplify a specific diff or function.

[Skill instructions](SKILL.md)
