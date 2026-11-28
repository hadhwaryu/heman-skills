---
name: exec-summary
description: Turn technical findings, reviews, incidents, or project status into a one-page executive summary for VPs and business leaders, leading with the decision or ask, business impact, risk, and recommendation. Use when the user asks for an exec summary, leadership update, executive brief, or "explain this to my VP / the customer's leadership".
---

# Executive Summary

Executives read the first three lines and decide whether to read more. Write for that.

## 1. Identify the purpose
Decide which one this is, and say it in the first line:
- **Decision needed** – what you need them to approve, fund, or choose.
- **Risk to flag** – something that will hurt the business if ignored.
- **Status / outcome** – where things stand against what was promised.

Also identify the audience: internal leadership, customer leadership, or both. Customer-facing versions must not include internal names, hostnames, blame, or unreleased plans.

## 2. Translate technical into business terms
| Instead of | Say |
|---|---|
| Consumer lag of 2M messages | Orders are reaching the warehouse system 40 minutes late |
| p99 latency 800 ms | 1 in 100 checkouts waits almost a second |
| Under-replicated partitions | One more server failure could lose data |
| Migrated to managed Kafka | Removed 2 engineers' worth of maintenance work per month |

Quantify in money, time, customers, or risk wherever the inputs allow. Mark estimates as estimates. Don't invent numbers.

## 3. Structure (fits one page)

```
**Bottom line:** <the decision/ask/risk in one or two sentences>

**Why it matters:** <business impact, quantified>

**Where we are:** <2-4 bullets: status, what's done, what's at risk>

**Options** (only if a decision is needed)
| Option | Cost | Risk | Time |
|---|---|---|---|

**Recommendation:** <one option and the reason in one sentence>

**What we need from you:** <specific ask, owner, date>
```

## Rules
- Bottom line first. No background before it.
- Max one page; cut detail into a linked appendix or the technical doc.
- No jargon without translation; no acronyms the reader wouldn't use themselves.
- Confident and specific: "we recommend X", not "it might be worth considering X".
- Bad news stays clear: state the problem plainly, then the plan.
- If the `humanizer` skill is installed, run it on the draft. For a PDF, use the `tech-doc` skill.
