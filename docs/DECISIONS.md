# Decisions Log

## 2026-09-21 — Initial code steward
**What:** Darius Lung is the initial code steward for the team.
**Why:** Decided through team discussion.

## 2026-10-24 — Team charter norms
**What:** The PR/task owner decides disagreements; the code steward decides if the owner cannot. GitHub is for work tracking, sync and work-specific discussion; LINE for quick chat.
**Why:** The CP1 charter needs a concrete decision process and communication norms. We rejected a weekly sync meeting and track work on GitHub instead.
**Led by:** Darius Lung

## 2026-11-18 — Repo docs layout
**What:** Project docs live in `docs/` (including `DECISIONS.md`, `AI_USAGE_GUIDELINES.md`, `CONTRIBUTORS.md`). The root keeps only `README.md` (all caps), and `.github/` keeps only GitHub tooling files such as the PR template.
**Why:** Keeps the repo root tidy and gives each doc one canonical location. We rejected keeping `DECISIONS.md` in `.github/`, because GitHub gives it no special treatment there, and at the root, because it clutters the top level.
**Led by:** Darius Lung

## 2026-11-19 — Model client speaks llama-server's OpenAI-compatible API; no Ollama
**What:** `app/llm.py` calls `/v1/chat/completions` (temperature 0, JSON schema via `response_format`, Qwen3 thinking off). `LLM_BACKEND` is `fake` or `llama_server`; Ollama is removed. The demo-laptop fallback is a small local `llama-server`, not Ollama.
**Why:** One protocol for the main server and the fallback, and no extra runtime to install and test. A schema-shaped reply is only a valid shape, so the citation check and question limit stay in code.
**Alternative rejected:** Keeping Ollama as a second backend (a second API to maintain and test, and the team prefers not to depend on it).
**Led by:** Darius Lung

## 2026-11-19 — When the decoder says "not enough"
**What:** An answer is `insufficient` when search returns no hits (no model call), when the model finds the hits do not answer the question, or when no cited record survives the citation check. A partial answer, or one from a record about a different case, is `answered` with the gaps in `uncertainties`. The rule is in `architecture.md` §4.
**Why:** Answers 03's open question with rules that code can enforce where possible: no hits and no valid citation are checked in code, so a model that ignores the prompt still cannot answer without a source. Partial answers stay useful to the requester, with what is missing said plainly.
**Alternative rejected:** A search score threshold decided by Part C (the score belongs to Part A's search, which is not built yet); `insufficient` for any partial answer (hides useful records).
**Led by:** Darius Lung

## 2026-11-20 — Code steward: Tommy
**What:** Tommy is the code steward for Fri Nov 20 and merges the PRs approved that day.
**Why:** The CP2 rotation in `docs/cp2/architecture.md` §6 (Tommy Nov 20, 李原誌 Nov 21, Benedict Nov 22).

## 2026-11-20 — A draft can be confirmed with empty gaps
**What:** A contributor can confirm a draft while some `gaps` are still empty. Empty gaps stay in `gaps`, and the record view shows them in the "Not recorded: Ask {contributor} if you need these" panel. Before confirming, the "Before you confirm" panel lists each empty gap ("Labmates will see them as not recorded"), so confirming with gaps is a deliberate choice.
**Why:** Contributors often don't know every detail, and blocking confirmation would keep useful records unsearchable (PRODUCT.md principle 3: keep the contributor's extra work small). Showing the gaps keeps documented facts visibly apart from missing ones (principle 2). We rejected requiring every gap to be filled before confirming, because it pushes contributors to guess or to leave drafts unconfirmed.
**Led by:** Benedict

## 2026-11-20 — Part A: keyword search with FTS5
**What:** `search()` is SQLite FTS5 over the confirmed `M` only (procedure, based on, changes with their reasons, troubleshooting, tags, contributors), with the `porter unicode61` tokenizer and BM25 ranking. The question becomes an OR of its keywords, after a short English stopword list (`retrieval/service.py`). Each keyword is quoted, so user text never acts as FTS5 syntax. `index()` writes a record into the index when it is confirmed.
**Why:** Architecture §4 chose FTS5 with `porter`. Keyword search with stemming is enough for six to a few dozen English records, needs no extra model, and is easy to explain. OR with stopwords removed finds a record that shares any meaningful word with the question; BM25 puts the record with more and rarer shared words first.
**Alternative rejected:** AND of all keywords (one extra word in the question would hide the right record). Embeddings stay the fallback if paraphrased questions are missed (architecture §4).
**Led by:** Tommy

