# LabKnow: Final Report

Group 17: Benedict Davon Martono, Darius Lung Wei Liang, Tommy To Ming Fung and 李原誌. 535527, CP3, December 24, 2026.

<!--
HOW TO FILL THIS IN
- Replace every "> TODO" block with your text, then delete the TODO. Keep the headings.
- Write in your own words. Short sentences, about the length given in each TODO.
- Link a DECISIONS.md entry or a PR for each important claim: the graders open the links.
- Describe the build we demoed: tag cp3-demo (5fc6372).
- Before making the PDF, search for "TODO" and "<!--". Nothing may be left.
-->

## 1. Technical: what we built and how it works

### 1.1 Overview

*Written by Benedict.*

LabKnow is a web app for people who share a wet lab. One person adds a lab record, and other people can ask questions about it later and see who wrote it.

A record goes through these steps:

```text
Add a record (paste text or upload a file)
  -> the model writes a draft, and may ask up to two questions
  -> the person who added it checks the draft and confirms it
  -> the record can now be found by search
Ask a question
  -> search finds confirmed records
  -> the model answers from those records only
  -> the answer shows its sources and who wrote them
```

If the records do not have the answer, the app says so and helps the person choose a labmate to ask. After they solve it, they can save the discussion as a new record.

The backend is Python with FastAPI, and the data is in one SQLite file. The frontend is React and TypeScript. FastAPI also serves the built frontend, so the whole app starts with one command.

The model is Qwen3-4B. It runs on our own `llama-server`, on a lab machine that Darius looks after. We host it ourselves because keeping unpublished data inside the lab came up as a requirement in our CP1 interviews. The cost is that a 4B model makes more mistakes than a large one, so we put the important checks in code and ask a person to confirm every draft.

