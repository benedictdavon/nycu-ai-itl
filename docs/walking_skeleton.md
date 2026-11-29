# Walking Skeleton: Team Worksheet

**How we did it.** We did this over LINE and GitHub on Nov 28–29 instead of a live session, because we could not find a time before the CP2 deadline when all four of us were free. Everyone wrote their answers on their own, and Benedict put them together here. We did Parts 1, 2 and 5, and did not build a new slice (Parts 3 and 4).

**Route:** 2. The prototype already ran end to end (scaffold #13, then Parts A–D), so we traced the path.

---

## Part 1 | Say what the tool does in one sentence

Each person wrote their sentence before reading the others'.

> Our tool helps **[who]** to **[do what]** by **[how, in plain words]**.

| | Sentence |
|---|---|
| Benedict | Our tool helps researchers in a wet lab to easily pass and retrieve knowledge from each other and file storage by utilizing an LLM. |
| Darius | Our tool helps members of a shared wet lab find out what labmates already learned, by having a local model turn their records into checked, structured notes and answer questions only from confirmed records, naming who to ask when the records aren't enough. |
| Tommy | Our tool helps lab members find the right person to ask by using AI to analyze lab records and their questions and match the two. |
| 李原誌 | Our tool helps researchers in a shared wet lab to find how a labmate actually did an experiment, and why, by turning their records into confirmed, searchable summaries and answering questions with citations to those records. |
| **Agreed sentence** | Our tool helps members of a shared wet lab find out what labmates already learned, by having a local model turn their records into confirmed, searchable notes and answer questions only from those records, citing them and naming who to ask when the records aren't enough. |

**Did all four sentences match?** Mostly. All four have a wet lab, lab records and a model.

**The difference we had to settle:**

> Tommy's sentence focuses on finding the right person to ask (his part, Part A), and Benedict's is the most general. Darius's and 李原誌's also say that only confirmed records are used and that answers cite them. We kept this in the agreed sentence because the interaction design (03) and the safety criterion in the evaluation plan (04) depend on it.

---

## Part 2 | Draw the path and split the work

**1. The path.**

```
[Contributor pastes or uploads a record]
  -> [Encoder: the model drafts M, asks at most two follow-up questions]
  -> [Contributor reviews, fills gaps, confirms; the record becomes searchable]
  -> [Requester asks; search returns confirmed records]
  -> [Decoder: an answer that cites records and names contributors, or "not enough" and a person to ask]
```

**2. Where we are.** Route 2: the main task runs from start to finish on one machine, with the team's model server.

**Trace.** Each part explained by someone who did not write it:

| Part | Written by | Explained by | Explanation |
|---|---|---|---|
| A: search and contributor suggestion | Tommy | Benedict | Part A uses SQLite FTS5 to index records only after contributor confirmation, with Porter stemming to match different grammatical forms of a word. When a requester submits a question, stopwords are removed, the remaining keywords are combined using OR, and the five highest-ranked records based on BM25 are passed to the decoder. If the available information is insufficient, Part A recommends the contributor with the highest accumulated score from records matching more than half of the query keywords, excluding the requester and previously consulted contributors. |
| B: ingest and encoder | 李原誌 | Tommy | When a contributor uploads a record (records over 12,000 characters are rejected so they fit the model's 8k context), the encoder sends it to the local LLM with the prompt in `encoder/prompts/system.md`. The model replies with a draft M and, if something is missing, one follow-up question. The rules are enforced in code, not just in the prompt: after two questions, or for a saved discussion, any extra question goes into the draft's gaps instead of being asked, and a repeated question is dropped. The code also puts the uploader first in the contributor list and keeps the upload's tags before the contributor reviews the draft. |
| C: decoder | Darius | 李原誌 | `/api/ask` first searches the confirmed records (top 5). If nothing matches, the decoder says "not enough" without calling the model; otherwise it sends the question and the records to the model, which answers in JSON with the IDs of the records it used. Then `check_citations` runs in code: cited IDs that search did not return are dropped, the contributors are recomputed from the cited records, and an answer with no valid citation left becomes "insufficient". Every question and answer is logged in the `asks` table for the evaluation. |
| D: frontend | Benedict | Darius | The frontend is a React app that the backend serves from the same process once it's built, and every screen talks to the backend through one small API client. There's no login: you pick your name from the member list, and the browser remembers it, which decides your "To review" inbox and who is asking. A number check flags any number with a unit that isn't in the source, the original record on the review screen or the cited records under an answer, so invented values stand out before anyone confirms or trusts them. |

**Boxes only their author could explain:**

> None. Every part was explained by someone who did not write it.

**Our next thin slice:** none. We traced the path but did not choose or build a new slice (see Parts 3 and 4).

**Things we left out on purpose:**

> - Conversation-style follow-up questions for contributors (#41)
> - The encoder's needless questions on short records, and results listed as SOP changes (#40)
> - Reading scanned PDFs and photos (OCR); these show "No text found"
> - Questions in Chinese (search is English only)
> - Text files that are not UTF-8 (for example Big5 from Windows Notepad)
> - The local fallback model on the demo laptop, which is not tested yet

---

## Part 3 | Build, then connect

Skipped. We did not meet, so there was no shared build step, and we did not build a new slice.

**Where it first ran end to end:** the scaffold (#13, merged Nov 19) ran the thin path with stubs and the fake model. The full path first ran on the real model (Qwen3-4B) on Nov 22, and that run led to the fixes in #30.

**What is still faked or stubbed:** nothing. Every box on the path is built and runs on the real model.

---

## Part 4 | The pull request

Skipped, because there was no session PR for the steward to review on screen. This worksheet was added in its own PR.

**Line added to `DECISIONS.md`:** "2026-11-29 — Walking skeleton done in writing, without a new slice" (in the same PR).

---

## Part 5 | Team check

Everyone answered on their own.

**1. What worked well in how we worked together?**

- Benedict: Collaborating over LINE, with me as the "leader" organizing the work, went pretty well: everyone did their part, and it works.
- Darius: Each part had one owner with a clear "done when" checklist and a shared data contract, so we could build in parallel and it still fit together, and reviews were real (requested changes, issues with screenshots).
- Tommy: We built the product with almost no meetings: each person owned one part, the shared contract (`models.py`) and the API doc fixed how the parts fit, so the parts could just be put together, and GitHub pull requests and reviews were where we talked.
- 李原誌: Splitting the code into Parts A–D with one owner each, with `models.py` as a shared contract, let us build in parallel with few conflicts, and the prompt suite gave us real before/after evidence.

**2. What was hard or awkward?**

- Benedict: We noticed the CP2 deadline late, and the work bunched up into the last few days; if I didn't bring up a task or a deadline, often nobody did.
- Darius: Lots of PRs landed on the same days, so merges had to go in order and parallel branches clashed in shared files, and since most code was AI-written, being able to explain it took extra effort in reviews.
- Tommy: Branches often fell behind `main` while waiting for review, so we had to merge `main` back in many times before a PR could go in.
- 李原誌: From Nov 23 to Nov 28 we had no code steward, so authors merged their own PRs (#36–#43), and many reviews landed in the last two days.

**3. Who had the least chance to contribute, and what would help?**

- Benedict: By reviews, 李原誌 had the least chance to take part outside his own part. That is partly on all of us: we only started building CP2 about four days before our own merge day (first code PR #13 on Nov 19), so there was little room for anyone busy with other courses that week. What would help: a shared task list with deadlines from the start of each phase, smaller PRs that fit into short blocks of time, and not relying on one person to remind everyone.
- Darius: Tommy. Part A was small and finished early, so he wrote the fewest PRs (5) but did the most reviews (16). A second piece of work after Part A, like the evaluation or user testing, would have helped.
- Tommy: 李原誌 had the least chance to contribute outside his own part. He worked mostly alone on the encoder and never reviewed a CP2 code PR, and the encoder problems found on the real model (#39, #40) came late; rotating reviewers on every PR and testing the encoder on the real model earlier would have helped.
- 李原誌: Me, because I was busy with other courses in Week 12. What would have helped: smaller PRs and a shared task list, so I could pick up work in short blocks.

**4. The one thing we will do differently on merge day:**

> Agree on the merge order and the cut-off at least a day before merge day, and name one code steward for the whole period.

**5. Blockers we found, and who follows up:**

> - #46 has to be merged before `main` is tagged `cp2` (李原誌).
> - Fresh-clone test of `main` after the last merge (Benedict).
> - The draft has no field for results, so counts and before/after values are left out. Fixing it needs a change to `models.py` after CP2 (李原誌, reviewed by every part owner).
