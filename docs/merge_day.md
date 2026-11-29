# Merge Day: Team Worksheet

**How we did it.** Like the walking skeleton, in writing over LINE and GitHub on Nov 29, not as a live session: we could not find a time when all four of us were free before the CP2 deadline. The steward (李原誌) wrote the merge plan, each PR was updated, reviewed and merged on GitHub, and Benedict ran the fresh-clone test. Benedict filled in this worksheet from the PRs and the plan.

---

## Part 0 | The steward's merge plan

The plan is the entry "2026-11-29 — Merge plan for the CP2 submission" in `DECISIONS.md`, written by 李原誌 in #46 on Nov 29 at 00:32. It reached `main` only when #46 was merged, late on Nov 29, so it was read in the PR, not on `main`.

**Open pull requests:**

| # | PR | What it does | Author | Ready? | Touches the same files as |
|---|---|---|---|---|---|
| 1 | #44 | An answer the draft does not use becomes a gap (#39) | 李原誌 | yes, after review changes | #46 (`encoder/service.py`, encoder cases, prompt card) |
| 2 | #46 | Results are not changes on short records (#40) | 李原誌 | yes, after a check on duration changes | #44; `DECISIONS.md` |
| 3 | #47 | Design rationale and interim evaluation report | Benedict | yes, after updating for #44 and #46 | `DECISIONS.md`, `AI_PROMPTS.md` |
| 4 | #48 | Walking-skeleton worksheet | Benedict | yes | `DECISIONS.md` |

**Merge order in the plan:** #44, then #46 (it is built on #44), then any other approved PR, smallest first.

**Conflicts we expected:** `encoder/service.py` and the encoder cases between #44 and #46, and `DECISIONS.md`, which every PR appends to.

**What "done" means:** a fresh clone of `main` runs the main task from start to finish.

**PRs closed without merging:** none.

---

## Part 1 | Agree the plan

Done in the PR comments. 李原誌 asked in his #47 review that #47 wait until #44 and #46 were merged, and Benedict agreed in his reply. Without a live session there were no drivers: each author updated their own branch, someone else reviewed it, and the steward merged it (except #46, see Part 2).

---

## Part 2 | Merge one at a time

| # | PR | Merged | Conflicts (where) | How we resolved them | Tests |
|---|---|---|---|---|---|
| 1 | #44 | 12:47, by 李原誌 | `DECISIONS.md` (with #45) | kept both entries, in date order | ruff and pytest (92 passed) on the branch, in the review |
| 2 | #47 | 15:40, by 李原誌 | `AI_PROMPTS.md` (with #44) | kept both entries, in date order | docs only |
| 3 | #46 | 21:26, by Benedict | `DECISIONS.md`, `AI_PROMPTS.md` (with #47) | kept both entries, in date order | ruff and pytest (95 passed) on the branch, in the review |
| 4 | #48 | 22:18, by 李原誌 | `DECISIONS.md` (with #46, and with #47 before that) | kept both entries, in date order | docs only |

**Where we did not follow the plan:**

- #47 was merged before #46. Its report already described #46's results, so for about six hours `main` described a change it did not have yet.
- #46 was merged by Benedict, not the steward.
- #46 and #48 were merged after the plan's 21:00 cut-off.
- After each merge the steward ran ruff and pytest on `main`: 92, 92, 95 and 95 backend tests passed (`c46f856`, `59b37d0`, `b04a2d6`, `8f689e1`). The app was not re-run after each merge; the fresh-clone test (Part 3) ran it on `main` after #46, and #48 changed docs only.

---

## Part 3 | The fresh-clone test

| | |
|---|---|
| Who did it | Benedict (not the steward), on `main` at `b04a2d6`, after #46 |
| Did the README work without help? | Yes. Steps 1–4 ran as written: `.env` from `.env.example`, `npm ci` and `npm run build`, `uv sync`, the seed loaded 6 records, the server started. |
| What was missing from the README? | Nothing we needed. |
| Did the main task work end to end? | Yes, on the real model: add a record, one follow-up question, confirm; ask and get an answer that cites it; hints first; "not enough" for an uncovered question; save the discussion, the contributor confirms it, and the next person's question is answered from it. Backend ruff clean and 95 tests passed; frontend lint, typecheck and 156 tests passed (1 skipped). |
| Any API key or setup step only one person knows? | The real model's address and API key are not in the repo, by design. Darius runs the server and shares them privately. Without them the app runs on the fake model. |

---

## Part 4 | The outcome and the team check

The outcome is under the merge plan in `DECISIONS.md`.

**Team check** (written by Benedict from the PRs; the others had not answered by the deadline):

1. **What made merging harder than it needed to be?** Every PR appended to `DECISIONS.md`, so every merge had a conflict there. PRs also waited for review while `main` moved on, so branches had to be updated several times.
2. **One habit we will change for Phase 3:** agree the merge order and the cut-off at least a day before, name one steward for the whole period, and follow the order.
3. **Could each of us run the prototype and do the main task without help?** Not checked for everyone: only Benedict ran it from a fresh clone. Before CP3, each of us runs the README steps once on their own laptop.
