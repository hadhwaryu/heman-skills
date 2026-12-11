# README design playbook

## Inspiration (reference, not copied assets)
- [Awesome README](https://github.com/matiassingers/awesome-readme): curated examples.
- [Best README Template](https://github.com/othneildrew/Best-README-Template): section organization.
- [README AI](https://github.com/eli64s/readme-ai): repository-aware generation.
- [Supabase](https://github.com/supabase/supabase), [Appwrite](https://github.com/appwrite/appwrite): product positioning.
- [Dify](https://github.com/langgenius/dify), [LangGraph](https://github.com/langchain-ai/langgraph): AI workflows.
- [Temporal](https://github.com/temporalio/temporal): infrastructure and durable execution.
- [Excalidraw](https://github.com/excalidraw/excalidraw): demonstrations.
- [Mermaid](https://github.com/mermaid-js/mermaid), [Shields](https://github.com/badges/shields): diagrams and badges.
Review current examples if accessible; never copy branding or claim affiliation.

## Project profiles / adaptable outlines
| Profile | First screen | Body sequence |
|---|---|---|
| AI agent | Actual workflow/demo | Problem, agent/tool boundaries, architecture, quick start, evals, limitations |
| Enterprise system | Business outcome and system diagram | Use case, boundaries, failure recovery, deployment, observability, security |
| Developer CLI/framework | One working command | Install, examples, capabilities, extension points, configuration, contribution |
| Desktop app | Actual screenshot or short demo | Workflow, install, OS support, permissions, privacy, troubleshooting |
| Web/mobile app | Real product view | User journeys, setup, architecture, data handling, accessibility |
| Library/SDK | Minimal API snippet | Install, API examples, compatibility, errors, tests, license |
| Research/data | Reproducible output | Method, sources, pipeline, reproduction, validation, limitations |
| Infrastructure | Topology | Requirements, deploy locally, operations, failure modes, security |

## Visual system
Use a restrained single accent (teal, blue, amber or slate), strong hierarchy, generous space, and a local SVG banner only when it improves recognition. Keep diagrams readable at 320px, split complex graphs, use descriptive alt text and do not rely on color alone. Use real screenshots with sensitive information removed. Label synthetic examples. Prefer GitHub-native Markdown and Mermaid, avoid scripts, trackers, remote fonts and badge walls. Never fake CI passing or downloads. Keep the first screen useful without images. Verify actual rendered README in both themes where possible.

## Example: One outing, from bill to repayment

The [Hisab AI README workflow](https://github.com/hadhwaryu/hisaab-ai#one-outing-from-bill-to-repayment) demonstrates a single reader-facing product flow. Use this pattern when a reader needs to understand what changes after a user action. Show the ordinary path first, including visible state changes, and link to the architecture or product rules for exceptions and implementation details. If consolidating an existing README, preserve unique historical diagrams in linked docs when they are still needed.

Use a vertical layout and short node labels for phone widths. Give color a consistent meaning, add text for pending and optional states, and make optional steps visually distinct. In this example, the dashed gray node is optional, green marks the ordinary path, and amber marks awaiting confirmation. Adapt the palette and labels to the product. Check the rendered diagram in light and dark themes at phone and desktop widths.

```mermaid
flowchart TD
    A[Suggest next payer · optional] --> B[Record bill and confirm split]
    B --> C[Mock group post appears]
    C --> D[Report external repayment]
    D --> E[Post shows awaiting confirmation]
    E --> F[Confirm receipt]
    F --> G[Post shows updated balance]

    classDef optional fill:#f0f2f1,stroke:#52645d,color:#24352f,stroke-dasharray:4 3;
    classDef main fill:#164e3b,stroke:#43866f,color:#ffffff;
    classDef pending fill:#ffe3a3,stroke:#986500,color:#382600;
    class A optional;
    class B,C,D,F,G main;
    class E pending;
```

## Quality rubric
| Dimension | Points | Full-credit evidence |
|---|---:|---|
| Technical accuracy | 20 | Claims trace to implementation and tests |
| Architecture | 15 | Real boundaries and meaningful design decisions |
| Visual presentation | 15 | Clear hierarchy, accessible assets, responsive preview |
| Reproducibility | 15 | Safe quick start actually verified |
| Value proposition | 10 | Specific audience, problem and outcome |
| Security/privacy | 10 | No sensitive material, clear trust boundaries |
| Demonstrations | 10 | Real or explicitly synthetic reproducible example |
| Navigation/maintenance | 5 | Valid links, focused structure, license preserved |

Score each dimension 0 to its maximum, citing evidence and deductions. Unknown is not full credit. Critical blockers override total. A score is a review judgment, not an automated certification.
