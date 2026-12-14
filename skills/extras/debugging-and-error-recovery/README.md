# Debugging and Error Recovery

[All skills](../../../README.md#catalog) / [Extras](../README.md)

Reduce an intermittent or persistent failure to a repeatable check that distinguishes competing explanations.

## Where did the final row go?

> Our CSV importer drops the last record on some files. Reproduce the failure and explain the cause before changing code.

Provide a synthetic file, the expected record count and the exact import command or test. Start with the smallest example that still loses a row.

**Example investigation**

| Hypothesis | Change one thing | Prediction |
|---|---|---|
| The parser waits for a line break | Append a newline | Last row returns |
| A quoted field confuses parsing | Replace it with plain text | Count recovers |
| Batch processing loses the remainder | Change the batch size | Loss moves to a different row |

If only the newline changes the result, inspect how the parser finishes the last record. Confirm the mechanism before patching. When a fix is in scope, test both endings and rerun the importer suite.

[Keep the reproduction as a regression test](../test-driven-development/README.md)

## When to use this skill

**Use when**<br>
A previous fix missed the cause or several components could explain the symptom.

**Not for**<br>
An obvious typo with a single known correction.

**Invoke**<br>
Ask for a diagnosis and include the smallest failing example you have.

[Skill instructions](SKILL.md)
