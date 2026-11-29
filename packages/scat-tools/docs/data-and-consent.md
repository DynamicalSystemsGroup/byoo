# Data, rights and consent

Stage: plan. Done by: organiser.

This page names the choices later stages depend on. It makes none of them and gives no legal advice. What the law or an ethics board requires is decided by the organiser and the organisation or board the organiser answers to. The examples are not the only answers: an answer of your own is fine when it says what you will do, for which sort of material, and for whom. A choice can have a different answer for each sort of material.

SCAT holds three sorts of material, and an answer can differ for each: the **field notes** (what was supplied: the
recordings, transcripts and notes), the **vault** (the git repository: the narratives, nodes and edges drafted from the
notes) and the **reports** (derivative reports, such as documents with excerpts, data or figures). A narrative that
quotes the field notes carries that text into the vault, and the answers for the vault then apply to it.

## What the tool does

- The four layers name stakeholders, never individuals. The cap on stakeholders, set in `scat.toml`, is checked: the check
  warns when the vault holds more stakeholder pages than the cap.
- Whether a narrative names the people it is attributed to is the vault's attribution mode, also set in `scat.toml`
  and enforced. See [Attribution mode](#attribution-mode).
- The `scat` commands read and write the vault folder and make no network calls. They do not read the field notes.
- The tool cannot tell whether a person or an assistant wrote a page.
- Consent has no field in the vault. Git keeps every committed version of a page.

## The choices

Nine, made before the first session; later stages are planned from the answers. The organiser keeps the answers and the consent records outside the vault. The terms said at each session head the field notes ([Planning](planning.md#state-the-participation-terms-aloud-and-on-the-page)).

| # | Choice | Its answer is kept | Filled in by |
|---|---|---|---|
| 1 | What is collected, and in what form (recordings and a transcript; typed notes only) | outside the vault | organiser |
| 2 | Where it is stored, and who can see it (the template's private repository; an encrypted drive for recordings) | outside the vault | organiser, with the setup person |
| 3 | Consent, and how it is documented: the terms up front, the same for every participant, told before they take part | outside the vault; the terms head the field notes | organiser, with the participant liaison |
| 4 | What contributions will and will not be used for (the Chatham House rule; attribution by name with permission), which fixes the [attribution mode](#attribution-mode) | outside the vault; the mode in `scat.toml` | organiser; the setup person writes the mode |
| 5 | Whether AI is used, and which tools may touch which data, matched to what participants were told; a strict policy is [Leave no trace](leave-no-trace.md) | outside the vault | organiser |
| 6 | Who the material is released to, and in what form (participants only; reports public, field notes private) | outside the vault | organiser |
| 7 | Under what licence anything is published (the tools' Apache-2.0 covers the tools, not the data) | outside the vault | organiser |
| 8 | Who holds the rights to each sort of material | outside the vault | organiser |
| 9 | How commitments to participants are followed through (a findings session; a written summary) | outside the vault | organiser, with the participant liaison |

## Attribution mode

Choice 4 fixes one setting for the whole vault, the **attribution mode**. It is written in `scat.toml` before
the first session, and the check refuses a vault that has none. It is the same for every participant, so say which one it is in the consent you gather.

| Mode | What participants are told | What the vault holds |
|---|---|---|
| `required` | Each account is attributed to the person who gave it, by name. | A contributor page for each person named. Every narrative names its contributors before it is `done`. |
| `optional` | Each account is attributed to its giver only if that person wants it. | A contributor page for each person who chose to be named. A narrative names its contributors or names none. |
| `disallowed` | No account is attributed to anyone. The Chatham House rule is this mode. | No contributor page, and no narrative names a contributor. The tool refuses both. |

Contributor pages exist only in `required` and `optional` vaults. The four layers hold stakeholders in every mode. A contributor
page holds a name or handle you record, so in those two modes the vault holds people's names, and the answers to choices 2
and 6 cover them. [Planning](planning.md#choose-the-attribution-mode) shows what to say aloud for each mode, and
[Coding](coding.md#contributor-pages-and-attributed_to) shows the pages.
