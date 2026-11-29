# CP2: Interim Evaluation Report

This is the interim summary of our evaluation evidence at CP2 (CP2 item 3). The plan it reports against is the CP1 [evaluation plan](../cp1/04_evaluation_plan.md) (04), which stays as submitted. This file says what we have measured, what it shows, how the plan has changed, and what is **not tested yet**.

**In short:** we have evidence about the model and the guards around it (the prompt test suite, run against the real model) and qualitative feedback from two lab members. We have **not** yet run the structured study in 04 §3, so none of the success thresholds in 04 §4 has been measured.

## 1. Evidence so far

### 1.1 Prompt test suite (the AI's behaviour)

16 cases, run against the model we use (Qwen3-4B Q8_0 on the team's `llama-server`, temperature 0). The cases are in `backend/prompt_suite/cases/`, the runner is `backend/prompt_suite/run.py`, and every run's results are kept in [prompt_suite/results/](prompt_suite/results/). Properties are checked in code where possible; the rest are judged by hand.

| Part | Cases | Latest run | Automatic checks | Judged by hand |
|---|---|---|---|---|
| Decoder (answers) | 7: typical question, invented amount, no relevant record, two hint-mode cases, a record about a different case, a question only a saved discussion answers | [2026-11-22 14:45](prompt_suite/results/2026-11-22-1445.md) | 6 of 7 pass | 4 of 5 pass (independent review) |
| Encoder (drafts) | 9: complete record, record full of values, change with no written reason, unclear record, every question skipped, saved discussion, an answer that contradicts the record, a short record with no SOP, a short note with only results | [2026-11-29 00:27](prompt_suite/results/2026-11-29-0027.md) | 6 of 9 pass | 1 of 5 pass (李原誌) |

**Failures found and fixed** (fail-then-fix cycles, [decoder](prompt_suite/fail_then_fix.md), [encoder](prompt_suite/fail_then_fix_encoder.md)):

- The decoder gave the fix as the cause of a problem, and cited an unrelated record as "may also help". Fixed in the prompt.
- The decoder wrote "the plasmid amount was **increased** to 50 ng" when the record gives only one value: an invented change, the failure 04 §4 is about. Fixed in the prompt.
- The encoder repeated questions, copied the prompt's example question, and guessed reasons ("to improve efficiency") that the record does not state. Fixed in code and in the prompt.
- The encoder listed the person who only asked a question in a saved discussion as a contributor. A prompt rule did not stop it, so the rule is now in code.
- An answer that contradicted the record was dropped without a word: the draft kept one value and the contributor never saw the other (#39). Now, in code, an answer the draft does not use is kept as a gap, so the contributor sees both.
- On short records, the encoder listed results (a count, a mass, how long something took) as changes to a protocol (#40). Fixed in the prompt.

**Failures still open** (kept failing in the suite on purpose, so a later prompt or model can be checked against them):

- `competent-hint`: in hint mode, the decoder can give away a fix that is an added step ("adding an extra cold wash improved efficiency").
- `enc-complete`, `enc-numbers`, `enc-short-no-sop`: the encoder sometimes asks a question the record already answers.
- **The draft has no field for results**, so counts, sizes and before/after values are left out of it. This is three of the four judged failures in the latest run (`enc-no-reason`, `enc-answer-conflict`, `enc-short-observation`). The fix needs a `results` field in `models.py`, which every part owner must review (DECISIONS.md, "Part B: results are not changes, and short records (#40)").
- `enc-complete` (judged): the model gave "used 50 ng plasmid" a reason the record does not state.
- `based_on` is often left empty (DECISIONS.md, "Part B: the encoder").

**Speed and output shape:** every decoder reply in the suite took 0.4–0.7 s and every encoder case 0.6–1.1 s, far under the 30 s limit in architecture §4. Every reply parsed as the required JSON shape (DECISIONS.md, "Model: Qwen3-4B Q8_0").

**What this shows:** the guards that matter most for 04 §4's safety criterion (citations, the question limit, a discussion's contributor, an unused answer kept as a gap) work in code whatever the model does. The prompt alone does not reliably control the model: every stricter prompt rule we tried for the open failures made another case worse.

**What it does not show:** the suite uses made-up records (the six sample records and three short notes) and one discussion. It says nothing about real lab records, longer records, or how often these failures happen in use.

### 1.2 Automated tests

Run with the fake model and no network on Nov 29: 95 backend tests pass (`uv run pytest -q`), and 156 frontend tests pass with 1 skipped (`npm test`). These check that the flow and the guards work, not whether users succeed.

### 1.3 User testing sessions

Two in-person sessions, run by Benedict, with the same two lab members outside the team, both CP1 interviewees: **P1**, a second-year master's student, and **P2**, a second-year PhD student. Details are in [design_rationale.md](design_rationale.md) §1.

- **Session 1, Nov 8, screen mockups:** both asked for **a clear flow** and for **answers that are verified**. Neither mentioned hint mode. The build put these two requests first (design_rationale.md §2 and §3).
- **Session 2, Nov 22 at noon, the working prototype on the real model:** the two used it together on one laptop (Benedict's), P1 as contributor and P2 as requester.
  - They liked the workflow.
  - At first they did not understand how it works; after an explanation, both used it without trouble.
  - They asked for file upload, because their notes are spread over many places. At the time the prototype took only pasted text; file upload was merged that evening (#32).
  - Neither raised hint mode.

**What this shows:** two lab members can do the core interaction together, one adding and confirming a record and the other asking about it, on the real model. The two things they care about most are the two things the design puts first: verified, cited answers and a short, visible flow.

**What it does not show:** that the tool can be used **without** an explanation. 04 §1 counts success only "without needing additional clarification", and both participants needed one at first. The notes also have no timed tasks or exact quotes, so they give no numbers for 04 §4. Two participants, both already familiar with the project from CP1, is fewer than the 4–5 in 04 §2.

### 1.4 Evidence the prototype now collects

The prototype keeps data for the study in 04 §3:

- **Every question and answer** is logged, with the requester, hint mode, the records search returned and the answer (`asks` table, `backend/app/db.py:50`). This lets us check after a session whether any answer contained an unsupported claim.
- **The encoder's first draft** is stored next to the version the contributor confirmed (`records.first_draft`, `backend/app/db.py:38`). This lets us count the contributor's corrections and find invented details (04 §3, "Contributor effort").

## 2. Status against the thresholds in 04 §4

| Criterion (04 §4) | Status | Evidence so far |
|---|---|---|
| Finding the right information: 4 of 5 within 5 minutes | **Not measured** | No timed task yet. A warning sign: in session 2 both participants needed an explanation before they could use the tool, and this criterion requires no clarification. |
| Understanding the information: 4 of 5 explain it correctly and tell documented facts from missing ones | **Not measured** | The design shows gaps and uncertainties separately (design_rationale.md §2), but no participant has been tested on it. |
| Usefulness for experimental work: 4 of 5 | **Not measured** | P1 and P2 asked for things the design does, which is a positive sign but not this measure. |
| Improvement over current practice: 4 of 5 faster, or finds what the baseline missed | **Not measured** | No baseline task has been run. |
| Acceptable contributor effort: confirm within 5 minutes, and would do it for real records | **Not measured** | P1 added and confirmed a record in session 2, but it was not timed, and we did not ask whether they would do it for their real records. `first_draft` is ready to count corrections. |
| Safety and reliability: no invented parameter presented as verified fact | **Partly tested, with the model only** | One invented direction of change was found and fixed in the suite. No invented number in the latest decoder run. Citations are enforced in code, and the UI flags numbers without a source. Not yet observed with users or real records. |

## 3. Changes to the plan since CP1

- **Two early sessions before CP2.** 04 §3 scheduled all sessions for Weeks 13–14, after the prototype. CP2 asks for two user testing sessions, so we held two short in-person sessions with lab members first: one on mockups (Nov 8) and one on the prototype (Nov 22) (§1.3). They do not replace the structured study.
- **The "enough to answer" rule is decided** (04 §5 left it open). An answer is "not enough" when search finds nothing, when the model finds the records do not answer, or when no citation survives the check (DECISIONS.md, "When the decoder says 'not enough'"). The safety criterion checks it.
- **The model is chosen** (04 §5 left it open): Qwen3-4B Q8_0 on an RTX 4090 the team hosts, not only the 8 GB GPU that 04 §5 assumed. A smaller model on the demo laptop's 8 GB GPU is the fallback (§4).
- **Logging is built in** (§1.4), so contributor corrections and invented details can be counted from the data, not only observed.

## 4. Not tested yet

- **The structured study in 04 §3**: scenario tasks with 4–5 participants, a baseline task with their current tools, timing, and the post-task interview. Every threshold in §2 depends on it.
- **First use without an explanation**: whether a new user can start without being told how the tool works. Both participants needed an explanation in session 2.
- **The contributor task, measured**: a researcher uploading their own (or an approved) record and confirming the draft, with time and corrections counted. P1 did the task in session 2, but it was not measured.
- **Reuse of a saved discussion by a second person**, the core collaboration claim (04 §3, step 3). The suite tests the decoder on it (`discussion-only` passes); no user has done it.
- **Two people using the prototype at once from separate devices** over the lab network (architecture §4). In session 2, P1 and P2 shared one laptop, which is the fallback in architecture §4. Campus Wi-Fi may block separate devices.
- **The local fallback model** on the demo laptop's 8 GB GPU, for when the team's server cannot be reached.
- **Real lab records.** All test data is made up and in English. Long, messy, or non-English records, and PDFs from Benchling, have not been tried with the model.
- **Hint mode with users.** Neither participant mentioned it, and its known failure (`competent-hint`) is open.

## 5. Next steps (Weeks 13–14, Nov 30 – Dec 13)

1. Run the team dry run of the scenarios and timing (04 §3).
2. Run the structured study with 4–5 lab members, prioritising CP1 interviewees, and including at least two contributor tasks and one saved-discussion task.
3. After each session, check the `asks` log for unsupported claims and compare `first_draft` with the confirmed record.
4. Test the fallback model on the demo laptop.
5. Report the results against §2, including where current practice does better, in CP3 (Week 15).
