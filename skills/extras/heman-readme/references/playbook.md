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

For substantial visual work, use the [design review](redesign.md) to select and test a direction. Apply the rubric below to the rendered result.

## Visual system
Start with the project’s logo, interface or existing diagrams. Choose a primary color for the next step and add complementary colors only where they distinguish useful groups. Reuse each color for the same purpose across navigation and diagrams. Reserve status colors for verified states when readers could mistake them for health indicators. A quiet palette works well for a short guide.

Leave room around the title and use a local SVG banner only when it improves recognition. Keep diagrams readable at 320px, split complex graphs, use descriptive alt text and do not rely on color alone. Use real screenshots with sensitive information removed. Label synthetic examples. Prefer GitHub-native Markdown and Mermaid, avoid scripts, trackers, remote fonts and badge walls. Never fake CI passing or downloads. Keep the first screen useful without images. Verify actual rendered README in both themes where possible.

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

## Make the reader’s decision visible

- In ten seconds a visitor should know the outcome and fit. In a minute
  they should see proof and the next action. In five minutes they should
  know how to try it, recognize success and recover. Link deeper material.
- Replace feature labels with actions and visible results. “Select a name
  and say its replacement” teaches more than “inline editing support”.
  Read aloud, remove generic superlatives and keep one home for each fact.
- Borrow the directed captions in [bat](https://github.com/sharkdp/bat),
  the maturity signal in [AeroSpace](https://github.com/nikitabobko/AeroSpace)
  or symptom-based help in [Maccy](https://github.com/p0deje/Maccy) only
  where they solve a similar problem.
- A clip shows motion. A comparison shows the difference for identical input.
  A decision diagram shows alternatives. A data-flow diagram shows where
  private data goes. A component diagram explains ownership. Use static
  local SVG for precise stable artwork and Mermaid for changing flows where
  supported. Supply a caption explaining what to notice. Keep text useful
  with images disabled and motion off.
- Match badges to real evidence and a useful destination. Verify CI against
  an active workflow, release against a published artifact, platform against
  requirements and license against the actual file. Separate model terms
  from software terms. Omit unsupported badges and empty sections.

## Badge row and expandable visuals

Under the title and one-line promise, group facts and actions by what readers need first. Center the rows under a centered wordmark or follow the existing left alignment. Omit empty rows.

- **Fact row** — Use a compact two-tone repository badge style. Pair a familiar icon and neutral label with a colored value, such as License and MIT. Link each badge to its evidence. Use a local static SVG for fixed facts when appropriate.
- **Action row** — Put useful destinations on a separate line with a little more space. Use short verbs, solid fills and consistent heights. Give the primary action the strongest contrast. For one action, a plain text link beside the first example often works better.

For example, a desktop app could pair charcoal labels with blue version and violet platform values, then offer **Download** in blue and **View demo** in slate. Verify the release and demo first. A small CLI with a working install command can skip both rows. Remove repeated links and keep the first result easy to find.

Check the rendered header at 320px and desktop widths in light and dark themes. Allow wrapping between badges. Keep icon size, text baseline, spacing and contrast consistent. Never use an icon as the only label. Give linked images meaningful alt text, follow each destination and confirm the next step stays clear with images disabled. Report any unverified views.

Place a diagram or demo in one disclosure with a descriptive summary. Keep headings, setup steps, warnings and equivalent text visible outside it. Use this pattern on GitHub with real project assets.

```html
<details open>
<summary>How a draft reaches the editor</summary>

<p align="center">
  <img src="docs/flow.svg" alt="A confirmed edit skips cleanup before the destination check.">
</p>

</details>
```

Start disclosure, summary and paragraph blocks at column one. Indent inline HTML children two spaces inside each block. Keep blank lines around Markdown inside HTML. Align list continuations with the first word. Check for accidental code blocks, clipped icons and broken nested lists. Open the rendered page with no interaction, then close and reopen every panel. On surfaces without disclosure support leave media visible. Reserve collapsed panels for optional text.

## The ten-second test

Read just the first screen at phone width. Can a newcomer name the product, tell whether it works on their system and explain what one example accomplishes? Replace generic benefits with a visible difference. For a speech editor, show what happens to a spoken correction using the same input twice. For a library, show the value returned by one call.

Follow the shortest path to first success. If a reader needs to compare six options before acting, give a verified starting choice and put the alternatives beside the decisions that call for them. Explain jargon on first use. Keep each fact in one primary location and link back. Group fixes by symptom. Check that headings alone tell a coherent story.

Keep the first demo open. Hide optional text such as legacy migrations when it competes with everyday controls. Never hide a consequential default. Add architecture, limitations and technology choices only when they help a reader decide, troubleshoot or contribute.

## Quality rubric

| Dimension | Points | Evidence |
|---|---:|---|
| Product clarity and differentiation | 20 | A reader explains the distinctive result |
| Writing and editing | 15 | Specific verbs, consistent examples, no repetition |
| Visual storytelling | 15 | Accessible proof sized for the reader’s device |
| First success | 15 | Verified steps, expected result and recovery |
| Technical depth | 10 | Real design tradeoffs and paths into source |
| Trust and transparency | 10 | Relevant limits, permissions, data and costs |
| Navigation and readability | 10 | Readers can find setup and deeper material |
| Maintainability | 5 | Changed facts traced across examples and assets |

For visual storytelling, award up to five points each for a legible first
screen, a demonstrable result on this page and a clear path through the
example at both sizes and in both themes. Deduct for each observed gap.
A simple input/output pair can carry all three without artwork. For a
GitHub target, verify the actual page as described in the [design review](redesign.md).
A score of 95 or higher requires verified views and at least 14/15 here.
Otherwise cap the reported score at 94, show the raw sum and explain the
limiting factor. Label incomplete rendering evidence provisional.

Keep visual storytelling at 15 points. Adapt other weights before scoring when a profile warrants it. Keep 100 total
and the same weights for both readings. Cite evidence and deductions.
Aim for 95 when evidence supports it. A missing first action, cancellation or recovery step that risks data loss blocks readiness regardless of score. Unknowns cannot earn full credit. False claims, misleading
media, missing required notices, privacy leaks, broken links or setup,
empty sections and unresolved placeholders block readiness at any score.
