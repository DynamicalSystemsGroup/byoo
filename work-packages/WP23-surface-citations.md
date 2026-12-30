# WP23: the files that named the old contracts path, sorted

The vocabulary package's goal G3 (`WP23-scope-of-work.md`): the chief engineer ruled on 29 Dec 2026 that a record no longer relevant is cleaned up and one still relevant is reworded to the current path (`MISSION-3-decisions.md`, 19:57). The file `contracts/surface.md` is now `contracts/adapter.md`. Default 4 of the scope sorts each file that named the old path: kept (decisions files, test data, this package's own records, and records whose subject is the move itself or whose table a test reads as data), removed (a finished unit's brief or progress log whose subject is not the move), or reworded (a design record, or a record a live reader or a test still reads: a word swap and nothing more).

Counted at the branch point of unit WP23-U3, `f98c2133` on `dev`: 28 tracked files named `contracts/surface.md` (the scope counted 24 at Q23; three records of this package and the unit's own brief were added since). This table and `tests/scripts/test_surface_path.py` name the old path too, so they are two more rows: 30 in all.

`tests/scripts/test_surface_path.py` reads this table. A removed row's reason names the commit that deleted the file. A file removed here that exists at P (`f2d8fcec`) has a row in `WP18-pruning-list.md`; a file added after P has none (the ACE's call of 30 Dec 2026, 08:44), and its commit is in this table only.

| File | Verdict | Reason |
|---|---|---|
| `notes/mission-2/architecture/review-figures.md` | reworded | A design record of the architecture review, read through `notes/mission-2/architecture/README.md`; its three links to the contract file were live pointers that would dangle. Word swap to `contracts/adapter.md`. |
| `notes/mission-2/architecture/review-package.md` | reworded | The architecture review package, a record the review and `math-spec.md` still read; its three mentions of the contract file now name the current path. Word swap only. |
| `tests/scripts/test_record_pointers.py` | kept | Test data: the old path is the planted input of a check on dangling pointers (lines 87 and 88); changing it would change what the test shows. |
| `work-packages/MISSION-3-decisions.md` | kept | A decisions file, append-only; its rows record what was said, including the chief engineer's ruling of 19:57 about this path. |
| `work-packages/WP14-review.md` | reworded | The acceptance review of WP14, listed in `INDEX.md` and cited by the package's decisions; its deliverable row D-5 names the contract file. Word swap. |
| `work-packages/WP14-scope-of-work.md` | reworded | The scope of WP14, listed in `INDEX.md` and read by the contracts' own README; its deliverable row D-5 names the contract file. Word swap. |
| `work-packages/WP14d-review.md` | reworded | The logical-architecture review, cited by `WP14-source-trace.md`, the carve list, `driver-log.md` and later briefs; its trace table's three rows name the contract file. Word swap. |
| `work-packages/WP18-pruning-list.md` | kept | The pruning list, read by `test_pruning_list.py` as data; its row of the contracts record is about the move itself (a row for the file moved to `adapter.md`), and a swap would break the row's first path read at P. |
| `work-packages/WP19-carve-list.md` | kept | The carve list, read by `test_carve_list.py` as data: its rows are keyed by the old path as the design set stood when it was written (five lines, among them a python list of paths). |
| `work-packages/WP20-decisions.md` | kept | A decisions file, append-only (RA's calls of 28 Dec 23:36). |
| `work-packages/WP20-package-check.md` | kept | Its subject on line 498 is the old path itself: the item says the history records naming `contracts/surface.md` stay as they are; a swap would make the sentence false. Close call: the rest of the check is not about the move, but the line cannot be reworded without changing what it says. |
| `work-packages/WP20-progress.md` | kept | Its line 26 records the move of `contracts/surface.md` to `adapter.md` (unit L-2) as a merged event; the subject of that line is the move. Close call: the log's subject is the whole package, and removal would also dangle `INDEX.md`, the scope and the package check, which point to it. |
| `work-packages/WP20-rename-list.md` | kept | The rename list, read by `test_rename_list.py` as data: three of its rows and a note (lines 144, 867, 875) are about the old path and its move. |
| `work-packages/WP21-package-check.md` | kept | Line 1208 quotes the package check's item about the history records naming `contracts/surface.md`; the old path is the subject of the quotation, so a swap would misquote it. Close call: a finished package check, but cited by the WP21 and WP22 records. |
| `work-packages/WP23-scope-of-work.md` | kept | This package's own record: the scope names the old path as its subject (G3, D-7, R-7). |
| `work-packages/board.md` | kept | The board's row of unit WP20-L2 (line 74) is the row of the move itself. |
| `work-packages/briefs/pm-handover.md` | kept | This package's own record: the PM's handover for the vocabulary package, which states the old path as the subject of the sorting. |
| `work-packages/briefs/wp14/wp14-u4-brief.txt` | removed | A finished unit's brief (WP14 U4, which wrote `contracts/surface.md`); its subject is not the move and no kept file reads it. Removed in `97bc4c65cdcb`; the file exists at P and has a row in `WP18-pruning-list.md`. Close call: the pruning list's kept set names `briefs/wp14/` as a folder that stays; the other 21 files of the folder stay, so the pattern still matches. |
| `work-packages/briefs/wp20-l-driver.txt` | removed | The driver record of WP20's last unit L, of which the move is one of many items; a finished unit's record, not read by a kept file. Removed in `edeeb02f8665`; added after P, so no pruning row. |
| `work-packages/briefs/wp20-l2-driver.txt` | kept | The driver record of unit L-2, whose whole task was the move of `contracts/surface.md` to `contracts/adapter.md`: its subject is the move itself. |
| `work-packages/briefs/wp20-later-units-items.txt` | removed | A list of items for WP20's later units, of which the move is one line; finished and read by no kept file. Removed in `edeeb02f8665`; added after P, so no pruning row. |
| `work-packages/briefs/wp20-r-architecture-brief.txt` | removed | The brief of unit RA, a finished records unit whose subject is not the move (one mention). Removed in `edeeb02f8665`; added after P, so no pruning row. |
| `work-packages/briefs/wp20-r-architecture-driver.txt` | removed | The driver record of unit RA; the move is its call D5, one of many, and the unit is finished. Removed in `edeeb02f8665`; added after P, so no pruning row. |
| `work-packages/briefs/wp20-r-functional-driver.txt` | removed | The driver record of unit RF, a finished records unit whose subject is not the move. Removed in `edeeb02f8665`; added after P, so no pruning row. |
| `work-packages/briefs/wp20-r-physical-driver.txt` | removed | The driver record of unit RP, a finished records unit whose subject is not the move. Removed in `edeeb02f8665`; added after P, so no pruning row. |
| `work-packages/briefs/wp20-w12-driver.txt` | removed | The driver record of unit W12, a finished word-count unit that names the contract file once in a count list. Removed in `edeeb02f8665`; added after P, so no pruning row. |
| `work-packages/briefs/wp23-scope-agent-brief.txt` | kept | This package's own record: the brief that asked for the scope. |
| `work-packages/briefs/wp23-u3-brief.txt` | kept | This package's own record: the brief of the unit that makes this table. |
| `work-packages/WP23-surface-citations.md` | kept | This package's own record: this table names the old path in its header. |
| `tests/scripts/test_surface_path.py` | kept | This package's own record: the check names the old path as the string it searches for. |
