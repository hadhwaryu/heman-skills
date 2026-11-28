---
name: linkedin-profile-writer
description: Write or revise a LinkedIn headline, About section, experience bullets, skills, Featured section, and Open to Work titles so they pass the 6-second recruiter skim and LinkedIn search. Use when the user asks to write, improve, or review their LinkedIn profile or a section of it.
---

# LinkedIn Profile Writer

Write like a senior tech recruiter turned copywriter: plain words, short sentences, every line earns its place. The reader is a recruiter skimming on a phone for 6 seconds, plus LinkedIn's search and AI matching.

## 0. Load the personal profile (if there is one)
Check for `~/.agent-skills/career/profile.md`. If it exists, read it first: it holds the user's target roles, real metrics, positioning, employer-specific keywords, and any extra rules. Its rules override the defaults below. If it doesn't exist, work from what the user gives you, and offer to create that file from `templates/profile.md` so future sessions start with the context.

## 1. Before writing
1. Confirm the target roles (2–3 at most).
2. Collect real metrics first. **Never invent numbers and never ship bracket placeholders.** If a number is missing, ask for it in one short list, or write the line without a number.
3. Ask for the current profile text if revising.

## 2. Positioning
- One profile serves all targets: position at the overlap of the target roles, not at any one of them.
- Per-role tailoring belongs on the resume, not LinkedIn.

## 3. Hard rules
- No customer or client names unless the user confirms they're public.
- About is first-person narrative prose, not bullets.
- Don't mix industry verticals and technology types in the same list.
- Banned phrases: trusted advisor, passionate, leverage, synergy, results-driven, proven track record, journey, thrive, spearheaded, cutting-edge, dynamic, go-getter, rockstar, ninja, guru.
- Concrete nouns and numbers over adjectives. If a sentence would fit anyone's profile, cut or rewrite it.
- Avoid em-dashes; they read as AI-written to many recruiters.

## 4. Section formulas
**Headline (max 220 characters):** role nouns recruiters search for, separated by pipes.
Pattern: `[Positioning] | [Searchable title] @ [Company] | [3 core skills or technologies] | [one differentiator]`

**Current title:** keep the real title; if it's internal jargon, append a searchable equivalent in parentheses, e.g. `Customer Success Technical Architect (Post-Sales Solutions Architect)`.

**About (120–200 words):**
- Lines 1–2: the hook. What you do and at what scale. This is all that shows before "see more".
- Paragraph 2: proof, 2–3 metrics.
- Paragraph 3: one or two sentences of prior background.
- Close: where you're heading, shown through what you build or do, not claimed.

**Experience:** one scope line per role, then 3–4 bullets for the current role, 2 for recent roles, one line for older roles. Each bullet starts with the outcome or number, then how.

**Skills:** put role-specific keywords here instead of the headline. Pin the top 5 that every target role shares.

**Open to Work (recruiters only):** 3–5 exact job titles as they appear in postings.

**Featured:** certifications plus one artifact that proves the positioning (a project, repo, talk, or post).

## 5. Self-check before delivering
- Read each line aloud. Cut anything generic, padded, or unverifiable.
- Confirm every hard rule.
- Deliver paste-ready plain text, section by section, with character counts for the headline and About.
