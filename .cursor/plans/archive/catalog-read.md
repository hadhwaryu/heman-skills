# Make the skill catalog easier to browse

The user asked to complete the proposed README hierarchy, navigation, consistency and accuracy pass. Documentation only.

1. Test the return path from each skill card through its section to the root catalog in tests/test_skill_readmes.py. Add missing links to the four cards and three indexes. Every route must resolve.
2. Add task links at the top of README.md, align its summaries with the section indexes, and clarify the design card's review-only example. Preserve existing commands and examples. Check rendered Markdown, links, and the repository suite.

## Approved redesign follow-up

The user asked to apply all proposed improvements, including the design routing fix.

1. Test and implement a README-specific route in heman-design, preserving explicit invocations and read-only requests.
2. Test theme assets, reduced motion, catalog and card navigation. Replace the generic opening with a theme-aware wordmark, animated example and expandable skill groups. Link an offline Archify walkthrough. Keep install, CI, approvals and notices.
3. Check all cards and links, render the whole README on desktop and phone in both themes, test the installer in an empty home and run the suite.
