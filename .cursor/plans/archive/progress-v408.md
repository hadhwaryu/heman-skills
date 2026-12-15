# Version and step timings in Heman Dev 4.0.8

User approved the SKILL.md update and timing summary for hadhwaryu/heman-skills
main at 355de846e62de0823ec4b85d5aa34cd8be5ced1a, session d26f40de124040e4b482c2da1730da08.
Standing delivery covers review, publication, corrections and CI. Human review
and merge required. No installation or changes to workflow gates.

1. Pin the new headers, chat coverage and timing rules in test_v3_workflow.py
   and test_skill_readmes.py. Confirm the old instructions fail.
2. Update the skill, workflow and orchestration examples, README and changelog.
   Check the loaded version, completed step at transitions, final step,
   separate waits, parallel work and unavailable readings with offline tests.
3. Verify the full suite, scans and clean diff. Obtain independent review
   of the exact commit before opening the PR.
