# UA-A report: setup person (round 1, the ACE, docs site in the browser, terminal, Finder, SCATLAB)
| Activity | Satisfied | Finding |
|---|---|---|
| Build SCATLAB | partly | The page names `deploy/build-app.sh` but gives no command to run it (`sh deploy/build-app.sh`, output in `deploy/build/`). |
| Migrate an old vault | yes | `scat migrate-stakeholder --plan`, then without `--plan`, did exactly what it said; the check then flagged the old `timeframe` keys with three choices. The old-shape fix's head reads "Fix, choose one:" unlike the other heads. |
| Replace the app, keep the key | yes, with care | The old build's quit deleted the key (the old behaviour); restored from a keychain backup; the new build adopts the key. |
| Start and confirm the vault | blocked | The start dialog ("Serve <vault>? Use it / Choose another") needs a click; the ACE has no route to it without the chief engineer's approval of full-screen control. |
| Connect the chats | not yet | Waits on the start. The Claude connector name in the docs ("SCAT") is unverified; on this Mac "SCATLAB" failed and "scat-lab" worked. |
