# TS-5 scratch measurements (WP5d-U3), captured 2026-12-20

Throwaway; not imported by any package. Run from the repository root.

## merge_trials.py: uv run python spikes/wp5d/ts5/merge_trials.py (about 6 minutes, 8 variants in parallel)

Scenarios: S1 two clones, different subjects; S2 same subject, same from; S3 one byte-identical record in both; S4 three clones, one record each, merged in turn; R1 as S1 but the second clone rebases onto the first. Cells: textual conflicts per 10 trials; clean merges that held every appended record; duplicate ids.

git version 2.50.1 (Apple Git-155); 10 trials per cell; store of 66 records, one line each

| variant | git setting | S1 | S2 | S3 | S4 | R1 | same bytes, both merge directions |
|---|---|---|---|---|---|---|---|
| sorted-default | none | 10/10 conflict; 0/0 complete; 0 dup | 10/10 conflict; 0/0 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 10/10 conflict; 0/0 complete; 0 dup | 10/10 conflict; 0/0 complete; 0 dup | n/a (all conflicted) |
| sorted-by-id | none | 1/10 conflict; 9/9 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 2/10 conflict; 8/8 complete; 0 dup | 1/10 conflict; 9/9 complete; 0 dup | 10/10 of the clean merges |
| sorted-driver | merge=byoosort in .gitattributes (committed) and merge.byoosort.driver in .git/config (not committable) | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 10/10 of the clean merges |
| sorted-nodriver | merge=byoosort in .gitattributes, driver NOT configured in the clone | 10/10 conflict; 0/0 complete; 0 dup | 10/10 conflict; 0/0 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 10/10 conflict; 0/0 complete; 0 dup | 10/10 conflict; 0/0 complete; 0 dup | n/a (all conflicted) |
| append-union | merge=union in .gitattributes (committed) | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 of the clean merges |
| per-record | none | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 10/10 of the clean merges |
| ant-date-target | none | 0/10 conflict; 10/10 complete; 0 dup | 10/10 conflict; 0/0 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 10/10 of the clean merges |
| ant-union | merge=union in .gitattributes (committed) | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 0/10 conflict; 10/10 complete; 0 dup | 10/10 of the clean merges |

## writers.py: uv run python spikes/wp5d/ts5/writers.py

No timing column: times are machine-dependent (see load_scale.py below).

rdflib 7.6.0; 66 records plus one Waiver with a hostile note

| writer | `at` as | bytes at 67 records | distinct outputs over 5 hash seeds and shuffled input | reparsed records equal the written ones | ids recomputed from reparsed values equal | write, parse, write gives the same bytes | lines changed by appending one record |
|---|---|---|---|---|---|---|---|
| rdflib serialiser as it is | xsd:dateTime | 12647 | 1 | no | NO | yes | 6 |
| rdflib serialiser as it is | plain string | 11304 | 1 | yes | yes | yes | 6 |
| rdflib longturtle | xsd:dateTime | 13039 | 1 | no | NO | yes | 8 |
| rdflib longturtle | plain string | 11699 | 1 | yes | yes | yes | 8 |
| sorted N-Triples (rdflib nt, lines sorted) | plain string | 28907 | 1 | yes | yes | yes | 5 |
| ant-rdf write_turtle | xsd:dateTime | 12647 | 1 | no | NO | yes | 6 |
| ant-rdf write_turtle | plain string | 11304 | 1 | yes | yes | yes | 6 |
| own block writer | plain string | 11305 | 1 | yes | yes | yes | 6 |
| own line writer | plain string | 9878 | 1 | yes | yes | yes | 1 |

a typed instant written `2026-12-20T13:00:00Z` is read back by rdflib as: ['2026-12-20T13:00:00+00:00']

## load_scale.py: uv run python spikes/wp5d/ts5/load_scale.py

One file per record in the decided form (rdflib's serializer, typed xsd:dateTime instants), parsed into one Graph, and git on the clean tree. Times depend on the machine: this run was taken at a load average of about 60 on a shared machine (the reviewer of e457de87 measured 1.4 to 1.9 s for 5000 files on another run; the first run here gave 4.0 to 5.7 s at 5000 files). Read them as the order of magnitude, not as figures to the second.

| records (files) | parse every file into one Graph, 3 runs | git status, clean tree | git add -A, nothing changed |
|---|---|---|---|
| 1000 | 0.41 s, 0.53 s, 0.54 s | 44 ms | 32 ms |
| 5000 | 7.23 s, 6.95 s, 7.12 s | 51 ms | 64 ms |
| 10000 | 5.92 s, 7.41 s, 11.89 s | 85 ms | 79 ms |
