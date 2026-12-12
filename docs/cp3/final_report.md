# CP3: Final Report

LabKnow, Group 17. Benedict Davon Martono, Darius Lung Wei Liang, Tommy To and 李原誌.

This is the CP3 final report (CP3 item 4). Each section has an owner. Each owner adds their section through their own pull request, so the contributor graph shows who wrote what. Replace each `TODO` block; keep the headings.

The product is specified in [03 Interaction Design](../cp1/03_interaction_design.md); the evaluation is in full in [evaluation_report.md](evaluation_report.md); decisions are in [DECISIONS.md](../DECISIONS.md).

## 1. Technical: what we built and how it works

One short overview, then one subsection per part. Each part says: its role, how it works, its key decisions (with the DECISIONS.md entry), how it is tested, and its limits. Keep each part to about one page.

### 1.0 Overview

> TODO (Benedict, scaffold): the stack and the one-process demo (architecture.md §1–§2), the data flow upload → draft `M` → contributor confirms → search → cited answer, `models.py` as the contract, and the model server (Qwen3-4B on `llama-server`, fake model for tests).

### 1.1 Part A: storage and search

> TODO (Tommy): from `tech.docx`. The Word file has text cut off in several places (for example "We use standard-library is in db.py", "Confirm and index are two sepa"), so please paste it again from the original.

### 1.2 Part B: ingest and encoder

> TODO (李原誌): file reading, the encoder prompt, follow-up questions (at most two, in code), unused answers kept as gaps (#39), `results` (#49), and the encoder part of the prompt card.

### 1.3 Part C: decoder

> TODO (Darius): the decoder prompt, the citation check in code, the "not enough" rule, hint mode (full answer first since #49), the model server and its setup.

### 1.4 Part D: frontend

> TODO (owner to agree): the five screens, Check the draft (number check, gaps, the inline confirm panel), the answer view with sources and contributors, and FastAPI serving the build.

## 2. Design: UX decisions and what shaped them

> TODO (Benedict): start from [design_rationale.md](../cp2/design_rationale.md) and add what changed in Phase 3 and why: `results` on Check the draft and the record page (#49, demo record Step 17), the "No one else's records" wording (#25), the confirm panel (李原誌's demo run: the second click is easy to miss), first-use guidance if it is built (session 2: both participants needed an explanation), and what the user study changed.

## 3. Evaluation

> TODO (Benedict): a two-page summary of [evaluation_report.md](evaluation_report.md): the evidence, what it shows against 04 §4, and what we would test with more time.

## 4. Team process

### 4.1 How we worked

> TODO (everyone; first draft by Tommy in `my_view.docx`): four parts with one owner each and `models.py` as the contract; PRs with the template and a DECISIONS.md entry; a rotating code steward; how this changed in practice for the demo (cross-part fixes on one branch, then a review by each owner).

### 4.2 Retrospective

Each member adds their view; then we agree on one list.

**What went well**

> TODO (everyone)

**What did not go well**

> TODO (everyone)

**Three things we would do differently**

> TODO (everyone). Tommy's draft proposes: (1) split work by issue, not only by part; (2) run the real model end to end as soon as the server is up, and keep the demo questions as real-model checks; (3) count a contract change as done only when the demo uses it.
