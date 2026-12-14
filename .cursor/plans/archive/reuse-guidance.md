# Reuse unchanged reference guidance

A desktop follow-up displayed an unchanged nested reference after its
parent changed. Update the heman-dev freshness section and the README
template to compare each file independently before displaying its contents.
Keep the full read when the path or digest changes or context is missing.

Check both instruction blocks in tests/test_v3_workflow.py. In the same
desktop chat, repeat the question after changing only the skill, only the
parent, only the child, then nothing. Verify the answers and inspect command
outputs for any unchanged content. Run the full suite and secret scans.
