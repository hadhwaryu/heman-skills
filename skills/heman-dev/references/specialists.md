# Specialist handoffs

For repository work the lead routes even a direct specialist request by
intent. Use the same session for the same coding job. Discussion, audit,
critique and status stay read-only without starting a session. Resolve
the exact installed specialist and check freshness before use. Respect its
invocation rules. Keep unrelated standalone work independent, including
Humanizer, which requires explicit invocation.

## Choose only the expertise needed

| Question | Specialist |
| --- | --- |
| What still needs deciding? | idea-refine for exploration, domain-modeling for terminology |
| How do we validate this change? | debugging-and-error-recovery for reproduction, test-driven-development for the seam |
| Where can work split? | api-and-interface-design for contracts, incremental-implementation for slices |
| Is this UI usable? | frontend-ui-engineering for implementation, accessibility-engineering and browser-testing-with-devtools for verification |
| Is the change safe and efficient? | security-and-hardening or performance-optimization for a specific risk |
| Does a consequential assumption hold? | doubt-driven-development for a targeted challenge |
| Can the verified implementation be simpler? | code-simplification within scope |
| How do we recover context? | context-engineering for handoff |
| Who reviews? | architecture-review for design, code-review for the independent delivery verdict |

A skill can run on the lead. Use the [worker contract](agent-orchestration.md)
only for a real assignment. No recursive delegation. Give the specialist the
phase, objective, exclusions, resolved decisions and evidence, outstanding
questions, allowed resources and required checks. Preserve its safety rules
and limit all actions to the current assignment. Return any material unknown
to the lead once. Never initiate another approval interview.

## Keep the boundary through setup and return

- For an Impeccable critique, inspect permitted evidence. Skip setup writes
  including caches inside the project, installs and generated design files.
  If a required step cannot run safely, report the gap. For an approved UI
  change, coordinate shared setup once and check final renders at requested
  sizes. Heman Design's publishing restriction applies to that specialist.
- Heman README passes the existing brief to readme-engineering. A requested
  README refresh grants no site creation, deployment or publication. Keep a
  project-showcase preview local unless additional action was authorized.
- If a requested specialist is unavailable, report which checks or work
  depend on it. Continue unaffected work. Keep missing mandatory gates open.
- Return the assignment revision, findings, changes, checks, failures and
  remaining risks. The lead resumes the original job, verifies the result,
  and follows the requested endpoint. A specialist's completion or suggestion
  cannot authorize Git activity, external review, publication or merge.
