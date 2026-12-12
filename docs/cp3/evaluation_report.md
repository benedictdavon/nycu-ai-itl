# CP3: Evaluation Report

This is the full evaluation report (CP3 item 2). It reports against the CP1 [evaluation plan](../cp1/04_evaluation_plan.md) (04), which stays as submitted, and follows the CP2 [interim report](../cp2/evaluation_report.md).

**Status (Dec 12): draft.** §2 (system evidence) is written. §1 (the user study) and §3 (status against 04 §4) wait for the study results. Every `TODO` must be filled or removed before submission.

**In short:** TODO after the study. One paragraph: what the study shows about the collaboration problem (finding a labmate's documented context without asking them again), the threshold results, and the main limits.

## 1. User study (04 §3)

### 1.1 Method as run

> TODO (Benedict): date(s), number of participants and their roles (keep them anonymous: P1, P2, ...), which were CP1 interviewees, the scenario tasks and answer keys used, the baseline task (their current tools), task order, the model (Qwen3-4B on `llama-server`, or the fallback), whether anyone got an explanation before starting, and any change from 04 §3.

### 1.2 Results

> TODO: one row per participant and task.

| Participant | Task | Baseline: time, found? asked someone? | Prototype: time, correct? clarification? | Notes |
|---|---|---|---|---|
| P? | Retrieval | | | |
| P? | Saved-discussion reuse (03 D3-4) | | | |
| P? | Contributor: confirm a draft (time, corrections, invented details) | | | |

> TODO: for each session, check the `asks` log for unsupported claims and compare `first_draft` with the confirmed record (`records.first_draft`, `backend/app/db.py`), as the interim report §5 planned.

### 1.3 Interview findings

> TODO: short findings with exact quotes where possible: understandable and relevant? would they still ask the original experimenter? what was missing? would it fit their workflow? Contributors: is the review step acceptable for their real records?

## 2. System evidence: the team's tests on the real model

These are tests by the team, not by users. They show whether the tool behaves as designed on the real model; they are not evidence that users do better.

### 2.1 End-to-end demo runs on the real model

Tommy ran the whole demo flow on Dec 11, first on `main` (L1–L6) and then on `feat/part-a-results-field` (#49, M1–M8), on Qwen3-4B Q8_0 on the team's `llama-server`. The fake model cannot show these problems, because it does not read the content. Source: Tommy's demo record (Stage 4 and 5).

| Demo question | On `main` | After the #49 fixes |
|---|---|---|
| "How do I make a glycerol stock?", asked after Dana confirms her glycerol record | "Not enough in the records": the draft kept only the title | Answered, citing Dana Huang: 500 µL culture + 500 µL 50% glycerol, -80 C, revived fine after 2 weeks |
| Zebrafish freezing, answered only by Alex's saved discussion | The answer was lost: the draft turned it into two gaps, and the answer misled the requester | Answered, citing Alex Chen: do not freeze whole embryos; ask the fish facility |
| "Why was my DNA band weak on the gel?" (Bea Lin) | First source: Bea Lin's own colony PCR record; no suggested person | Chris Wu's miniprep record (20 → 80 ng/µL), and Chris Wu suggested |
| Hint vs. full answer for the same question | Could cite different records; a hint pointed to a record the full answer called not enough | Same record in both |

**What this shows:** on `main`, the core collaboration claim failed on the real model: a record or discussion was confirmed, and the next person still got "not enough". The cause ran through three parts (the encoder did not fill `results`, the review screen wiped it, the decoder did not read it), and only the real model showed it. After the fix, all four demo questions are answered from the right record. DECISIONS.md: "A `results` field in M" and "Fixes from the real-model demo run (#49, part 2)".

**Still open** (from the same runs): follow-up questions are often yes/no and ask what the record already says (Part B); hints can state numbers or give away the direction of the fix (Part C, the known `competent-hint` failure); an answer can stretch the record a little (M6). The model-server disconnect (M8) was not tested.

### 2.2 Prompt test suite

16 cases (7 decoder, 9 encoder) on Qwen3-4B Q8_0 at temperature 0; runner `backend/prompt_suite/run.py`, results in [prompt_suite/results/](../cp2/prompt_suite/results/).

| | CP2 (interim report) | CP3 (after #49) |
|---|---|---|
| Automatic checks, all 16 cases | Decoder 6 of 7, encoder 6 of 9 | 12 of 16 before and after the #49 fixes, the same four failing (`competent-hint`, `enc-complete`, `enc-numbers`, `enc-short-no-sop`) |
| Encoder, judged by hand | 1 of 5 pass (run 2026-11-29 00:27) | 5 of 5 pass (run [2026-12-12 01:55](../cp2/prompt_suite/results/2026-12-12-0155.md), judged by 李原誌) |

> TODO: link Tommy's full-suite run file for "12 of 16" once it is committed.

**What this shows:** adding `results` fixed the three judged encoder failures that were about results left out of the draft, without breaking another case. The three automatic encoder failures (a needless question, `based_on` empty) and the hint failure are unchanged.

### 2.3 Setup by someone new (handoff README)

| Who | Machine | Result |
|---|---|---|
| Tommy, Dec 11 | Windows 11, Node 24, uv 0.12 | README steps 1–4 worked without asking anyone. Missing: a copy command for `.env`, and what each model setup needs. |
| 李原誌, Dec 11 | Ubuntu 24.04, Node 22, uv 0.13 | About 20 minutes from clone to the first confirmed record (Node.js install not counted), without asking anyone. Missing: how to install Node.js. |
| TODO (Benedict, Darius) | | |

The gaps found are fixed in the README (commit `29bdcc9` on the #49 branch). The only step that needs another person is the model server's address and key, by design (they are never in the repo).

### 2.4 Automated tests

On `feat/part-a-results-field` (Dec 12, fake model, no network): backend 102 tests pass and ruff is clean; frontend lint and typecheck pass, 159 tests pass and 1 is skipped. These check the flow and the guards in code (citations, at most two follow-up questions, drafts not searchable), not whether users succeed.

## 3. Status against the thresholds in 04 §4

> TODO after the study. Update each row of the interim report's §2 table with the measured result.

| Criterion (04 §4) | CP2 status | CP3 result |
|---|---|---|
| Finding the right information: 4 of 5 within 5 minutes, no clarification | Not measured | TODO |
| Understanding the information: 4 of 5 explain it and tell documented from missing | Not measured | TODO |
| Usefulness for experimental work: 4 of 5 | Not measured | TODO |
| Improvement over current practice: 4 of 5 faster, or find what the baseline missed | Not measured | TODO |
| Acceptable contributor effort: confirm within 5 minutes, would do it for real records | Not measured | TODO |
| Safety: no invented parameter presented as verified fact | Partly tested, model only | Team runs: hints can still state numbers (§2.1). TODO: check the M1–M7 answers in the demo record for invented numbers, and the study's `asks` log. |

## 4. Limitations

- **Made-up, English records only.** No real lab records, long or messy records, or Chinese text have been tried with the model. Search is English-only.
- **Keyword search.** A paraphrase that shares no word with the record finds nothing ("membrane tank" misses the Western blot transfer record).
- **A 4B model.** Prompt rules do not reliably control it; the guards that matter are in code. Known open failures are listed in §2.1 and §2.2.
- **Small sample.** TODO after the study: number of participants, and whether they knew the project from CP1.
- **Not tested:** the model-server disconnect (M8), the local fallback model on the demo laptop, two people on separate devices over the lab network.
- TODO: anything the study shows.

## 5. What we would test with more time

> TODO: a larger study on real records with a baseline; a paraphrase test for search; the fallback model; reuse of saved discussions over weeks, not minutes; whether contributors keep confirming records after the first week.