## 2026-11-20 — Part A: "relevant enough" contributor, and evidence for the evaluation
**What:** `suggest_contributor()` (D3-3) counts a record only if it contains **more than half** of the question's keywords (1 of 1, 2 of 2, 2 of 3, 3 of 4). It adds up the search scores per contributor and returns the highest, or `None` if no record counts. An optional, repeatable `exclude` (the requester, and anyone already asked under D3-5) is never suggested, so nobody is pointed to themselves or back to someone who could not help (suggested by Darius in the #18 review; made repeatable for the frontend in the #20 review). Each record keeps the encoder's first draft (`records.first_draft`) next to the edited one, and an `asks` table is ready to log every question with its hits and answer, as evidence for 04 §3 (corrections, invented details).
**Why:** Architecture §6 asks for a written threshold. A keyword share is readable and does not depend on the number of records, unlike a fixed BM25 score.
**Alternative rejected:** A fixed BM25 score threshold (its scale changes with the number of records).
**Led by:** Tommy

## 2026-11-20 — Merge plan for Nov 21 (CP2 item 10) — proposal, to be agreed
**What:** On merge day, the steward (李原誌) merges in dependency order, and each PR is brought up to date with the current `main` (merge `main` into the branch, which avoids force-pushing shared branches, or rebase) and passes `ruff` and `pytest` before it is merged:
1. Any `models.py` change, reviewed by every owner (none planned).
2. Shared fixes first, for example `llm.py` (#16) and the fake-LLM and test-settings fixes asked for on #15, so every later PR is tested the same way.
3. Part A PRs (search, then suggestion and seed). Parts B and C use only `search()` and `index()`, whose signatures do not change.
4. Part B PRs (files, follow-ups), then Part C PRs (decoder, discussions). Discussions go through B's encoder.
5. Part D last, against the merged API.
Files several parts touch: `db.py` (B adds `follow_ups` and the file path, C adds discussion infos; Tommy reviews every SQL change), `main.py` (one router line per part), `tests/test_api_flow.py` (each part appends its own numbered steps) and `docs/DECISIONS.md` (append only). Conflicts there are resolved by the later PR's author.
**Why:** Merging in dependency order keeps `main` runnable after every merge, so the user tests on Nov 21–22 run on a working build.
**Led by:** Tommy

## 2026-11-21 — Code steward: 李原誌
**What:** 李原誌 is the code steward for Sat Nov 21 (merge day) and merges the PRs approved that day.
**Why:** The CP2 rotation in `docs/cp2/architecture.md` §6 (Tommy Nov 20, 李原誌 Nov 21, Benedict Nov 22).

## 2026-11-22 — Code steward: Benedict
**What:** Benedict is the code steward for Sun Nov 22 and merges the PRs approved that day.
**Why:** The CP2 rotation in `docs/cp2/architecture.md` §6 (Tommy Nov 20, 李原誌 Nov 21, Benedict Nov 22).

## 2026-11-20 — Check the draft: the confirm step stays an inline panel
**What:** "Confirm record" opens the inline "Before you confirm" panel (SCREENS.md §4), which now scrolls into view and takes focus; Escape and "Go back and check" return focus to "Confirm record". Publishing still takes two clicks.
**Why:** The panel rendered below the fold with focus left on the button, so the step looked broken (audit P1). We rejected a modal dialog, because it would change the spec for a step that needs neither interruption nor trapped focus.
**Led by:** Benedict Davon Martono

## 2026-11-20 — Check the draft: open row edits block Save and Confirm
**What:** While a draft row is open for editing, "Save draft", "Confirm record" and "Confirm and publish" refuse to run; the open row shows "Save or cancel this edit first." and takes focus. Leaving the page with unsaved edits asks first: `beforeunload` for reload and close, and react-router's `useBlocker` for in-app links, so `App` now uses a data router (`createBrowserRouter`).
**Why:** Typed text in an open row was silently dropped on an irreversible publish (audit P1). We rejected lifting each row's edit state up and applying it on publish, because every row's validation (required procedure, empty change) would then have to run at publish time. We rejected `beforeunload` alone, because it misses the header links.
**Led by:** Benedict Davon Martono

## 2026-11-21 — Frontend layout: one reading width, quiet tags in Sources
**What:** Single-column screens (Who, To review, Ask's main column) use a 760px reading width (`max-w-reading`), the main-column width of the two-column pattern, and the original record on Check the draft is sticky on desktop. In the Sources side card, project tags are a plain middot-separated text list instead of pills.
**Why:** Widths differed per screen (Who 560px, To review 1160px, Ask 1112px at 1920 wide), Ask jumped when Sources appeared, and seven tag pills took four rows in a 214px column. We rejected smaller pills (still four rows) and truncated tags (a tooltip does not work on touch).
**Led by:** Benedict Davon Martono

## 2026-11-22 — How a saved discussion is stored (D3-4)
**What:** `POST /api/discussions` stores the chat unchanged as an `Info` of kind `discussion`, with the question as its `title` and the person who answered as its `contributor`, so the draft goes to their inbox and only they can confirm it. The requester is not stored separately; the chat names them. A discussion gets no follow-up questions: the encoder does not ask for `kind == "discussion"` (Part B), and the route refuses with 500 if it ever returns a question, so no half-finished record is saved.
**Why:** Keeps `models.py` and the `infos` table unchanged, and the raw record stays exactly what the two people wrote (D1-3).
**Alternative rejected:** A `requester` column on `infos` (a `models.py` and schema change for a name the chat already shows); writing "Asked by ..." into `text` (changes the raw record).
**Led by:** Darius Lung

## 2026-11-22 — How the prompt suite runs and keeps its results
**What:** `backend/prompt_suite/run.py` runs every case in `prompt_suite/cases/<part>.json` against the real model (it refuses `LLM_BACKEND=fake`) and saves a dated results file under `docs/cp2/prompt_suite/results/`, with the model name and commit but never the server address or key. A case is an input plus properties checked in code (kind, citations, contributors, phrases that must or must not appear, no digits, an uncertainty, at most 30 s), and optionally a `judge` sentence that a person marks by hand in the results file. Decoder cases name their hits by sample file (`R01`, `D01`), so they do not depend on search or the encoder. Part B adds an encoder runner and `cases/encoder.json`.
**Why:** CP2 item 6 and architecture §5 ask for cases with required properties, run against the model, with results kept. Checks in code make a rerun cheap and comparable; some properties (cause vs fix, a hint that is not an answer) need a person.
**Alternative rejected:** Running the suite under `pytest` (it would need the model server and the network, which unit tests must not); checking only in code (would miss the cause/fix swap that was the first failure).
**Led by:** Darius Lung

## 2026-11-22 — Model: Qwen3-4B Q8_0 on llama-server (04 §5)
**What:** The encoder and decoder use Qwen3-4B (Q8_0 GGUF) on `llama-server`, hosted by the team on one RTX 4090 of a shared lab machine (about 7 GB of GPU memory) and reached over Tailscale. Settings: temperature 0, thinking off, JSON schema output, context 8192 tokens with 2 parallel requests. CP1 (04 §5) left the model open until CP2. Tested so far:
- **Speed:** 0.4–0.7 s per decoder answer on the prompt suite's cases; about 4 s for an encoder draft in the first test. Far under the 30 s limit (architecture §4).
- **Valid JSON:** every reply in the decoder suite runs validated as `Answer` (the schema constrains the shape; the values are checked in code).
- **Invented details:** the decoder suite checks for invented numbers and directions of change (`plasmid-amount`, the hint cases). Two failures were fixed by prompt changes; one remains, a hint that gives away an added step (`docs/cp2/prompt_suite/fail_then_fix.md`). Latest run: 6 of 7 decoder cases pass (`docs/cp2/prompt_suite/results/`).
- **Not tested yet:** the encoder cases (Part B), and the fallback, a smaller model on the demo laptop's 8 GB GPU.
**Why:** Records go to no outside AI service (04 §5). A 4B model is enough for answering from a few short records and drafting `M` from one record, it replies in under a second, and it leaves most of a shared GPU to its other users. A Q8_0 copy loses little quality against the full model and fits easily.
**Alternative rejected:** Qwen3-8B or 14B (about 10–19 GB, more of the shared GPU for no failure the 4B model has shown that a bigger one is known to fix; the first choice if the suite starts failing); a third-party model API (sends record text outside, which 04 §5 rules out).
**Led by:** Darius Lung

## 2026-11-22 — Part B: the encoder, follow-up questions and the text limit
**What:** `encode()` sends the record and the answers so far to the model, which always returns a draft and, if it has one, a question (`encoder/service.py`). Code then decides: a question is asked only for an upload with fewer than two answered questions; otherwise it goes into `gaps` and the draft is kept (D2-3b). The uploader is always the first contributor, and the upload's tags are kept. Questions live in a `follow_ups` table; an answer is stored only after the model call succeeds, so a 503 leaves the question open to retry. Pasted text over 12,000 characters is refused with 413.
**Why:** Asking for a draft every time means the two-question limit and discussions (no questions) need no second model call: code just drops the question. The model server has an 8192-token context; lab text with numbers and units is about 3-4 characters per token, so 12,000 characters leave room for the prompt, two answers and the reply.
**Alternative rejected:** Asking the model for either a question or a draft (a third question would need a second call to get a draft); truncating long text silently (the draft would miss part of the record without anyone knowing).
**Led by:** 李原誌
**Tried on the real model (Qwen3-4B, Nov 22):** the model asked the same question twice despite the prompt, copied the prompt's example question, and gave changes reasons the record does not state. So code now also drops a question that was already asked and removes repeated gaps; the draft comes before the question in the reply; the prompt has no example question and forbids guessed reasons.
**Known issue:** `based_on` stays null even when the record says `following Drive SOP "Transformation v2"`. Asked alone, the model finds it, so the cause is the number of fields, not the schema; an extra prompt rule did not help and made questions worse. The contributor fills it on review for now.

## 2026-11-22 — Part B: reading uploaded files
**What:** `POST /api/infos` also takes a `file` instead of `text`. `.txt` and `.md` are read as UTF-8, `.pdf` with `pypdf` and `.docx` with `python-docx` (paragraphs, then table rows), in `ingest/service.py`. The extracted text becomes the Info's `text` and goes through the encoder like pasted text, with the same 12,000-character limit. The original is saved under `data/uploads/<random id>/<its name>`, only after every check has passed, and `GET /api/infos/{id}/file` returns it. Errors: 413 over 10 MB, 415 other types, 422 a damaged file or no text (scanned pages, photos); the Add screen already shows 415 and 422 as "No text found".
**Why:** `pypdf` and `python-docx` (with `lxml`) install from wheels with no system packages, so `uv sync` is enough on every laptop. 10 MB is far above a text record and still small for the laptop. A random folder keeps the original name for the download without two uploads overwriting each other or a name reaching outside `uploads/`.
**Alternative rejected:** OCR for scanned pages (a large system dependency, and its errors would reach the draft unseen); keeping the file bytes in SQLite (architecture §6 asks for the original under `data/`, and the database would grow with every PDF).
**Led by:** 李原誌
**Known issue:** a `.txt` or `.md` file that is not UTF-8, for example Big5 saved by Windows Notepad, gets 422 "could not be read" (found by Benedict in the #32 review). Our test data is English and UTF-8; `cp950` as a fallback can be tried later.

## 2026-11-22 — Add a record: pasted text only until the server reads files
**What:** The Add a record screen hides the "Upload a file" tab while `FILE_UPLOAD_READY` (`frontend/src/api/client.ts`) is false, and the "text missing" message no longer mentions a file. The upload code and its tests stay; setting the constant to true brings the tab back when Part B's file upload (architecture §6, B PR 1) is merged.
**Why:** In the Nov 22 run against the real model, the tab offered something the backend cannot do yet: `POST /api/infos` takes only `text`, so every upload failed. Hiding it keeps the demo and the user tests on what works.
**Alternative rejected:** Keeping the tab with an error after upload (users would try it and fail); deleting the upload code (it would have to be rewritten once Part B adds files).
**Led by:** Benedict Davon Martono
**Update (Nov 22):** Part B's file upload is merged (#32), so `FILE_UPLOAD_READY` is now true and the tab is back.

## 2026-11-22 — Part B: encoder cases in the prompt suite, and a discussion's contributor
**What:** Six encoder cases in `backend/prompt_suite/cases/encoder.json`, run by `run_encoder` in `prompt_suite/run.py`. The runner answers each question with the case's next answer, then with "I don't know" (the Follow-up screen's Skip). `check_draft` checks the case's properties in code; `judge` lines are checked by hand. The cases are a complete record, a record full of values, a change with no written reason, an unclear record, every question skipped, and a discussion. A discussion's only contributor is now the Info's contributor (the person who answered), set in code.
**Why:** Architecture §6 asks for at least 5 encoder cases, typical and edge, run on the real model. In the first run the model listed the requester of a discussion as a contributor. A prompt rule did not stop it and made another case fail, so the rule is in code (`docs/cp2/prompt_suite/fail_then_fix_encoder.md`, cycle 2). The latest run passes 4 of 6 automatic checks; the two failures are needless questions on complete records. Of the three properties judged by hand, one fails: the draft for record 04 leaves out the efficiency result. All three are kept as known limits.
**Alternative rejected:** Changing the expected results so every case passes (the suite should show what the model still gets wrong); further prompt rules against needless questions (each one tried made the model guess reasons again).
**Led by:** 李原誌

## 2026-11-25 — Part B: an answer the draft does not use becomes a gap (#39)
**What:** After the model drafts, `_with_rules` in `encoder/service.py` checks each follow-up answer. If the answer has a number that is nowhere in the draft (`gaps` not counted, since a gap is a question: in run 2026-11-29-0023 the model's next question mentioned "the 5-year growth", which hid the answer), a gap is added: `How long …? Answered "5 years", which the draft does not use`. The wording reads right in all three places a gap appears: the review screen, the published record if left empty, and the change `"{gap}: {answer}"` if filled in (Benedict, #44 review) Skipped answers ("I don't know") and answers without numbers are not checked. The prompt suite has a new case, `enc-answer-conflict`, and an `answers_used` check.
**Why:** Benedict found (#39) that when an answer contradicts the record (record: 3 years, answer: 5 years), the model keeps the record's value and the answer disappears, while the review screen says every number checked out. CLAUDE.md puts guards in code. Code cannot tell which value is right, so it shows the conflict and the contributor decides.
**Alternative rejected:** A prompt rule only (cycle 3 showed that each new rule made another case worse); replacing the record's value with the answer's (the answer can be the wrong one, and code cannot tell which number in the draft it corrects); checking answers without numbers (word overlap would flag many answers the draft did use).
**Led by:** 李原誌

## 2026-11-25 — Part B: results are not changes, and short records (#40)
**What:** One sentence added to `changes` in `encoder/prompts/system.md`: a result or observation is not a change, and with no base protocol and nothing done differently, `changes` is empty. Two cases (`enc-short-no-sop`, `enc-short-observation`) and a `no_changes` check in the prompt suite.
**Why:** On a short record with no SOP the model listed the record's facts as changes, with reasons like "Record states this" (#40). The sentence fixed it in every run that showed it, and no other case got worse (`docs/cp2/prompt_suite/fail_then_fix_encoder.md`, cycle 4).
**Alternative rejected:** An example in the question rules against asking what the record says (fewer needless questions, but `enc-no-reason` guessed a reason again); a code check for needless questions (code cannot tell reliably whether a question is answered by the record); a `results` field in the draft (the real fix for results that go missing, but it changes `models.py`, which needs every part owner's review: proposed, not done here).
**Led by:** 李原誌

## 2026-11-28 — Code steward: 李原誌, until CP2 submission
**What:** 李原誌 is the code steward from Sat Nov 28 until the CP2 submission on Sun Nov 29, including merge day. He reviews the open PRs, merges the approved ones, and writes the merge-day plan. When he is the author (for example #44), another member approves and he merges (charter §2).
**Why:** No steward was recorded after Benedict's turn on Nov 22, and the PRs before CP2 need one person who merges them. CP2 asks each member for two approvals as code steward, each with a real comment, and 李原誌 has not reviewed a CP2 PR yet.
**Alternative rejected:** Going on without a steward, with authors merging their own PRs as #36–#43 were; repeating the Nov 20–22 rotation (with one day left, not enough for three turns).
**Led by:** Benedict Davon Martono

## 2026-11-29 — User tests on Nov 8 and Nov 22: no design change before CP2; hint mode kept but not a priority
**What:** Two lab members outside the team, both CP1 interviewees (P1, second-year master's; P2, second-year PhD), saw the design canvas mockups on Nov 8 and used the prototype on the real model on Nov 22 at noon, together on Benedict's laptop, P1 as contributor and P2 as requester, both in person.
- On Nov 8 both asked for a clear flow and for verified answers; the build put both first (cited answers, number flags, visible gaps, the "Before you confirm" panel, step progress on the contributor's path).
- On Nov 22 they liked the workflow but needed an explanation before they understood how it works, and asked for file upload. At the time the prototype took only pasted text; file upload was already planned and was merged that evening (#32). We made no other change before CP2. The structured study will check first use without an explanation (04 §1).
- Neither mentioned hint mode in either session, so it stays as built and gets no more prompt work for CP2; its known failure (`competent-hint`) stays open.

Recorded on Nov 29, when the design rationale was written. Details: `docs/cp2/design_rationale.md` §1.
**Why:** The verification and flow requests were already met, and file upload was already on its way. A first-use explanation in the app would be new UI right before CP2, with no evidence yet on what users need; the study in Weeks 13–14 will give that. Two participants not mentioning hint mode is a reason to lower its priority, not to remove a feature that came from the CP1 interviews (02 §3, 5b-5).
**Alternative rejected:** Removing hint mode (too little evidence, and it would drop a CP1 finding); more prompt rules for hint mode (each one tried made another case worse, `docs/cp2/prompt_suite/fail_then_fix.md` cycle 3); adding a first-use explanation before CP2 (untested, and it would change the build the study measures).
**Led by:** Benedict Davon Martono

## 2026-11-29 — Merge plan for the CP2 submission
**What:** The steward (李原誌) merges the last PRs before CP2 in this order. Each PR is brought up to date with `main` (merge `main` into the branch) and passes `ruff` and `pytest` before it is merged; someone other than the author approves (charter §2).
1. #44 (Part B, unused answers become gaps, fixes #39).
2. The #40 PR (Part B, results are not changes). It is built on #44, so it is updated with `main` right after #44 is merged.
3. Any other PR approved before the cut-off, smallest first.
**Cut-off:** 21:00 on Sun Nov 29. Nothing is merged after it; the last commit on `main` is tagged `cp2`, and that tag is the repository link in the submission.
**Why:** The two Part B PRs touch the same files (`encoder/service.py`, the encoder cases, the prompt card), so merging them in order keeps the conflicts to one. A cut-off and a tag mean the submitted repository matches what we checked, even if someone pushes later.
**Alternative rejected:** Merging the #40 branch alone, without #44 (it contains #44's commits, so #44 would be merged without its own review); no cut-off (a late merge could break `main` after the last test run).
**Led by:** 李原誌
**Outcome (2026-11-29):** merged #44, #47, #46 and #48, in that order; closed none. #47 went in before #46, against the plan, and #46 was merged by Benedict, not the steward; #46 and #48 were merged after the 21:00 cut-off. Conflicts only in `DECISIONS.md` and `AI_PROMPTS.md` (entries appended by several PRs), resolved by keeping both entries in date order. Fresh-clone test by Benedict on `b04a2d6` (after #46): worked. The README steps ran as written, backend ruff clean and 95 tests passed, frontend lint, typecheck and 156 tests passed (1 skipped), and the main task ran end to end on the real model. `main` is green. Details in `docs/merge_day.md`. Left for after CP2: #41, #25 and #49 (a `results` field for the draft, and needless questions).

## 2026-11-29 — Walking skeleton done in writing, without a new slice
**What:** We did the walking-skeleton worksheet over LINE and GitHub on Nov 28–29 instead of a live session (`docs/walking_skeleton.md`). Everyone wrote their one-sentence description and team check on their own, and explained a part someone else wrote. We traced the path but did not build a new slice, so there is no session PR.
**Why:** We could not find a time before the CP2 deadline when all four of us were free. The prototype already ran end to end, so we traced the path and compared our sentences instead of building a new slice.
**Alternative rejected:** Writing it up as if we had met (that would not be true); skipping the worksheet (we would lose the comparison of our four sentences and the cross-explanations).
**Led by:** Benedict Davon Martono

## 2026-12-10 — Frontend: first-use guidance
**What:** Five small pieces of text so a new lab member can start without being told how LabKnow works:
- On Ask, a "How LabKnow works" panel in the side column: the whole flow in four plain steps (a labmate adds a record, LabKnow writes a draft summary that the labmate checks and confirms, you ask and get an answer from confirmed records that names the labmate each record came from, and if the records aren't enough it helps you choose someone to ask). It is open until the person closes it; closing it is kept per person in `localStorage` (`labknow.howItWorksClosed`), and it can be opened again. Once something has been asked, it starts closed. Sources take its place when an answer has them.
- An example question under the Ask box.
- On Ask, when no one in the lab has confirmed a record, the "not enough" answer says so first and offers Add a record.
- On To review, a new person (no drafts and nothing confirmed yet) sees "Nothing to review yet" and what the page is for, instead of "You're all caught up".
- On Who are you, the first line now says what LabKnow does.

It reuses the "What happens next" list from Add a record (now `components/StepList.tsx`) and adds no dependency. This replaces the Nov 29 choice not to add a first-use explanation before CP2, which was about the CP2 build; this change is for the structured study.
**Why:** In the Nov 22 session both participants did not understand how the tool works until Benedict explained it (`docs/cp2/design_rationale.md` §1, `docs/cp2/evaluation_report.md` §1.3), and 04 §1 counts success only "without needing additional clarification". The structured study starts Dec 10.
**Alternative rejected:** A step-by-step tour or a modal on first visit (a new library or a lot of new UI right before the study, and it blocks the main action instead of sitting beside it); a panel that disappears for good once dismissed (a person who closes it too early could not get it back).
**Led by:** Benedict Davon Martono

## 2026-12-10 — Part B: text addressed to an AI becomes a gap, checked in code (#51)
**What:** `find_ai_instructions()` in `encoder/service.py` matches a fixed list of English phrasings ("ignore/disregard/forget … previous/above … instructions", "reply only with", "system prompt", "you are an AI …"). If the record, a follow-up answer or the model's draft matches, `_with_rules` adds the gap "The original record has text addressed to an AI. It is left out of this draft and should stay out". New prompt-suite case `enc-ai-instruction`. Part D's share, checking the fields the contributor edits in the "Before you confirm" panel, is proposed in #51.
**Why:** In the Week 13 hidden-instruction test the model ignored the line, but nothing told the contributor, who could type it back into a field and confirm; the decoder then sends it to the model on every ask that finds the record. Gaps are already shown on the review screen and in the confirm panel, so this needs no change to `models.py` or the frontend. The gap does not quote the text: a gap left empty is published, and the decoder reads it ("Not recorded: …").
**Alternative rejected:** A `warnings` field on `RecordView` or a new endpoint (changes `models.py`, needs every part owner's review before CP3); blocking confirm (a record may be about prompt testing on purpose); asking the model to find such text (it is the thing being tested). Known limit: paraphrases and other languages are not caught.
**Led by:** 李原誌

## 2026-12-10 — Part B: #52 (a problem dropped when its fix is a change) kept as a known limit
**What:** No prompt change for #52. We added the case `enc-problem-fix`, a check that `troubleshooting` contains given phrases, and two stricter checks on existing cases (`enc-no-reason`: no "does not specify", the sentence one rejected wording added; `enc-short-observation`: no "possibly" or "strain X"). The limit is in the prompt card. Details: `docs/cp2/prompt_suite/fail_then_fix_encoder.md`, cycle 6.
**Why:** Seven wordings of the `troubleshooting` line were tried on the real model. Each one that kept "low yield" made the model guess a reason, a cause or a direction of change in another case ("to improve efficiency", "possibly due to failed transformation or contamination", "increased plasmid dose"), which is the failure 04 §4 is about. A dropped problem is worse for search, but the contributor sees the original record next to the draft and can add it; a guessed cause looks like a fact.
**Alternative rejected:** Keeping a wording that fixed #52 with a cost on another case (one looked acceptable on four cases, but the full run showed a guessed cause). A second, narrow model call for the problem and the fix, or indexing the original text for search (Part A): possible next steps, not tried before CP3.
**Led by:** 李原誌

## 2026-12-11 — A `results` field in M, stored and searched (#49, part 1)
**What:** `RecordDraft` gets `results: list[str] = []`: what was measured or seen (a count, a size, a mass, a before/after value). Part A stores it with the rest of `M` (`records.data`, no table change) and adds a `results` column to the search index `records_fts`, filled by `index_record`. A database whose index has no `results` column is refused at start-up with `OutdatedDatabaseError`, like the `first_draft` change; delete `data/app.sqlite3` once and run the seeder again. The six sample records list their results. The encoder sends `RecordDraft`'s JSON schema to the model, but the demo run on Dec 11 showed that the schema alone is not enough: the model left `results` empty until the prompt described it. The other parts read it in the next entry: Part B's prompt line, Part C's `_format_record`, and Part D's review screen and record page.
**Why:** Three of the four judged fails in run `2026-11-29-0027` are results left out of `M` (#49). A requester searching `M` cannot find a yield or an efficiency that is only in the raw text, and only `M` is searched (D2-3a).
**Alternative rejected:** Putting results in `changes` (#40 showed that makes results look like changes); a prompt rule only, with no field (the model has nowhere to put them); searching the raw upload text (unreviewed text would become searchable); a migration that adds the column (there is no migration code, and `data/` holds only test data).
**Led by:** Tommy To Ming Fung

## 2026-12-11 — Fixes from the real-model demo run (#49, part 2)
**What:** The demo run with the real model (Qwen3-4B, demo record L1–L6) found that a confirmed record often could not answer the question it was written for. Fixed without a new field in `M`:
- Part B: the prompt describes `results`; a saved discussion is marked as one in the model's input, and the prompt asks for the question's topic and the answer in `procedure` (with an example on another topic). An answer in words that the draft does not use now becomes a gap, like an answer with numbers (#39); answers made only of filler words ("Yes.", "No, same as the SOP.") are not checked.
- Part C: `_format_record` sends the results, labelled "Result (what was measured or seen)". Hint mode leaves them out, and asks for the full answer first: if the records are not enough, that is the reply, so a hint never points to a record without the answer.
- Part D: Save draft and Confirm keep `results`; Check the draft shows and edits them (one per line, number check included); the record page lists them.
**Why:** In the demo, Dana's glycerol record kept only its title, so "How do I make a glycerol stock?" got "not enough" after it was confirmed (L1, L3); Alex's discussion became two questions about itself, and the answer misled the requester (L5); a hint pointed to a record that the full answer then called not enough (L6). The prompt suite on the real model: 12 of 16 automatic checks before and after, the same four cases failing; in `enc-numbers`, already failing, `troubleshooting` is now empty because the problem went to `results`.
**Alternative rejected:** A `steps` field in `M` for the method and a discussion's answer (needs every part owner's review; left for the team to discuss); sending the raw upload text to the decoder (unreviewed text, D2-3a); three more prompt sentences (open questions only, no stated facts as gaps, amounts in `procedure`), which the ablation on the real model showed did nothing or broke other cases; telling the hint prompt to stay "insufficient" (fixed L6 but made `clump-hint` give the fix away).
**Led by:** Tommy To Ming Fung

## 2026-12-16 — Decoder: hint check in code
**What:** In hint mode, `check_hint` (`decoder/service.py`) runs after the citation check. It drops a sentence of the hint, or an uncertainty, that has a number or repeats a "Changed from the base protocol" line of any record search returned, cited or not (word overlap: every word of one part of the line, all but one for a part of four or more words). If the kept sentences no longer name a contributor, "The record by … shows what helped." is added. If no safe sentence is left, the hint is replaced with a fixed one that names the contributors and points to their changes. `hint.md` is unchanged.
**Why:** `competent-hint` gave the fix ("adding an extra cold wash improved efficiency"), and the three stricter hint prompts tried in fail-then-fix cycle 3 each made another hint case worse. #49 also reported hints that state numbers. CLAUDE.md asks for guards in code. Decoder suite: 6 of 7 before, 7 of 7 after (`results/2026-12-16-1400.md`, `2026-12-16-1409.md`).
**Alternative rejected:** Another prompt rule (cycle 3 showed it moves the failure to another case); replacing the whole hint whenever one sentence leaks (it lost "look at the wash steps", the part that makes it a hint); asking the model to check its own hint (a second call, and the same model that made the mistake).
**Led by:** Darius Lung

## 2026-12-16 — Model calls: prompt cache off, so runs repeat
**What:** `llm.py` sends `"cache_prompt": false` with every request, so `llama-server` computes the whole prompt each time instead of reusing the cached start of the previous one. The server keeps two slots (`-np 2`).
**Why:** At temperature 0, the same question got different answers depending on what was asked before. Two decoder suite runs of the same code a minute apart gave 6 and 5 of 7 (`results/2026-12-16-1435.md`, `1436.md`); in the second, `clump-hint` said "Try doubling the wash volume". Tested on the server: reusing part of a cached prompt, or sharing the GPU batch with another request, changes the reply; with the cache off, the same request gave the same reply every time. With the fix, three runs (one after an encoder request) gave identical answers in all 7 cases (`1438.md`, `1439.md`, `1440.md`). Cost: about 45 ms per request (50 ms instead of 6 for the decoder's prompt), against the 30 s limit. The new AI usage rule asks for before-and-after results, which only mean something if runs repeat.
**Alternative rejected:** One slot (`-np 1`), which would also make two requests at the same moment repeatable, but a second user would wait for the first, and the user tests may have two people at once; so answers can still differ slightly when two people ask at the same moment. A fixed seed (temperature 0 already picks the most likely word; the difference comes from the arithmetic, not sampling).
**Led by:** Darius Lung

## 2026-12-16 — Phase 3 steward rotation and freeze
**What:** One code steward a day until the demo freeze: Benedict (Wed Dec 16), Tommy (Thu Dec 17), Darius (Fri Dec 18) and 李原誌 (Sat Dec 19, until the cut-off). The steward reviews open PRs and merges approved ones once they are up to date with `main` and pass `ruff` and `pytest`; if the steward wrote the PR, another member approves it (charter §2). Order: #54 (merged Dec 16), #53, #55, the `results` PR (`feat/part-a-results-field`), #56, then the D02 sample discussion. **Cut-off:** Sat Dec 19, 21:00. The last commit on `main` is tagged `cp3-demo`; the user test sessions (from Sun Dec 20) and the Dec 21 demo both run on it.
**Why:** Nothing had been merged since the `cp2` tag, and no steward had been recorded since Nov 28. The course says the version we demo on Dec 21 is the version we report, and the test sessions have to run on that same build. A turn for each member after CP2 also spreads the reviewing, which the CP2 feedback (Dec 14) asked for.
**Alternative rejected:** One steward for every day (puts all the reviewing on one person again); no cut-off (a late merge would change the build in the middle of testing); freezing on Fri Dec 18 (one day less for reviews, and the first sessions cannot start before Sun Dec 20 anyway).
**Led by:** Benedict Davon Martono

**Outcome (2026-12-20):** merged #54 (Benedict, Dec 16); #58, #59, #55, #56 and #53 (Tommy, Dec 17); #57 (Darius, Dec 18); and #60, the `results` PR (李原誌, Sun Dec 20, 14:59). #57 and #59 were not in the planned order, and #56 went in before #53 and #60, against it. **#60 was merged about 18 hours after the cut-off:** its last approvals came in before it (Darius Dec 18, Benedict Dec 19), but it was not merged by 21:00. It was kept rather than left out, because no user test session had run yet, so every session and the demo still run on one build, and the demo and the CP3 report depend on the `results` field (#49). `cp3-demo` is on `5fc6372`, the #60 merge and the tip of `main`; it is the commit we demo on Dec 21 and report in CP3. Checks on `5fc6372` (Benedict, Dec 20): backend ruff clean and 128 tests passed, frontend lint and typecheck clean, 171 tests passed (1 skipped), build OK. Not merged: the D02 sample discussion (no PR yet); for the sessions it is pasted through "save the discussion" and confirmed as Dana before each LabKnow block. Any fix after Dec 21 is listed in the CP3 report, as the course asks.

## 2026-12-16 — Code steward: Benedict
**What:** Benedict is the code steward for Wed Dec 16 and merges the PRs approved that day.
**Why:** The Phase 3 rotation above.

## 2026-12-17 — Code steward: Tommy
**What:** Tommy is the code steward for Thu Dec 17 and merges the PRs approved that day.
**Why:** The Phase 3 rotation above.

## 2026-12-18 — Code steward: Darius
**What:** Darius is the code steward for Fri Dec 18 and merges the PRs approved that day.
**Why:** The Phase 3 rotation above.

## 2026-12-19 — Code steward: 李原誌
**What:** 李原誌 is the code steward for Sat Dec 19 until the 21:00 cut-off, merges the PRs approved that day and tags the last commit `cp3-demo`.
**Why:** The Phase 3 rotation above.

## 2026-12-19 — Decoder: `competent-hint` after #60 kept as a known limit
**What:** No change to `check_hint` for "Look at the cold wash step.", which `competent-hint` gives since #60 (the hint sees only the record the full answer cited). The prompt card lists it under Known limits; fail-then-fix cycle 3 has the run. Decoder suite: 6 of 7 (`results/2026-12-19-0301.md`).
**Why:** The hint names the step, not what was done, and still says whose record to read. Catching it means allowing two missing words for long changes, and any change to the check needs the whole suite rerun and judged; the CP3 cut-off is 21:00 today. Agreed with Tommy on #60.
**Alternative rejected:** Loosening the match now (untested before the freeze); giving the hint call all the hits again, as before #60 (brings back the hint that picked another record, demo record M5).
**Led by:** Darius Lung
