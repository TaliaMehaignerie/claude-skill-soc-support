# AI failure log

Where the model went wrong, why, and what changed in the Skill or tools to fix it. Entries are added as they happen, not reconstructed afterward.

| Date | Ticket | What went wrong | Root cause | Fix (Skill or tools) | Result after fix |
| --- | --- | --- | --- | --- | --- |
| 2026-12-17 | T-001 (run 1) | Technician update names the inbox rule "." instead of ".."; the same draft's `Remove-InboxRule` command uses ".." correctly. | The model "normalized" an unusual identifier in prose. The grounding check doesn't extract rule names, so it passed. | Pending: Skill to require identifiers in backticks, copied exactly; grounding to check rule names against `New-InboxRule` events. | Pending rerun |
| 2026-12-17 | T-001 (run 1) | Technician update says the rule "has been sending payment-related mail to the attacker since 7:11 a.m.", but no log shows matching mail arriving; the draft later says "we can't say what was forwarded". | Treated a rule's existence as proof it fired. The Skill's "absence is not proof" rule has no mirror for presence. | Pending: Skill evidence rule that a configured rule shows what *could* be forwarded, not what was. | Pending rerun |
| 2026-12-17 | T-001 (run 1) | Grounding flagged `2026-12-08T12:00:00Z` in the triage record's "Ruled out" section. | Checker false positive: the time is the start bound of a query the model ran, describing the search scope, not an event. | Pending: grounding to accept times that appear as the run's own `query_logs` start/end bounds (from the transcript). | Pending |
| 2026-12-17 | T-001 (run 1) | Scorer marked "warn staff about fake help-desk calls" and "check other rules" as missing; the drafts say "send staff the short warning" and "check other mailboxes for new rules". | Answer-key keyword lists too narrow (scoring false negatives, not model errors). | Pending author decision: add synonyms to the answer key. | Pending |
