# Future work

Work found during the build that byoo does not need in order to be used, and which the ACE decided not to do now. Each item says what it would do, why it was set aside, and where its partial work is. The parent's behaviour (the code before the item) stays the reference: what the parent does today is acceptable, and these items would only improve it. WP7 ranks them among the recommended future work. Each item has a GitHub issue.

| Item | What it would do | Why set aside | Partial work |
|---|---|---|---|
| FW-1 (was WP6b-A14f-1) | Coupling calls: a wrong-kind value gives a one-line reason instead of Python's own TypeError or AttributeError | Python's own exception on a wrong-kind argument is acceptable library behaviour, and the parent already raises | branch `WP6b-A14f1` (writer stopped part way) |
| FW-2 (was WP6b-A14f-2) | Tiers and waivers: the same, for TierSet, Waiver, WaiverRule, WaiverRoute and WaiverDesk | as FW-1 | branch `WP6b-A14f2` (writer stopped part way) |
| FW-3 (was WP6b-A14g) | Collaborators an author supplies (port, clock, judge): a raise at use becomes a bounded reason | as FW-1. A collaborator is the author's own code, and its raise is the author's | not started |
| FW-4 (was WP6b-A14h) | One rule for "a name of str kind" across `refusal.read_status`, `stage.reads_as` and `facts_kinds` | Each reading is correct for its own contract, and unifying them is tidiness | not started |
| FW-5 (was WP6b-A18c) | A depth-bounded copy, so that state nested over about 500 levels is refused instead of raising RecursionError | The hosted surface already refuses content deeper than CONTENT_DEPTH 200, so the hosted path cannot reach it. A library caller who builds such state gets Python's RecursionError | not started |
| FW-6 (was WP6f-U14c) | Two tests that kill surviving mutants (S1 `dict.copy`, S2 an empty iterating subclass), and lower memory for the codec-write test driver (950 MB peak) | Test-suite strength only: the behaviour is already right. If the driver's memory ever makes a gate fail, that failure is fixed as a gate red | not started |
