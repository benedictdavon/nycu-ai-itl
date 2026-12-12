# CP3: Demo rehearsal (Week 15)

CP3 item 7 asks for a DECISIONS.md entry confirming that all four members ran the demo successfully, with the issues found and fixed. Each member runs the demo on their own and records it here. When all four rows are filled, the entry at the bottom goes into `docs/DECISIONS.md`.

**How to run it:** follow the root README from a fresh clone, then the four "Try it" steps, first on the fake model and then on the real model. Use `feat/part-a-results-field` until #49 is merged (after you pull, delete `data/app.sqlite3` and run the seeder again). Write down every step that did not work as the README says, and what you did about it. Each member adds their full notes as `docs/cp3/demo_runs/<name>.md` in their own PR.

## Runs

| Member | Date | Machine | Branch / commit | Fake model | Real model | Notes |
|---|---|---|---|---|---|---|
| Tommy | Dec 11 | Windows 11 Pro | `main` `3db6c5a`, then `feat/part-a-results-field` | Pass | Pass on the branch (M1–M7); failed on `main` (L1–L6, fixed on the branch) | TODO (Tommy): add the demo record |
| 李原誌 | Dec 11 | Ubuntu 24.04 | `main` `3db6c5a` | Pass | Pass, with the issues below | TODO (李原誌): add `run.md` |
| Darius | TODO | | | | | |
| Benedict | TODO | | | | | |

## Issues found, and what we did

| Found by | Issue | Part | Status |
|---|---|---|---|
| Tommy (Step 17) | Saving a draft in the frontend reset `results` to empty | D | Fixed on the #49 branch, re-tested (Step 17b) |
| Tommy (L1–L6) | On the real model, a confirmed record or saved discussion often could not answer the question it was written for | B, C, D | Fixed on the #49 branch, re-tested (M1–M7) |
| Tommy (Step 2), 李原誌 | README: no command to copy `.env`, the three model setups not explained, no Node.js install link | Scaffold | Fixed (`29bdcc9` on the #49 branch) |
| Tommy (Step 13) | `OutdatedDatabaseError` names a path relative to the repo root and does not say to run the seeder | A, README | README fixed (`29bdcc9`); the message itself unchanged |
| 李原誌 | Left the confirm panel without the second click ("Confirm and publish"), so the record stayed a draft and the next ask said "not enough" | D | TODO: being fixed |
| 李原誌, Tommy (M2) | Follow-up questions repeat in other words, are yes/no, or ask what the record says | B | Open, known limit |
| 李原誌, Tommy (M7) | Hints give away numbers or the direction of the fix | C | Open, known limit (`competent-hint`) |
| Tommy (Step 3) | `npm audit`: 1 critical (`cross-spawn`) and 1 low, both in dev tools, not in `dist`; JS bundle 586 kB | D | TODO |
| Tommy (M8) | Model server disconnect not tested | C, D | TODO |

## Draft DECISIONS.md entry

To add once all four runs pass:

```markdown
## 2026-12-?? — Demo rehearsal: all four members ran the demo
**What:** Each member ran the demo on their own from a fresh clone, on the fake and the real model: Tommy (Dec 11), 李原誌 (Dec 11), Darius (TODO), Benedict (TODO). All four completed it. Runs and issues: `docs/cp3/demo_rehearsal.md`.
**Issues found and fixed:** results wiped on save; confirmed records not answering on the real model (#49 part 2); README setup gaps; TODO.
**Open, accepted for the demo:** yes/no and repeated follow-up questions (Part B); hints that state numbers (Part C); TODO.
**Why individual runs:** TODO (no common time for a joint session / ...). The course asks for a run during the Week 15 rehearsal session; TODO: say how we met that.
**Led by:** Benedict
```