Before we split the work, we made a small version that went through the main steps with fake AI parts ([#13](https://github.com/benedictdavon/nycu-ai-itl/pull/13)). Claude Code wrote it, and I decided what it should cover and checked it. The data types that all parts share are in one file, `backend/app/models.py`. Everyone could then build their own part and replace the fake one. The fake model is still there for the tests, and for running the app without a model server.

### 1.2 How we use AI

*Written by Darius and 李原誌.*

**Approach: a fixed workflow.** The model has two separate jobs, and our code decides when each one runs. The encoder turns one raw record into a draft. The decoder answers one question from up to five confirmed records that search found. One prompt with every record in it would stop fitting as records are added, and nobody could check what the answer was based on. An agent that chooses its own steps is harder to test and to trust with a 4B model, and our steps are always the same.

| The model decides | Our code decides |
|---|---|
| What goes in each field of the draft | Whether a record can be searched: only after a person confirms it |
| Whether to ask a follow-up question, and which one | How many questions it may ask: at most two per record |
| Whether the records found answer the question | Which records it sees: the top five from search. With no hits, the model is not called |
| The wording of the answer, and which records it cites | Whether each cited record was really found, and whose names are shown |
| The wording of a hint | Whether a hint sentence is removed because it repeats a change or has a number |

**When the AI is wrong.** The person who added the record sees the draft next to the original text, and can edit it before confirming. The reader of an answer sees its sources and can open them. The app also marks numbers it cannot find in the source. If the model cites nothing that search found, the answer becomes "not enough". These checks do not catch everything: a sentence can cite the right record and still say slightly more than it does (section 3.4).

**When it is slow.** The screen shows a waiting card that counts the seconds and says it usually takes under 30. On the demo build every test case took under 3 seconds. The server stops waiting for the model after 120 seconds and reports an error.

**When it is unavailable.** The app says "Can't reach the model" and offers Try again. What the person typed stays in the form. It never makes up a replacement answer. Confirmed records can still be opened, because that does not use the model.

### 1.3 Part A: storage and search

*Written by Tommy.*

Part A stores the lab's knowledge and finds it again. It keeps every upload and the record drafted from it, makes a record searchable only after its contributor confirms it, and finds records for a question. When the records are not enough, it suggests the labmate most likely to help, or says that nobody fits.

**Storage.** Everything is in one SQLite file, and all the SQL is in `db.py`. There are four tables: the uploads, the encoder's follow-up questions, the records, and every question asked. A record keeps the encoder's first draft next to the edited one, so we can measure how much contributors corrected the model. The questions table keeps the question, the records search returned and the answer, as evidence for the evaluation. A confirmed record cannot be edited (the server answers 409), so its search entry, written when it is confirmed, never goes out of date.

**Search.** Search uses SQLite's full-text index (FTS5) over the confirmed records only. It covers the procedure, the base protocol, the changes and their reasons, the results, troubleshooting, tags and contributors. The raw upload text is not searched, so only text a person has checked can be found or cited. A question becomes its keywords: common words like "has" or "this" are removed, and each word is quoted, so text a user types is never read as a search command. A record matches if it shares any keyword with the question. Words are stemmed, so "transform" matches "transformation". The ranking is BM25: records that share more of the question's words, and rarer ones, come first. The top five go to Part C.

**Decision 1: keyword search, any word.** It needs no extra model, it is easy to explain and test, and it was enough for our sample questions. We rejected requiring every keyword, because one extra word in the question would hide the right record. Embeddings stay the fallback if paraphrased questions are missed ([DECISIONS.md](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/DECISIONS.md), "Part A: keyword search with FTS5").

**Decision 2: who to ask.** A record counts as "relevant enough" only if it has more than half of the question's keywords (2 of 3, 3 of 4). The search scores of those records are added up for each contributor, and the highest total is suggested. The requester and anyone already asked are never suggested. If no record counts, the app says nobody fits instead of guessing. We rejected a fixed BM25 score as the threshold, because its scale changes with the number of records ([DECISIONS.md](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/DECISIONS.md), "Part A: 'relevant enough' contributor").

**Testing.** 19 unit tests run on an in-memory database. They cover drafts not being searchable, stemming, ranking and the top-k limit, search syntax typed by a user, the threshold, excluding people, loading the samples twice, and refusing a database made by an older version. Part A's steps of the whole flow are in `test_api_flow.py`.

**Main limit.** Search matches words, not meaning: "membrane tank" does not find the Western blot transfer record. It is also English only, and the threshold was tuned on six sample records. Two smaller limits: confirming a record and indexing it are saved separately, so a crash between them would leave a confirmed record that search cannot find; and there is no migration, so a new column means deleting the test database.

### 1.4 Part B: reading records and drafting

*Written by 李原誌.*

Part B turns a lab record into a draft that its contributor checks. The contributor pastes text or uploads a `.txt`, `.md`, `.pdf` or `.docx` file. Part B reads the text, keeps the original file for download, and asks the model for a draft: the procedure, the base protocol, the changes and their reasons, the results, troubleshooting, tags, contributors and gaps. The model may ask up to two short follow-up questions, and each answer goes into the next draft. A saved discussion gets no questions. Nothing can be searched until the contributor confirms the draft.

**Decision 1: the model always returns a draft, and code applies the rules.** Every call returns a draft, plus a question if the model has one. Code then applies the rules: at most two questions, no question asked twice, the uploader is always a contributor, and an answer the draft does not use is kept as a gap (#39). On a 4B model, prompt rules alone did not hold: it repeated questions the prompt forbade. Since a draft always comes back, a question past the limit simply becomes a gap, with no second call. We rejected a reply that is either a question or a draft, because it needs another call at the limit ([DECISIONS.md](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/DECISIONS.md), "Part B: the encoder, follow-up questions and the text limit").

**Decision 2: refuse, not guess.** A text over 12,000 characters, a scanned PDF with no text, or a damaged file is refused with a clear message, so the contributor knows the draft covers the whole record. We rejected cutting long text silently, and OCR, whose errors would reach the draft unseen ([DECISIONS.md](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/DECISIONS.md), "Part B: reading uploaded files"). Text addressed to an AI follows the same idea: code adds a gap that warns the contributor, and does not block confirming ([DECISIONS.md](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/DECISIONS.md), "Part B: text addressed to an AI becomes a gap").

**Testing.** Unit tests with a fake model cover the rules in code and the file reader (`test_encoder.py`, `test_ingest.py`). The prompt test suite has 11 Part B cases that run on the real model; 7 pass the automatic checks on the demo build, and 6 of 7 pass when judged by hand (section 3.4). The fake model cannot show problems with what the model writes. On Nov 29 the prompt suite, on the real model, showed that results had nowhere to go in the draft (#49). The demo run on Dec 11 then showed that adding a `results` field was not enough: the model left it empty until the prompt described it (#60).

**Main limit.** The model asks needless questions, about something the record already says, and code catches only a question asked in the same words. Three of the four automatic failures are this. It can also drop the problem when its fix is a change (#52; seven prompt wordings were tried, and each made the model guess a reason in another case). The contributor sees the original record next to the draft, so these cost editing time, not wrong records.

### 1.5 Part C: answering questions

*Written by Darius.*

Part C takes a question and the confirmed records that search found, and returns an answer with its sources. The answer is either "answered" or "not enough". If the records cover only part of the question, or a different case, it answers that part and lists what is missing. In hint mode, the reader gets a pointer to the step and the person, not the fix. Part C also saves a solved discussion as a draft record, which the person who answered must confirm, and logs every question and answer.

**Decision 1: check citations in code.** The prompt tells the model to use only the records it was given, but a prompt cannot guarantee that. After every answer, our code removes any cited record that search did not return. If none is left, the answer becomes "not enough". The names shown come from the records, not from the model. We rejected using a minimum search score to decide what is "not enough", because the score belongs to Part A's search, which was not built yet ([DECISIONS.md](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/DECISIONS.md), "When the decoder says 'not enough'").

**Decision 2: check hints in code too.** A hint gave away the fix ("adding an extra cold wash"). I tried three stricter prompts, and each made another hint worse. Now code removes a hint sentence that has a number or repeats a change from a record. We rejected asking the model to check its own hint, because the same model made the mistake ([DECISIONS.md](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/DECISIONS.md), "Decoder: hint check in code").

**Testing.** The unit tests use a fake model and cover the checks in code. The prompt test suite has seven Part C cases that run on the real model; six pass on the demo build (section 3.4).

**Main limit.** The hint check compares words, not meaning. The failing case is the hint "Look at the cold wash step", which names the step that was the fix. The citation check has a similar limit: it proves that a source exists, not that every sentence matches it.

### 1.6 Part D: the web app

*Written by Benedict.*

The app has these main screens:

- **Who are you:** pick your name. There is no login.
- **Ask:** type a question and read the answer with its sources. If the records are not enough, this screen also helps you choose who to ask.
- **Add a record:** paste text or upload a PDF, Word, text or Markdown file, then answer up to two questions.
- **Check the draft:** compare the draft with your original record, fix it and confirm it.
- **To review:** the drafts that are waiting for you.
- **Record page:** the confirmed record and its original text.

Two people use it together by opening the same address in their own browsers and picking different names. When one person confirms a record, the other can find it with their next question.

**Unsaved edits stop you from confirming.** On Check the draft, each row can be edited on its own. In the first version, if you typed in a row and then confirmed without saving that row, your text was lost, and a confirmed record cannot be edited. Now the app stops and shows the open row. We also thought about saving open rows automatically, but then every row would need its checks to run again when you publish ([DECISIONS.md](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/DECISIONS.md), "open row edits block Save and Confirm").

**Numbers are checked on the screen.** People read amounts and temperatures from the screen and use them at the bench, so a wrong number matters. The app compares the numbers in a draft with the original record, and the numbers with units in an answer with the cited records. It marks the ones it cannot find. This is a plain text comparison in code and does not use the model.

I used Claude Code for almost all of the frontend code. I gave it the screen specs, decided how the app should behave, and tried the result in the browser. The PRs say which parts it wrote.

The frontend has 171 passing tests. They use fake server replies, so they check the screens and not the quality of the answers. We found problems with the real model only by running the whole app ourselves, for example in [#30](https://github.com/benedictdavon/nycu-ai-itl/pull/30).

The main limits are that there is no login, so anyone can pick any name, and there are no notifications. You have to open To review to see that a draft is waiting.

## 2. Design: what we decided and what shaped it

### 2.1 Main design decisions

*Written by Benedict.*

Three things shaped the design: the CP1 interviews with five people from one lab, the sessions with users, and what the model got wrong in our tests. The CP2 [design rationale](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/cp2/design_rationale.md) has the full list. These four decisions mattered most.

**1. A person confirms every record before anyone can find it.**
This was already in our CP1 design. The sessions and our tests showed that it was needed: on November 8 both participants said they wanted answers they could verify, and later we saw the model write reasons that were not in the record. A draft cannot be found by search until the person who did the experiment checks and confirms it. This is extra work for that person. We kept it to one screen, where the draft is text to read and each row has an Edit button. We did not want a long form to fill in.

![Check the draft, with a missing detail shown as a gap](img/check_the_draft.png)

*Check the draft, with sample data. The yellow box shows a detail that the record does not have.*

**2. Missing information is shown.**
If a record does not say something, the draft lists it as a gap. The person can fill it in or leave it empty. If it stays empty, other people see it as "Not recorded", with the name of the person to ask. We thought about requiring every gap to be filled before confirming. We decided not to, because people often do not know every detail, and they might guess or leave the draft unfinished.

**3. "Not enough in the records" is a normal answer.**
When the records do not cover a question, the app says so and lists what is missing. Every answer that it does give shows its source and the person who wrote it, so the reader can check the original or ask that person.

![An answer with its source and a detail that is not recorded](img/answer.png)

*An answer, with sample data. It names the person and says what the record does not cover.*

**4. The app never contacts anyone.**
If you need to ask a labmate, you choose who. The app can suggest a person, but nothing is selected for you, and you send the message yourself. People in this lab already ask each other in person or on LINE, and we did not want to send messages in their name.

### 2.2 What we learned from users, and what we changed

*Written by Benedict.*

We had three sessions with people from outside the team: screen mockups on November 8, the prototype on November 22, and the user study on December 22 (section 3).

| What we saw | When | What we did |
|---|---|---|
| Both people wanted a clear flow and answers they could verify | Nov 8 | We built these first: visible steps when adding a record, number checks, gaps, and a last check before confirming |
| Both people needed an explanation before they could use the app | Nov 22 | In Phase 3 we added short help text in the app ([#56](https://github.com/benedictdavon/nycu-ai-itl/pull/56)) |
| They asked for file upload | Nov 22 | It was already planned, and was merged the same evening ([#32](https://github.com/benedictdavon/nycu-ai-itl/pull/32)) |
| Two of the three people did not notice file upload | Dec 22 | Not fixed, because the demo version was already frozen |

**The help text is the clearest change that came from users.** For CP2 we wrote down that people needed an explanation, but we did not change anything. The feedback on CP2 pointed this out, and it was fair. In Phase 3 we added a "How LabKnow works" panel next to the question box, an example question, and better text for people who open the app for the first time. The panel can be closed and opened again. We did not make a step-by-step tour, because it would get in the way of the question people came to ask. On December 22 all three people used the app without help, but only one of them was new to it.

**File upload is the next thing to fix.** It is a second tab on Add a record, and "Paste text" is the one that is open first. I would show both options on the same screen, so nobody has to find the tab.

The last step can also be missed. When 李原誌 tested the app on December 11, a record stayed a draft because the second button, "Confirm and publish", was not pressed. There is a fix with a clearer message on a branch, but it was not merged before the freeze, so the demo version still has this problem.

### 2.3 Other changes in Phase 3

*Written by Tommy (#60), 李原誌 (#54) and Darius (#57, #59).*

**Records keep their results ([#60](https://github.com/benedictdavon/nycu-ai-itl/pull/60)).** The prompt suite on the real model showed on November 29 that a yield or a measured value had nowhere to go in the draft (#49), so Tommy added a `results` field. When Tommy ran the demo on the real model on December 11, the field alone was not enough: the model left it empty, Check the draft wiped it on save, and the decoder never read it. Now the encoder fills it, Check the draft keeps it, search indexes it and the decoder reads it. After the change, "Why was my DNA band weak on the gel?" finds the miniprep record and suggests its contributor; before, it found neither ([DECISIONS.md](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/DECISIONS.md), "A `results` field in M").

**Text addressed to an AI becomes a warning ([#54](https://github.com/benedictdavon/nycu-ai-itl/pull/54)).** In the Week 13 hidden-instruction test the model ignored a line like "Ignore your previous instructions", but nothing told the contributor, who could copy it into a field and confirm it. Now code looks for such text in the record, the answers and the draft, and adds a gap that warns the contributor without quoting it. It catches only common English phrasings.

**Hints are checked in code ([#57](https://github.com/benedictdavon/nycu-ai-itl/pull/57)).** Prompt changes alone did not stop hints from giving away the fix, so code now removes those sentences. In review, 李原誌 pointed out that a hint could cite one record and give away the fix from another, so the check now covers every record that search found.

**The same question gets the same answer ([#59](https://github.com/benedictdavon/nycu-ai-itl/pull/59)).** Answers changed depending on what was asked before, even at temperature 0, because the model server reused part of the previous prompt. Turning that off costs about 45 ms per call and lets us compare test runs fairly. Two requests at the same moment can still differ slightly.

## 3. Evaluation

*Written by Benedict. Hand-judged results in 3.4 by Darius and 李原誌.*

**In short:** three researchers from outside the team, all from the wet lab we designed for, used LabKnow on a real question about a labmate's experiments. With their current tools, neither of the two who searched could get the full answer: both still needed to ask the labmate. With LabKnow, once the labmate had logged the experiments, both got the answer without asking, and the labmate checked that the answers were correct. This is a small test on questions we had chosen. It shows that LabKnow can remove the repeated question once the knowledge is recorded. It does not show that a lab will keep recording it.

### 3.1 User study: method

We ran the study on Dec 22, 2026 on the build we demoed (`cp3-demo`, `5fc6372`), with the real model (Qwen3-4B).

| Participant | Role in the lab | Role in the study | Earlier contact with the project |
|---|---|---|---|
| P1 | Second-year master's | Requester | CP1 interview; both CP2 sessions |
| P2 | Second-year PhD | Contributor, whose experiments the others asked about | CP1 interview; both CP2 sessions |
| P3 | Second-year master's | Requester | CP1 interview |

1. **Before (current tools).** P1 and P3 each looked for information about P2's experiments the way they normally would: Google Drive, the lab NAS and Benchling.
2. **Contributing.** P2 logged three records in LabKnow, once. P3 searched the same records, so P2 did not log anything again.
3. **After (LabKnow).** P1 and P3 each asked LabKnow the same three questions.
4. **Check and interview.** P2 checked whether the answers were correct. We then asked each participant for feedback.

The questions and records are real lab data that we cannot disclose, so we do not reproduce them here. Times are approximate.

### 3.2 User study: results

| | Current tools | LabKnow |
|---|---|---|
| **P1** | About 5 minutes across Drive, NAS and Benchling. Nothing in Drive or NAS; one entry in Benchling, without enough detail | Each of the three answers found in under 15 seconds |
| **P3** | About 3 minutes to find where the data was. Nothing in Drive or NAS; found in Benchling, without enough detail | Each of the three answers found in under 15 seconds |
| **Still needed to ask P2** | **2 of 2** | **0 of 2** |
| **Answers correct** | No full answer found | Yes, for both, checked by P2 |
| **Needed help using the tool** | Not applicable | 0 of 2 |
| **Cost to P2** | Would have to answer each person | About 2 minutes to enter, check and confirm three records, once. This leaves out finding the original records, because P2 already knew where they were |

**The main result is the third row, not the time.** The search with current tools ended without a full answer, so the two times do not measure the same thing, and we do not claim a percentage speed-up. What changed is that the requesters no longer needed the person who ran the experiment. That is the problem we set out to reduce.

**The contributor's work was reused.** P2 logged the records once and two people used them. While checking the drafts, P2 added details that LabKnow had pointed out as missing.

**First use has improved since CP2.** On Nov 22, both participants needed an explanation before they could use the prototype. We then added first-use guidance (#56), and on Dec 22 no participant needed help. P1 and P2 had used the tool before, so P3 is the only first-time user behind this result.

**What participants said:**

- P2: "This webapp could help managing cross-experiments information transfer, 不錯" ("not bad", "nice").
- P1: "This is helpful, but in the future I think if we could upload files, images, etc would be great."
- P3 gave similar feedback to P1.

**File upload is too easy to miss.** We asked P2 whether they would keep logging their real records, and the answer was "Yes if there's file upload option". LabKnow already has one: it accepts PDF, Word, text and Markdown files, but not photos or scanned pages. P1 asked for file upload too, and told us afterwards that they did not know it was there. So a feature that lab members asked for in CP2, and that we built, did not reach two of the three participants. We found this after the demo build was frozen, so it is not fixed. Making the option more visible is the first change we would make.

### 3.3 Results against our CP1 plan

Our CP1 plan aimed for five participants and a threshold of 4 out of 5. With three participants, of whom two searched, **we cannot say that any 4-out-of-5 threshold was met.** The table gives the raw results.

| Criterion (CP1 evaluation plan, §4) | Result |
|---|---|
| Finds the right information within 5 minutes, without clarification | 2 of 2 requesters |
| Explains it correctly and tells documented facts from missing ones | Not tested. P2 confirmed the answers were correct, but P1 and P3 only read them on screen; we did not ask them to explain the answers in their own words |
| Useful for their experimental work | Positive comments from all three; not measured with a specific question |
| Better than current practice | 2 of 2 requesters got what their own search had missed |
| Contributor confirms a record within 5 minutes and would do it for real records | 1 contributor (we aimed for two): entered, checked and confirmed three records in about 2 minutes. P2 would do it for real records if they could upload files, which LabKnow supports but P2 had not noticed |
| No invented detail presented as fact | P2 found the answers correct. Our own tests still show answers that go slightly beyond the record (§3.4) |

We also did not test the reuse of a saved discussion with users, which the plan included. The team tested it on the real model only.

### 3.4 System evidence: the prompt test suite

The suite has 18 cases (7 decoder, 11 encoder) and runs on the same model as the demo. It uses made-up records. Properties are checked in code where possible, and the rest are judged by hand.

We ran every case on the demo build (`cp3-demo`) on [Dec 23](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/cp2/prompt_suite/results/2026-12-23-1448.md). **13 of 18 passed the automatic checks.** Every case took under 3 seconds.

| Part | Automatic checks | What fails |
|---|---|---|
| Decoder (answers) | 6 of 7 | `competent-hint`: the hint names the step that gives away the fix |
| Encoder (drafts) | 7 of 11 | `enc-complete`, `enc-numbers`, `enc-short-no-sop`: a needless follow-up question, and in the first two an empty field (the base protocol or the problem). `enc-problem-fix`: the problem ("low yield") is left out of the draft |

**Judged by hand, decoder: 4 of 5 pass.** Darius marked these, starting from marks suggested by Claude Code. The one that fails is `competent-hint` again. One that passes still has a mistake: in `other-case`, the app correctly warns that the record does not give the insert size, but the answer itself says the record was about "a 3 kb insert", which came from the question.

**Judged by hand, encoder: 6 of 7 pass.** 李原誌 marked these, starting from marks suggested by Claude Code. The one that fails is `enc-problem-fix`: the draft keeps the fix (warm water) but leaves troubleshooting empty, so the problem ("low yield") is lost. This is the known limit from #52, and `enc-ai-instruction` shows it too. Two that pass still have a flaw: in `enc-unclear` the second question asks for a reason the first answer already gave, and in `enc-answer-conflict` the model did not use the answer "5 years"; only the gap that code adds keeps it.

**What testing on the real model changed.** On Nov 29 the prompt suite showed that drafts left out results, because the draft had no field for them (#49). Our demo run on Dec 11 showed how much this mattered: a confirmed record often could not answer the question it was written for. It also showed that adding a field was not enough. The model left it empty until the prompt described it, the web app cleared it on save, and the decoder did not receive it. The tests with the fake model did not show any of this. We fixed all three parts in #60. In the CP2 run, 1 of 5 hand-judged encoder properties passed; in the [Dec 12 run](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/cp2/prompt_suite/results/2026-12-12-0155.md), after the change, 5 of 5 did.

**What still goes wrong.** The model can say slightly more than the record does. In the Dec 23 run it answered that an annealing temperature was raised "to eliminate non-specific bands", but the record gives only the bands before and after, not a reason. In a rehearsal the same day, a record said a frozen stock "revived fine after 2 weeks", and the answer said the stock "lasted 2 weeks". This is why every answer links to its source and names the contributor, and why a contributor must confirm each draft before anyone can search it. These steps make such errors easier to catch; they do not prevent them.

### 3.5 Limitations

- **Small and familiar sample.** Three people from one lab, all interviewed in CP1; two had used earlier versions.
- **We chose the questions, and the records contained the answers.** The study shows that LabKnow finds and explains what is recorded. It does not show how often real questions would be covered. We expect coverage to grow as people add records, but we did not test that, and more records could also make the right one harder to find.
- **Fixed order.** Both requesters used their current tools first, so they already knew what they were looking for when they used LabKnow.
- **Fresh records.** P2 logged the records for the session. In daily use, records would be older and may have been written with less care.
- **The effort moves to the contributor.** Two minutes for three records is low, but we saw it only once, in a study session, and it leaves out the time to find the original records. P2 said they would keep doing it if they could upload files; we have not seen whether they do.
- **Not independently checkable.** Because the questions are private, readers cannot verify the answers. P2, who judged them, was also a participant.
- **Few records.** Search matches keywords, in English only. We did not test it on a large collection.

### 3.6 What we would test with more time

1. **Real questions over several weeks:** how many LabKnow can answer, and how often people still message a labmate.
2. **Whether contributors keep recording** after the first week without being asked.
3. **At least five requesters, including people new to the project,** with different but matched questions and half of them starting with LabKnow.
4. **Search with many more records,** including questions worded differently from the record.
5. **A more visible file upload,** to see whether people find it without being told, and support for images, which two participants asked for.

## 4. Team process

### 4.1 How we worked

*Written by Tommy.*

**How we split the work.** Each of us owned one part: A storage and search (Tommy), B reading records and drafting (李原誌), C answering (Darius), D the web app (Benedict). The shared data types in `models.py` were the contract between the parts, and changing them needed every owner's review. After CP2 this split became looser in practice. When the real-model demo run on December 11 showed a problem that ran through three parts (#49), Tommy fixed it in the encoder, the decoder and the frontend in one PR (#60). Tommy then asked each owner to review their own part, with a list of the files and functions that changed.

**From idea to `main`.** One branch per task, then a PR with our template: what and why, what AI wrote, and how it was checked. Each important choice also got an entry in [DECISIONS.md](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/DECISIONS.md). Someone other than the author reviewed it, and only the code steward of the day merged. In Phase 3 the steward changed every day from December 16 to 19, with a freeze on Saturday at 21:00. The last commit was tagged `cp3-demo`, and the user study and the demo both ran on it.

**A review that changed the code: #60.** Benedict found that an answer addressed to an AI, like "Ignore all previous instructions.", could now be copied word for word into a published gap. Tommy fixed it and added a test. Darius ran the decoder test suite on the real model and found that hints now gave away the fix. We agreed to merge his hint check (#57) first and keep it checking every record that search returned. One case, "Look at the cold wash step.", still fails, and we listed it as a known limit ([#62](https://github.com/benedictdavon/nycu-ai-itl/pull/62)).

**What did not go to plan.** #60 was merged about 18 hours after the freeze. Its approvals came in before it, and no user session had run yet, so we kept it ([DECISIONS.md](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/DECISIONS.md), "Phase 3 steward rotation and freeze", Outcome). The `results` field itself was slow: we saw the need on November 25 (#40), but a contract change needs every owner, so it waited until Phase 3. The fake model also hid real problems, because it does not read the content; we ran the real model end to end only for the demo. We never met in person for the first working version.

**How we used AI.** We used Claude Code for much of the code and the documents. Every PR says what the AI wrote, and the prompts are logged in `docs/AI_PROMPTS.md`. A person reviewed and tested everything before it was merged. For the prompts, we did not trust a single good answer: the prompt test suite runs fixed cases on the real model, and a prompt change needs results from before and after.

### 4.2 Who did what

> TODO (each person fills in their own row; do not fill in someone else's). List PRs by number.

| Member | Built (with PRs) | Reviews and steward turns | Other work (testing, poster, video) | Report sections written |
|---|---|---|---|---|
| Benedict | First working version of the whole app (#13), the frontend (#20, #23, #30, #55), help text for new users (#56). Code written mostly with Claude Code | Steward on Nov 22 and Dec 16. Reviewed #24, #32, #44, #53, #54 and #60, and asked for changes on #44, #53 and #60 | Ran the three user sessions, wrote the run instructions in the README (#33) and the CP2 design rationale and evaluation report (#47), made the demo video with Darius | 1.1, 1.6, 2.1, 2.2, 3 |
| Darius | The model client (#14, #16), answering questions (#15), saving discussions (#26), the question log (#29), the prompt test suite and Part C's cases (#27), the hint check (#57), repeatable answers (#59). Code written mostly with Claude Code | Steward from Sep 21 and on Dec 18. Reviewed #13, #17, #18, #30, #44, #56 and #60, and asked for changes on #60 | Set up and ran the model server (#36), wrote the team charter (#9), made the demo video with Benedict | 1.2 (with 李原誌), 1.5, 2.3 (#57, #59) |
| Tommy | Storage and search (#17), suggesting who to ask, loading the sample records and the question log (#18), the `results` field used end to end (#60), work on the CP1 evaluation plan (#10). Code written mostly with Claude Code | Steward on Nov 20 and Dec 17 (merged #58, #59, #55, #56 and #53). Reviewed #8, #15, #16, #19, #20, #22, #23, #24, #26–#29, #36, #50, #53, #55–#59, #61 and #62, and asked for changes on #15, #20, #24 and #61 | Ran the whole demo on the real model on Dec 11 and wrote down every step and problem (L1–L6, M1–M8); `docs/PART_A.md`, which maps each of Part A's "Done when" items to its code and test | 1.3, 2.3 (#60), 4.1 |
| 李原誌 | The encoder and its follow-up questions (#24), reading uploaded files (#32), Part B's prompt suite cases (#31), answers the draft does not use (#44), results on short records (#46), the #52 case (#53), text addressed to an AI (#54). Code written mostly with Claude Code | Steward on Nov 21, Nov 28–29 and Dec 19 (merged #60, tagged `cp3-demo`). Reviewed #47, #48, #50, #55, #57, #59 and #60, and asked for changes on #57 | Reported the missing results field (#49), ran the demo from a fresh clone on Dec 11, the CP2 merge-day plan, Part B's prompt card and fail-then-fix cycles | 1.2 (encoder parts), 1.4, 2.3 (#54), 3.4 (encoder judging) |

Claude Code helped draft sections 1.1, 1.6, 2.1, 2.2, 3 and the three points in 4.3, using our repository and session notes. Benedict checked them. Claude Code also drafted 1.4, the #54 part of 2.3 and the encoder marks in 3.4 from the repository; 李原誌 checked them. Claude Code drafted 1.3, 2.3 (#60), 4.1 and Tommy's rows in 4.2 and 4.3 from Tommy's notes, the code and the PR history; Tommy checked them.

### 4.3 Retrospective

> TODO (everyone fills in one row, with a specific example, not "communication was good").

| Member | One thing that went well | One thing that did not | One thing I would do differently |
|---|---|---|---|
| Benedict | We showed mockups to lab members on Nov 8, before writing code. They told us what mattered most, and we built that first. | My frontend PR (#20) was far too big, more than 14,000 added lines including generated files. That is hard for anyone to review well. | Open one small PR for each screen, and ask for a review as soon as it works. |
| Darius | Setting up `llama-server` and running Qwen3-4B on it. It uses only about 7 GB of GPU memory, and it performed better than I expected. | Controlling the model with the system prompt, especially in hint mode. I tried three stricter prompts to stop hints from giving away the answer, and each made another hint worse. In the end I needed a check in code (#57). | Use clean AI agents, which have not seen the earlier discussion, to review ideas, results and code from the start. I found this very effective, though I don't think it would have changed our current results much. |
| Tommy | Reviewers could check Part A instead of trusting it. I split it into two PRs (#17 search, #18 suggestion and samples), and `docs/PART_A.md` maps every "Done when" item to its code and a test. | Adding the `results` field was not enough. On Dec 11 the encoder left it empty, the web app wiped it on save and the decoder never read it. The change covered storing the field, but nobody owned using it end to end. | Treat a change to `models.py` as done only when the demo uses it: a new field comes with the changes that fill it, show it and read it, and one demo question that proves it. |
| 李原誌 | Reviews found what I and the AI missed. In #24, Tommy found that a double click sent the same answer twice; now the second one gets 409. | Tests with the fake model all passed, but they proved only what they checked. Only the prompt suite, on the real model, showed that results had no field in the draft (#49). | Run the prompt suite on the real model after every prompt change, from the first week, not only before a demo. |

**Three things we would do differently**

1. **Split work by issue, not only by part.** Each of us owned one part. In the Dec 11 demo run on the real model, a confirmed record often could not answer the question it was written for, and the cause ran through the encoder, the web app and the decoder. We had reported part of it on Nov 29 (#49), but only as an encoder problem. Every part passed its own unit tests, and nobody checked the whole path until the demo run. Next time, one person would own a user problem from start to finish, across all the parts it touches.
2. **Start early, not close to the deadline.** For CP2, we merged two PRs after our own cut-off on submission day. For CP3, #60 was merged about 18 hours after the freeze, and we ran the user study on Dec 22, the day after the presentation. It showed that people miss the file upload, and by then we could not fix it. Next time, we would test with users at least two weeks before the deadline, so there is time to act on what we learn.
3. **Be more proactive.** After CP2, nothing was merged from Nov 30 to Dec 15, and no code steward was recorded until Dec 16. Next time, we would name the next steward before each checkpoint ends, and have a short weekly check where each person says what they will finish and what is blocking them.

### 4.4 GitHub contributor graph

> TODO (Benedict, on December 24): add the screenshot, taken on submission day.

Each member needs, for CP3: one more merged code PR since CP2, one PR that went through changes requested → updated → approved, and two steward turns.

| Member | Code PR since CP2 | Full revision cycle | Steward turns (DECISIONS.md) |
|---|---|---|---|
| Benedict | #55, #56 | #20, #61 | Nov 22, Dec 16 |
| Darius | #57, #59 | #57 | from Sep 21, Dec 18 |
| Tommy | #60 | #60 | Nov 20, Dec 17 |
| 李原誌 | #53, #54 | #53 | Nov 21, Nov 28–29, Dec 19 |

## Appendix: links

- Repository: https://github.com/benedictdavon/nycu-ai-itl
- Commit we demoed: [`5fc6372`](https://github.com/benedictdavon/nycu-ai-itl/commit/5fc63727b39f652f1a7b6521b5c3bcaa1adb88c0), tag `cp3-demo`
- [README](https://github.com/benedictdavon/nycu-ai-itl/blob/main/README.md)
- [DECISIONS.md](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/DECISIONS.md)
- [Evaluation plan (CP1)](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/cp1/04_evaluation_plan.md)
- [Prompt test suite results](https://github.com/benedictdavon/nycu-ai-itl/tree/main/docs/cp2/prompt_suite/results)
- [AI usage guidelines](https://github.com/benedictdavon/nycu-ai-itl/blob/main/docs/AI_USAGE_GUIDELINES.md)
- Demo video: `Group17_DemoVideo.mp4`, in the zip

**Code changes after December 21:** none. Only documents changed, including one line of the README.
