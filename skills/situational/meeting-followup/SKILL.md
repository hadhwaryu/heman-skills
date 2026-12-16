---
name: meeting-followup
description: Turn meeting notes, transcripts, or rough bullets into a structured recap with decisions, action items (owner and due date), open questions, and risks, plus a ready-to-send follow-up email. Use when the user shares meeting notes or a transcript, or asks for a recap, follow-up email, or action items.
metadata:
  version: "1.0.0"
---

# Meeting Follow-up

## 1. Extract
From the notes or transcript, pull out only what was actually said:
- **Decisions** – what was agreed, and by whom if stated.
- **Action items** – task, owner, due date. If the owner or date is missing, write `Owner: TBD` / `Due: TBD` and list it under open questions. Never assign owners or dates yourself.
- **Open questions** – unresolved items and who is expected to answer.
- **Risks / blockers** raised.
- **Key technical details** worth keeping (numbers, configs, versions, environments).

Ignore small talk and repeated points. If the notes contradict each other, flag it instead of choosing.

## 2. Produce two outputs

### A. Recap (for your notes or the ticket)
```
# <Meeting title> – <date>
Attendees: <names/roles if given>

## Decisions
- 

## Action items
| # | Action | Owner | Due |
|---|---|---|---|

## Open questions
- 

## Risks / blockers
- 

## Notes
- 
```

### B. Follow-up email (ready to send)
- **Subject:** `<Topic> – recap and next steps (<date>)`
- Opening line: thanks plus the purpose of the meeting, one sentence.
- Decisions as short bullets.
- Action items as a list with owner and date; the sender's own items first.
- Open questions addressed to the person who should answer.
- Close with the next touchpoint (date of next meeting or check-in) if known.
- Under 200 words unless there were many action items. No filler like "hope this finds you well".

## Rules
- Customer-facing email: no internal-only details, pricing discussions, or internal names unless the user says they were in the meeting.
- Keep the user's voice: match the formality of their notes. If the `humanizer` skill is installed, apply it to the email.
- If the user's team uses a ticket tracker, offer the action items as ready-to-paste tickets.
