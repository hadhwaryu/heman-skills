# Owner-approved sensitive delivery

Session 985aab40abde4871b865236d4bf2110c, revision 1, hadhwaryu/heman-skills
main at 094547852ce4068a856c4ee965dc32b796e862fd. The owner explicitly
requested implementation of the proposed workflow, PR and corrections.
One cohesive policy PR. Human review and merge for adoption. No live activation,
rule changes, enrollment, pilot, other PR adoption or credential changes.

- Start with failing tests for signed scope, exclusions, expiry, revocation
  and fresh review. Add the operator module and production integration patch
  under automation. Check against a temporary copy with simulated evidence.
- Align global instruction template, repository and Heman Dev guidance and
  security docs. Confirm manual fallback and unchanged routine behavior.
- Run full pytest and scans, review the clean commit independently and
  publish only that candidate. Monitor CI and preserve the human merge gate.
