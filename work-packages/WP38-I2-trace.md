# WP38-I2: trace

T1, several authorities, identity linking and stable subjects, a page of D-2 of WP38 (`work-packages/WP38-scope-of-work.md`, G2; R-1, R-3, R-4, R-9). The page is `notes/mission-3/identity/t1-authorities.md`. Worktree `byoo-wt/WP38-I2`, branch `WP38-I2`, cut from WP38-I1 after its review round, with `dev` at `c650713f9` read. Times are from `TZ=America/New_York date`.

## What was read

- `AGENTS.md`; the brief, `work-packages/briefs/wp38-i2-brief.txt`; `WP38-scope-of-work.md`, whole; `WP38-decisions.md`; `notes/mission-3/identity/cases.md`, whole, and its verdict table's T1 entries.
- The contracts: C-B4, its interface, C-B4.1 to C-B4.8 and points 2 and 17 (`bindings.md`); C-B5.2, C-B5.5, C-B5.26, C-B5.29 (`adapter.md`). `MISSION-3.md`, requirements R-1 to R-21. The glossary's *identity* and *player*.
- The design record's form: `notes/mission-3/design/trade-studies/roles.md` (S4), whole; `notes/mission-3/response-paths/a-trade.md`, its layout of several questions on one page; `tests/scripts/trade_study_checks.py` and `tests/scripts/test_trade_study_numbers.py`. Mission 2's `role-policy-authority.md`, for a past trade to reopen: none is.
- Public documentation, read on Fri 01 Jan 2027 before 12:45 (the reading taken after the last was 12:45) (the page's T-1 to T-5): MCP's Security Best Practices; Dex's connectors page and its custom scopes, claims and clients page; Keycloak's Server Administration Guide, the sections on integrating identity providers (read in parts; the pairwise mapper's text was not reached); the public repository metadata of Dex and Keycloak from `api.github.com`, with no token.

No private source was opened or named, and no command was run inside a reference clone. No sign-in, account or credential was used. The only network use was reading public pages.

## Calls, with their reasons

Made while the page was written, between the readings of 12:46 and 12:49.

| Call | Reason |
|---|---|
| Three questions on one page, each with its own criteria, scores and sweep | The brief asks for the authorities, linking and stable subjects, which are different choices with different options; one matrix over combinations would hide which cell drives which pick. `a-trade.md` has the same layout |
| A broker as Q1's pick, with the rig still binding one authority | From the base's side a broker is one authority, so the contract's rig-level authority stands and no text is needed |
| Q3's property (never reassigned) proposed as text for C-B4.3; the form (public or pairwise) left to the binding | WP38 R-3: the clause binds a property of the adapter, not a model; the glossary allows indistinguishable players, so the text lets one subject name every player of such a game rather than refusing it |
| The shared anonymous subject scored as an option (X) and kept as a game's declared choice | I1's collision holds where identities repeat; identities chosen at random by callers do not collide in practice. Recorded as a finding narrowing case 4.7 |
| Q2's G cell on L1 set at 2, not 3, after rereading R-10 | A game holding identities as facts sits outside both places R-10 names (the roles slot, the tools); the total is 1.80 and the ranking is unchanged |

## The checks of the numbers

Computed with the repository's helpers (`breakpoints`, `draws`) and checked with `number_problems` on each question, by a short script in scratch that is not kept. It cuts each question's `###` subsection out of the page's Criteria and weights, Scores and Robustness sections, joins them under those headings, and runs the check:

```python
import re
import sys

sys.path.insert(0, "tests/scripts")
from trade_study_checks import number_problems

text = open(sys.argv[1], encoding="utf-8").read()


def section(title):
    return re.search(rf"^## {title}\n(.*?)(?=^## |\Z)", text, re.S | re.M).group(1)


def sub(body, q):
    parts = re.split(r"^### ", body, flags=re.M)
    return parts[0] + "".join(p.split("\n", 1)[1] for p in parts[1:] if p.startswith(q + ":"))


for q in ("Q1", "Q2", "Q3"):
    heads = ("Criteria and weights", "Scores", "Robustness")
    one = "".join(f"## {t}\n{sub(section(t), q)}\n" for t in heads)
    print(q, number_problems(one) or "clean")
```

Run as `uv run --frozen python <script> notes/mission-3/identity/t1-authorities.md`: Q1, Q2 and Q3 clean. A planted copy (L2's flip at 7.88 for 5.88, O's weight share at 22.1% for 20.1%) was red on both.

## Size

The page 258 lines and this trace 59: 317 lines in all, under the brief's 400 and the stop at 600.

## The review's fix round (PM15's F1 to F6)

- **F1 flips Q3 from P to O, on evidence.** OIDC Core 8.1, read before 12:59 (`TZ=America/New_York date` taken after): the sector is the host of the registered redirect URI, or of a sector_identifier_uri the client registers; Keycloak's pairwise mapper stores its own sector identifier URL (read by the same reading). Under MCP over HTTP the client is the player's application, so P's M2 falls from 5 to 3: O 4.40, P 4.30. The old table is kept on the page, labelled as the reading before the review; P leads again (4.70) where the custodian fixes one sector for every client. Flip points, draws and totals recomputed with `breakpoints` and `draws`, and `number_problems` (each question) and `form_problems` (the page) run clean.
- F2 to F6: the proposed C-B4.3 text narrowed, with the subject's form moved to the guide's lines; the mail check "not met"; Keycloak's Principal Type for the transient NameID; a shared subject keeps C-P4.11 null; the renewal of actors widened to a changed subject value, for S and I2b.
