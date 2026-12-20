Fixtures of the WP2 checkers (tradelib.py and check_studies.py), written test first (WP2 R-15).

good/                  a minimal valid study (ts1-fixture.md), its scoring script (ts1_scoring.py)
                       and its index (README.md). The checker must pass it:
                       uv run python docs/trade-studies/check_studies.py --root docs/trade-studies/fixtures/good
                       Rewrite its tables after editing the script:
                       PYTHONPATH=docs/trade-studies uv run python docs/trade-studies/fixtures/good/ts1_scoring.py --write
test_tradelib.py       unit tests of tradelib.py:
                       uv run python docs/trade-studies/fixtures/test_tradelib.py
run_fixtures.py        makes each defective fixture below from good/ by one named edit, in a scratch
                       directory, runs the checker on it, and requires a non-zero exit with a
                       `FAIL <rule>` line holding the text shown. It also runs good/ (must pass) and an
                       empty root (non-zero, or zero only with --allow-empty):
                       uv run python docs/trade-studies/fixtures/run_fixtures.py [--show] [--keep DIR] [NAME ...]
                       --keep DIR writes the defective fixtures out, to run the checker by hand on one.

Defective fixtures: name, the check it must trip (rule), and the text of the FAIL line it looks for.
  missing-heading                    R-1   Robustness
  misordered-headings                R-1   order
  one-alternative                    R-2   at least two
  no-reuse-as-is                     R-2   reuse as is
  no-version                         R-2   version
  no-build-and-no-reason             R-2   No build alternative
  stability-field-empty              R-3   Released
  stability-row-missing              R-3   no stability record for A
  stability-date-bad                 R-3   Accessed
  install-not-pinned                 R-3   Install
  weights-not-sum-to-one             R-4   sum
  weight-not-positive                R-4   positive
  unknown-cited-id                   R-4   X-999
  unqualified-mission-id             R-4   R-12
  unknown-mission-goal               R-4   G9
  unknown-review-item                R-4   K9
  empty-cites                        R-4   cites
  criterion-kind-missing             R-4   reversibility
  no-gates-line                      R-4   Gates
  weights-not-marked-aces            R-4   ACE
  uncited-evidence-id                R-5   X-5
  no-question-line                   R-5   Question:
  score-table-differs-from-script    R-6   scores differs
  cell-without-reason                R-6   reason
  script-weights-invalid             R-6   invalid study
  script-missing                     R-6   script
  script-line-missing                R-6   Script:
  no-robustness-verdict              R-7   Robustness verdict
  verdict-not-last                   R-7   Robustness verdict
  robustness-block-missing           R-7   robustness
  decision-line-decided              R-8   Decision
  decided-wording                    R-8   decided
  recommendation-wording-missing     R-8   recommendation
  revisit-trigger-missing            R-8   trigger
  loser-not-listed                   R-8   B
  source-bad-form                    R-9   form
  fewer-than-two-sources             R-9   at least 2
  source-without-access-date         R-9   access
  repo-path-does-not-resolve         R-9   does not resolve
  index-lacks-file                   R-13  ts1_scoring.py
  index-unlisted-extra-file          R-13  extra.txt
  index-command-missing              R-13  ts9_scoring.py
  index-status-missing               R-13  pending the ACE
  non-stdlib-import                  R-14  numpy
  storage-items-missing              R-12  source content
  joint-consistency-missing          R-11  joint-consistency.md
  empty-root                         -     'no studies yet'; exit 1, and exit 0 only with --allow-empty

joint-consistency-missing is run with --require-joint (the good fixture has no joint-consistency.md).
The checker needs the reference checkouts for the repo@hash:path case (byoo-refs beside the repository, or --refs / $BYOO_REFS).
