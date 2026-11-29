# CP2: Design Rationale

This file explains the main interaction design decisions in the CP2 prototype and what shaped them (CP2 item 2). What the product does is in [03 Interaction Design](../cp1/03_interaction_design.md); how it is built is in [architecture.md](architecture.md); each decision's full entry is in [DECISIONS.md](../DECISIONS.md). This file does not repeat them; it says **why** the design is the way it is.

The design was shaped by three sources, in this order:

1. **The CP1 interviews** with five researchers in one wet lab ([02 §3](../cp1/02_problem_statement.md)): repeated questions to senior members, records that cannot be found or are incomplete, troubleshooting knowledge that is never written down, and the requirement that unpublished data stays in the lab.
2. **Two user testing sessions** with lab members outside the team (§1 below).
3. **What the model could and could not do**, found by the prompt test suite ([prompt_card.md](prompt_card.md), [fail_then_fix.md](prompt_suite/fail_then_fix.md), [fail_then_fix_encoder.md](prompt_suite/fail_then_fix_encoder.md)).

## 1. User testing

### Participants

Two lab members outside the team took part in both sessions, in person. Both are members of the wet lab the tool is built for, so they are the target users in [04 §2](../cp1/04_evaluation_plan.md#2-target-users), and both were among the five CP1 interviewees ([02](../cp1/02_problem_statement.md)), as 04 §2 prioritised. They are identified only by label. Benedict ran both sessions.

- **P1:** second-year master's student.
- **P2:** second-year PhD student.

### Sessions

| Session | Date | What they saw |
|---|---|---|
| 1. Mockup review | 2026-11-08 | The screen mockups on the design canvas (one board per screen, `frontend/SCREENS.md`), before any code was written |
| 2. Prototype test | 2026-11-22, noon | The working prototype on the real model (Qwen3-4B on the team's `llama-server`), on Benedict's laptop. They used it together on that one laptop: **P1 as contributor** (added a record as pasted text, reviewed and confirmed the draft) and **P2 as requester** (asked questions and read the cited answers) |

### Session 1 (Nov 8, mockups): what they told us

1. **They want a clear flow** through the tool.
2. **They want answers to be verified**, not taken on the model's word.
3. **Hint mode did not come up.** Neither participant mentioned hint mode (D3-1a) or asked for it. We read this as "not a priority for them", not as "they do not want it": they did not reject it either.

**What changed because of it:** the build (scaffold Nov 19, frontend and AI parts Nov 20–22) put these two requests first. Answers that cite their records and name contributors, and "only confirmed records are searchable", were already in 03. The build added the checks a reader can see: number flags on answers and drafts, visible gaps, and the "Before you confirm" panel (§2). For the flow, it added the step progress on the contributor's path and a single review screen (§3).

### Session 2 (Nov 22, prototype): what they told us

1. **They liked the workflow.**
2. **At first they did not understand how it works.** After Benedict explained it, both understood it and used it without trouble.
3. **They asked for file upload**, because their research notes are spread over many places.
4. **Hint mode did not come up**, as in session 1.

**What changed because of it:**

- **No design change for CP2.**
- **File upload** was already in the CP1 plan (03 "First Version") and in progress in Part B. At the time of the session the server could not read files yet, so P1 pasted text. File upload was merged that evening (#32), so the Add a record screen now takes PDF, DOCX, TXT and Markdown files as well as pasted text. Their request confirms it was the right next feature. Reading files straight from Benchling, Drive or the NAS (03 D2-2a) is still after CP2.
- **First use needs an explanation.** We did not change the prototype for this before CP2. It matters for the evaluation: 04 §1 counts success only "without needing additional clarification", so the structured study has to check whether a new user can start without being told how the tool works (evaluation_report.md §4). A short first-use explanation in the app is a candidate for Phase 3.
- **Hint mode** stays in the prototype: it comes from the CP1 combined notes (02 §3, item 5b-5), and two participants not mentioning it is not enough reason to remove it. We do not spend more effort on it for now (see §5).

### Limits of these sessions

- Two participants, one lab, and both were CP1 interviewees, so they already knew what the tool was for. The findings are qualitative.
- Our notes record what the participants said and did in general, not timed tasks or exact quotes. These sessions are therefore evidence for the design direction, not for the success thresholds in 04 §4. The structured evaluation is still planned ([evaluation_report.md](evaluation_report.md) §4).

## 2. "Answers must be verified": decisions that support it

This was the participants' main request, and it is also the main risk in [04 §4](../cp1/04_evaluation_plan.md#4-minimum-evidence-threshold): a model presenting an invented parameter as fact. The design answers it in layers, and the important checks are in code, not only in prompts, so they hold whatever the model does.

| Decision | What shaped it | Where |
|---|---|---|
| **Only records a contributor has confirmed are searchable.** A draft is never used in an answer. | 03 D2-3a; the participants' request that answers come from checked records. | Search filters on `status = 'confirmed'` (`backend/app/db.py:277`, `:288`). |
| **Only a listed contributor can confirm a record**, and a confirmed record cannot be edited. | The person who did the experiment is the one who can vouch for it (03 D1-4, D2-3a). | `backend/app/api/records.py:56` (403), `:21` (409). |
| **Every answer cites its source records and names their contributors.** A cited ID that search did not return is removed, the contributors are recomputed from the cited records, and an answer with no valid citation left becomes "not enough". | 03 D3-1; the "invented parameter" failure in 04 §4. | `check_citations`, `backend/app/decoder/service.py:16`. |
| **"Not enough in the records" is a normal answer**, with what is missing listed as uncertainties. No search hits means the model is not called at all. | 03 D3-2; it is better to say "not recorded" than to guess. | DECISIONS.md "When the decoder says 'not enough'"; `backend/app/decoder/service.py:53`. |
| **Numbers are checked against the source.** On the answer, any number-with-unit that is not in a cited record is flagged "Don't use it without checking". On the draft review, any number that is not in the record or the contributor's answers is flagged before confirming. | Researchers read amounts, volumes and temperatures off the screen and use them at the bench; the model invented a direction of change in the suite (fail-then-fix cycle 2). | `frontend/src/screens/requester/numberCheck.ts`, `frontend/src/lib/numbers.ts:108`. |
| **Gaps are shown, not hidden.** What the encoder could not fill in stays visible as "Not recorded: Ask {contributor} if you need these". | Keep documented facts visibly apart from missing ones (PRODUCT.md principle 2). | DECISIONS.md "A draft can be confirmed with empty gaps". |
| **The original record is one click away** from every answer and record (link, and the original file when one was uploaded). | 03 D1-3; a reader verifies a parameter against the original before using it (04 §5). | Record view, `frontend/SCREENS.md` §9. |

## 3. "A clear flow": decisions that support it

| Decision | What shaped it | Where |
|---|---|---|
| **The contributor's path is three visible steps**: "Record added", "Question N of at most 2", "Check the draft". | A clear flow (§1); keep the contributor's extra work small (PRODUCT.md principle 3). | `frontend/src/screens/contributor/FollowUpScreen.tsx:236`. |
| **At most two follow-up questions, enforced in code.** A third question goes into `gaps` instead of being asked, and "Skip" is always possible. | 03 "First Version"; CP1 interviewees would share records only if it did not mean extra work (02 §3). A model that ignores the prompt still cannot ask more. | `MAX_QUESTIONS`, `backend/app/encoder/service.py:18`, `:107`. |
| **One review screen, read as proofreading, not a form.** The draft is read-only text with an "Edit" link per row; confirming opens an inline "Before you confirm" panel that lists unchecked numbers and empty gaps. | A clear flow; confirming is irreversible, so the last step says what will happen. | DECISIONS.md "Check the draft: the confirm step stays an inline panel" and "open row edits block Save and Confirm". |
| **A draft can be confirmed with empty gaps.** | Blocking confirmation would push contributors to guess or leave records unconfirmed. | DECISIONS.md "A draft can be confirmed with empty gaps". |
| **One inbox ("To review") instead of notifications.** | 03 left notifications open; one place to look is simpler than a second channel for CP2. | architecture.md §3 Part D. |
| **Waiting, error and empty states are spelled out**: a waiting card with elapsed seconds for model calls, "Can't reach the model" with all input kept on 503. | Model replies can take seconds and the model server can be unreachable; the user should never wonder whether something is happening. | `frontend/SCREENS.md` "Global". |
| **One reading width** across screens, so pages do not jump when sources appear. | Widths differed per screen, and Ask jumped when Sources appeared. | DECISIONS.md "Frontend layout: one reading width". |

## 4. People decide, records stay in the lab

| Decision | What shaped it | Where |
|---|---|---|
| **LabKnow never contacts anyone.** On "not enough", the requester chooses "Suggest someone" or "I'll choose"; nothing is selected by default. The tool builds a message the requester can copy and send themselves. | 03 D3-2/D3-3 (consent); asking a labmate in person or over LINE is how help works in the lab (PRODUCT.md). | `frontend/src/screens/requester/HelpStep.tsx:88`. |
| **A suggestion is made only when a contributor's records are relevant enough**, and never points to the requester or to someone already asked. | 03 D3-3 ("if no sufficiently relevant contributor is found, the decoder notifies the requester"). | DECISIONS.md "Part A: 'relevant enough' contributor". |
| **A saved discussion needs both people's agreement** (an unticked checkbox), and the draft goes to the person who **answered**, who confirms it. | 03 D3-4; the answer belongs to the person who gave it. The model listed the requester as a contributor, so this is in code (encoder cycle 2). | `frontend/src/screens/requester/DiscussionNewScreen.tsx:151`; DECISIONS.md "How a saved discussion is stored". |
| **The model runs on a server the team hosts**; records go to no outside AI service. | CP1 interviews (02 §3, 5b-4): unpublished data must stay in the lab. | DECISIONS.md "Model: Qwen3-4B Q8_0 on llama-server". |

## 5. How the model's limits shaped the design

The prompt suite showed that Qwen3-4B follows some rules only part of the time, and that adding prompt rules often made another case worse ([fail_then_fix.md](prompt_suite/fail_then_fix.md) cycle 3, [fail_then_fix_encoder.md](prompt_suite/fail_then_fix_encoder.md) cycle 3). So the design moves guards out of prompts and into code and UI wherever possible:

- **Rules in code:** the citation check, the two-question limit, a discussion's contributor, dropping a question that was already asked, and keeping an answer the draft does not use as a gap (#39).
- **Checks in the UI:** the number flags and the "Before you confirm" panel catch what the model gets wrong, and the contributor reads every draft before it is searchable.
- **Known limits we accept for CP2:**
  - Hint mode can give away a fix that is an added step (`competent-hint`). Since neither participant mentioned hint mode (§1), we keep it as it is rather than spend more prompt work on it, and a hint should be read as "where to look".
  - The encoder sometimes asks a question the record already answers. This costs the contributor one "Skip", and the question becomes a gap.
  - The draft has no field for results (counts, sizes, before/after values), so the model leaves them out; the contributor adds them on review. A `results` field needs a change to `models.py` (#40).
  - `based_on` is often left empty; the contributor fills it in on review.

## 6. Still open

- Whether a new user can start without an explanation. Both participants needed one in session 2 (§1).
- Whether contributors would do the review step for their real records, and how long it takes (04 §4, "Acceptable contributor effort"). Not tested yet.
- Access permissions between lab members (03, 5b-4). Not in CP2.
- Reading photos and scanned pages. Not in CP2; a pasted summary is the fallback.
