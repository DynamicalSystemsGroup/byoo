# Measurements for the records store

## The L3 trigger (WP5d-U5; ACE decision of 20 Dec 2026, 18:06)

The store keeps one file per record (layout L3). The trigger, rescaled by the ACE to what a user meets: revisit
L3 if loading a vault's records takes over 1 s at ten times the largest real vault's record count. A check run
loads all records once per run, with no index (`reconcile.check`); this is the cost of that load.

**Record count of SCAT's sample vaults.** The vaults of `packages/scat-tools/` (read only), the records an
adopted store holds being one status change per page with a `status`:

| vault | pages with a `status` |
|---|---|
| `research/node-pages/vault/required` | 71 |
| `research/node-pages/vault/optional` | 71 |
| `research/node-pages/vault/disallowed` | 68 |
| `research/range/koi/vault` | 36 |
| `contracts/examples` | 13 |

**The largest real vault holds 71 records** (the sample vaults hold no store yet, so history is not counted;
it adds status changes as work proceeds, "in the hundreds at most" as the decision says). Ten times that is **710
records**.

**Time to load 710 records** (`BYOO_FULL` not needed): 0.25 s on a quiet machine (Apple M1 Max, Python 3.12,
rdflib 7.6.0, a fresh store, files in the page cache), 0.45 to 0.56 s while the machine was shared at load
average 14. Per record about 0.35 ms quiet.

**The trigger does not fire**: 0.25 to 0.56 s is under 1 s. At 0.35 ms a record, 1 s is reached at about 2800
records, so the largest real vault could grow about four times (to some 280 records) before ten times its
count crosses 1 s on a quiet machine, and about twice under load.

For scale only: SCAT's own suite has a synthetic scale fixture of 500 pages (not a real vault: it is in the
recorded corpus of the differential, `tests/domain/data/scat_corpus.json.gz`). Ten times that is 5000 records,
which loaded in 1.8 s quiet (3.7 s under load, 7.7 s with the machine saturated). That would exceed 1 s were it a
real vault; it is not one, and the decision's trigger is about real vaults. The ACE measured 1.4 to 1.9 s at 5000
with the same reader. If the trigger is met later the fallback is as decided: a compaction file of past records
beside the per-record files, a change to the reader only.

The reconciliation itself (histories, renamings, findings) over 5000 records and 1000 pages took 0.07 to 0.1 s
when the machine was quiet: the cost of a check run is the load.

**Reproduce:** `uv run --all-packages pytest tests/records/test_load_measurement.py -s` (counts the sample vaults,
then times 710 records; `BYOO_FULL=1` adds 5000). The test writes records as the store writes them, loads with
a fresh store three times and prints the fastest and the slowest; it asserts only that the load is not
absurd (under 5 s), because the figure depends on the machine.
