# WP30-U12: trace of the text for 8.5, the *bundle*

Each change for his sixth sitting's 8.5, traced to his ruling of Thu 31 Dec 2026 at 15:47 as the ACE read it (`work-packages/WP30-decisions.md`): the wrapper a ledger event carries is the *bundle*, and *envelope* keeps the glossary's sense, the acceptable range of play. Drafted by WP30-U12 on Thu 31 Dec 2026 at 16:00, on WP30-U10's text. Versions: C-P4 0.6, C-B3 0.8, C-K5 0.3, C-K6 0.3. `spec/physical/`'s PD-1 sense (the adapter's JSON reply) is not this word and is left as it is.

| Clause | What it says | Ruling (time) | Test form |
|---|---|---|---|
| C-P4's Interface, C-P4.4, Rests on, Refusals | The ledger slot cannot alter the bundle, and declares no bundle field | 8.5, 15:47 | C-P4.4's own, read with *bundle* |
| C-B3's Interface, item (b), C-B3.1, C-B3.10, C-B3.14, Rests on, Refusals | Every event carries every bundle field; the schema version is the bundle's. `spec/`'s `Envelope`, `TimedEnvelope`, `refuse_envelope` and `ENVELOPE` are renamed `Bundle`, `TimedBundle`, `refuse_bundle` and `BUNDLE` after his review | 8.5, 15:47 | C-B3.1's and C-B3.14's own, read with *bundle* |
| C-K5's Interface, C-K5.4, Rests on, Refusals; C-K6's likewise, C-K6.4 | A logged entry names no bundle field; a fired trigger's event carries the base's bundle | 8.5, 15:47 | C-K5.4's and C-K6.4's own |
| Notes after C-B4 (*Gaps and terms*); C-B5's *For the ACE*; the contracts README | The word only, in notes outside a contract's fields: no Version raised | 8.5, 15:47 | None |
| Earlier revision lines | Keep the word they were written in, as the record of what each revision did | 8.5, 15:47 | None |
| Glossary, sections 5 and 9, and its head (WP30-U12b) | Section 5 gains **bundle** after *ledger*: the fields the base puts around every ledger entry's payload, covered by its content hash, which the ledger slot cannot alter (gap: narrower). Section 9 gains *envelope, for a ledger event's wrapper; `Envelope`*, whose glossary word is *bundle*, *envelope* kept for the acceptable range of play. The head names the ruling. `tests/scripts/test_glossary_rulings.py`'s snapshot gains the two rows, and nothing else in it changes | 8.5, 15:47 | `tests/scripts/test_glossary_rulings.py` on the glossary: it holds both rows, 96 entries |
