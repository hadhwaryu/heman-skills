# Feature specification

Heman Dev (`heman-dev`) owns the approval and branch promotion gates.

1. Read the repository guidance, related features, and architecture and security docs. Identify what the existing interface already answers.
2. Use the request and repository evidence first. Interview the user only about unresolved decisions that materially affect scope, behavior, failure handling or verification. Batch up to five questions. Record explicit scope exclusions.
3. Write `docs/features/<slug>.md` or the project's existing spec location. Mark it proposed. Number observable requirements and map each to tests. Record new inputs, outputs, secrets, external writes, and a manual acceptance check.
4. Show the written spec and ask for approval only if required and still outstanding. Record any matching explicit preapproval. Record the exact reviewed Markdown with `record ID spec PATH` before
   `approve-spec ID SLUG`. If the proposal changes, review and record it
   again before promotion. After approval, mark it approved in the journal. Record the
   approved plan with `record ID plan PATH` before entering build.

Reuse resolved conversation and specialist decisions with their source.
Record the scope revision. Reopen only requirements affected by a material
change. Selecting a direction alone never approves implementation.
