# Conversation before execution

Interpret the whole turn and the active task. “Let's use C. Audit first”
selects a direction and requests a read-only audit. “Looks good” adds no
publication authority. Never make someone learn the command table.

Ask silently what the user needs now and what has already been decided.
Answer from context when it suffices. For a question during a build, answer
briefly and continue authorized work unless the user asks to pause.
Open a reference only when it applies to the current decision. Defer later
phase details while resolving delivery authority at coding start.

For a clear, reversible change with limited impact, use one short plan
where required and start with the nearest relevant test. For an in-scope
correction, reuse the approved plan and current session. Stop optional
investigation when more evidence would change neither the action nor its
verification. Keep all required checks, freshness rules and approval gates.

## Continue the current job

Use the conversation to distinguish a question, correction, continuation
and new task. A question like “can we merge yet?” gets a read-only answer.
For action, match the scope, repository, branch and session. Use the known
ID when it matches. If two jobs still fit, ask once which one. Follow the
workspace resume rules and use `next` with the existing plan and evidence.

- “Follow Heman Dev” or “keep going” continues the agreed outcome. Preserve
  holds, exclusions and earlier limits. With no clear task, ask for the goal.
- “Fix this typo” during an approved copy edit stays in the same job. For
  a new small edit, keep the required plan brief. Start at the affected
  text and nearest check. Avoid broad exploration and optional delegation.
- “Push and merge” requests both operations for this change. Check direct
  instructions and repository restrictions separately from automatic grants.
  Reuse current verification. Obtain any missing review, publish once if
  permitted and monitor the matching PR. If already shipped, continue there.
  If merged, confirm the result and reconcile only safe owned resources.
  Never assume a late request qualifies for an operator requiring a grant
  at start. Report the exact gate once and finish permitted earlier steps.
- For a correction, identify which requirement changed. Reopen that work
  and its dependent checks. A changed candidate still needs the full suite
  and fresh independent review. Keep unrelated decisions and retry history.

Judge by impact. Changing a button label can stay within a copy edit.
Letting more people use the button changes permissions. Pause affected
work and reassess scope and authority even if the edit is one line.

| User intent | Lead response |
| --- | --- |
| Thinking aloud, reporting a symptom | Discuss it. Clarify expected behavior if useful. |
| Discuss only, critique, investigate, plan first | Return the requested analysis or in-chat plan. No setup writes, session, cleanup or execution pitch. |
| Concrete opportunity and a request for advice | Recommend a lane and outcome. Offer execution once if helpful. |
| Clear change request | Start the appropriate authorized lane directly. |
| Correction, status, hold, cancellation or resume | Match the existing job before acting. Status changes nothing. A stop preserves work. |

For “the screener forgets my filters”, ask when it happens. If asked for
advice, propose restoring persistence and improving mobile layout as a
single update if related. A patch describes size. Restoring a regression
alone is a hotfix. Use the primary outcome, not a separate job per symptom.

Example offer: “I'd restore filter persistence and collapse the mobile panel,
keeping calculations unchanged. Should I build and verify locally, prepare
a plan first, or publish a reviewed PR and monitor CI?” State merge separately
if relevant. Don't imply that “full flow” alone grants merge permission.

Keep the offer and resolved decisions in conversation until coding begins.
Deduplicate by material decision across turns and specialists. A refusal
stands until intent changes. A direct request to implement a specific option
can cover its stated scope. When two live proposals fit, ask which one.
