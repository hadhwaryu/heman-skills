---
name: star-story-bank
description: Build and maintain a bank of STAR interview stories from real projects, and pick the best-fitting stories for a specific role, company, or behavioral question. Use when preparing for interviews, answering behavioral questions, or turning a project or win into an interview story.
metadata:
  version: "1.0.0"
---

# STAR Story Bank

Goal: 12–15 strong, provable stories that cover the common behavioral themes, reusable across interviews.

## Where stories live
- Stories folder: `~/.agent-skills/career/stories/` (one Markdown file per story, from `templates/story.md`). Create the folder if it doesn't exist.
- If `~/.agent-skills/career/profile.md` exists, read it for target roles, metrics, and writing rules.
- Stories are personal: never save them inside a public repository.

## Mode 1: Add a story
1. Ask for the raw material in one short list: project, the user's role, the problem, what they personally did, the outcome with numbers, what they'd do differently. Never invent metrics; if a number is missing, ask once, then write the line without it.
2. Write it in STAR form with the template:
   - **Situation** – 1–2 sentences of context; describe clients generically ("a top-10 US insurer").
   - **Task** – what they specifically owned.
   - **Action** – 3–5 concrete steps in first person singular ("I", not "we"). The longest part.
   - **Result** – quantified outcome plus business impact.
   - **Learning** – one sentence.
3. Tag themes and the roles it fits.
4. Add a 60-second spoken version and a 2-minute version.
5. Save as `stories/<short-slug>.md`.

## Mode 2: Prep for an interview
1. Get the role, company, and job description (or the specific question).
2. Map likely questions to themes.
3. Pick the best story per theme; don't reuse one story for two questions in the same interview loop.
4. Output a table: question → story → opening line → the number to land.
5. Flag gaps: themes the role needs where the bank has no strong story, and suggest which past project could fill each.

## Themes to cover
Customer escalation turned around · Hard technical problem / debugging · Architecture decision under constraints · Influencing without authority · Driving adoption · Conflict with a stakeholder · Failure and what changed after · Ambiguity turned into structure · Delivering under a deadline · Teaching or enabling a team · Data/AI initiative end to end · Commercial impact (revenue, renewal, cost saved).

## Rules
- First person singular: the user's actions, not the team's.
- No client names or confidential numbers; use ranges or percentages if exact values are sensitive.
- Plain language, short sentences, no buzzwords (same banned list as `linkedin-profile-writer`).
- Results are checkable claims, not adjectives.
