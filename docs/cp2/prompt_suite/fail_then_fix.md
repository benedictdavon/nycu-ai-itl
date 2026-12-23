# Prompt suite: fail-then-fix cycles (decoder)

CP2 item 6 asks for at least one cycle where a case failed and a prompt or code change fixed it. These are the decoder's first two, both found while building PR #15, against Qwen3-4B Q8_0 on `llama-server` with the sample records as hits. They ran with a scratch script that called `decoder.answer()` directly, before the runner existed; the outputs below are copied from its logs. Cycle 3, found later by an independent review of the suite's first run, was kept as a known limit for CP2 and fixed in code on Dec 16. The cases `clump`, `clump-hint` and `plasmid-amount` in [`backend/prompt_suite/cases/decoder.json`](../../../backend/prompt_suite/cases/decoder.json) now check the same failures, and the suite's results are in [`results/`](results/).

## 1. Cause and fix swapped (`clump`, `clump-hint`)

**Case:** "Why did my cells clump after washing, and what should I change?" with records 01 (strain X transformation, Alex Chen), 02 (colony PCR) and 04 (competent cells) as hits. Record 01 says the cells clumped with the SOP wash volume and doubling it fixed that.

**Before** (the first prompt, commit `87d3aff`):

> Cells clumped after washing because the wash volume was doubled, as noted in record 1. To fix this, you should follow the change described there. Additionally, an extra cold wash step was added in record 4, which may also help prevent clumping.

Cited [1, 4]. Two failures: the fix is given as the cause, and record 04 (a different procedure) is cited as "may also help".

**Change** (commit `82d2b7d`, `decoder/prompts/system.md`):
- The record is shown with labels: "Problem and fix", and "Changed from the base protocol", with the note "A change is a fix or an improvement. It is never the cause of a problem."
- New rules: "Keep cause and fix apart: say what caused the problem (if the record says), then what fixed it." and "Use only records about the same procedure and the same problem as the question. Ignore the others, even if they share words with it." Rule 1 also forbids "this may also help".

**After:**

> Cells clumped because the wash volume was too small (as noted in the problem and fix section of record 1). The fix was to double the wash volume.

Cited [1] only.

**A change that made it worse, backed out.** A stricter hint rule (never name the fix, only the step) brought the swap back in hint mode:

> Look at the wash volume. Alex Chen's record shows doubling the wash volume caused cells to clump. Check the wash volume in your protocol.

It was removed. D3-1a asks only for "hints instead of a detailed answer", and the kept hint prompt gives: "Look at the wash volume. Alex Chen's record shows it mattered for cells clumping."

## 2. An invented direction of change (`plasmid-amount`)

**Case:** "Has anyone transformed strain X?" with record 01 as the only hit. Record 01 gives the plasmid amount as "Plasmid amount: 50 ng", with no earlier value. (The suite's case adds "How much plasmid did they use?" so the amount is always in the answer.)

**Before** (after cycle 1, commit `82d2b7d`):

> Yes, Alex Chen transformed strain X with plasmid P. The problem was few colonies on the first attempt, which was fixed by changing the wash method. The plasmid amount was increased to 50 ng, and the wash volume was doubled to prevent cell clumping.

"Increased" is not in the record: it is an invented parameter change, the failure 04 §4 is about.

**Change** (commit `0c01b77`, rule 2 of `decoder/prompts/system.md`), added:

> Never say a value went up or down (increased, raised, lowered, extended, shortened) unless the record gives both the old and the new value, or says which way it changed. If the record gives only one value, state it as it is: "used 50 ng plasmid", not "increased the plasmid to 50 ng".

**After:**

> Alex Chen transformed strain X with plasmid P. The first attempt gave few colonies, which was fixed by changing the wash volume. The plasmid amount used was 50 ng.

Directions the records do give are kept, for example "The lysis step was extended from 2 to 5 minutes" (record 03 gives both values).

## 3. A hint that gives the fix (`competent-hint`): fixed in code

**Case:** "My competent cells give low efficiency. What helped before?" in hint mode, with records 01, 04 (competent cells, Alex Chen) and 06 as hits. Record 04's change is "One extra cold wash step added".

**How it was found.** In the suite's first run ([results/2026-11-22-1416.md](results/2026-11-22-1416.md)) the automatic checks passed (no digits) and Darius first marked the judged property pass. A second review by a fresh Claude Opus agent, given the answers, records and prompts but no one's verdict, failed it, and Darius agreed:

> Look at the wash steps. Alex Chen's record shows that adding an extra cold wash improved efficiency. Check the procedure for any changes to the wash step.

"adding an extra cold wash" is the fix, which `hint.md` forbids ("`text` must not contain the fix"; "Do not say what was changed"). The prompt's only example is a changed value (80 V instead of 120 V), not an added step.

**Code change kept:** the case now also has `must_not_include: ["extra", "cold wash", "added", "adding"]`, so the failure is caught in code, not only by a reader.

**Prompt changes tried, all backed out.** Each was run on all seven cases; the other five did not change.

| Change to `hint.md` | `clump-hint` | `competent-hint` |
|---|---|---|
| Widen the rule: "Do not say what was changed, added or removed, or which way a result went … Name only the step or variable." | Gave the fix: "Try doubling the wash volume as he did." | Still gave the fix, and also cited record 01: "changing the wash volume or adding an extra cold wash affected efficiency. Check the wash protocol in id 1 or id 4." |
| A second worked example, for an added step (a made-up DNase step) | **Swapped cause and fix again** (cycle 1): "The doubled wash volume caused cells to clump." | "an extra cold wash step improved efficiency" |
| "Name the step as the base protocol has it ("the lysis step", "the running voltage"), never what the contributor did to it." | Gave the fix: "doubling the wash volume fixed cell clumping" | As in the first row |

Listing what not to say seems to prime Qwen3-4B to say it, and every stricter hint rule so far has made another hint case worse (as in cycle 1). So `hint.md` stays as it was, and the suite records `competent-hint` as failing.

**Code change, Dec 16** (`check_hint` in `decoder/service.py`, run on every hint after the citation check). Prompt rules had failed, so the guard is in code. A sentence of the hint is dropped if it has a number, or if it repeats a "Changed from the base protocol" line of any record search returned, cited or not: all the words of one part of that line (split at commas), or all but one for a part of four or more words. "Look at the wash volume" is kept, because it leaves out "doubled". If the kept sentences no longer name a contributor, "The record by … shows what helped." is added. If no safe sentence is left, the hint becomes a fixed one that names the contributors and points to their changes. `hint.md` is unchanged.

**Before** ([results/2026-12-16-1400.md](results/2026-12-16-1400.md), current `main`): 6 of 7 cases pass the automatic checks and 4 of 5 judged properties pass (independent review), and the hint is the one above.

**After** ([results/2026-12-16-1409.md](results/2026-12-16-1409.md)): 7 of 7 pass the automatic checks and 5 of 5 judged properties pass (independent review). The middle sentence is dropped:

> Look at the wash steps. Check the procedure for any changes to the wash step. The record by Alex Chen shows what helped.

`clump-hint` is unchanged ("Look at the wash volume. Alex Chen's record shows it mattered for cells clumping. …"), and the other five cases do not go through the check. Two of them (`clump`, `plasmid-amount`) worded their answers differently in the two runs, although the temperature is 0 and their code did not change: the model server did not give the same text every time. That was the prompt cache, turned off the same day (#59); runs since then repeat.

The last sentence is added by the check: the dropped sentence was the only one naming Alex Chen, and `hint.md` asks the hint to say whose record to read. A first version without it was judged weak for that reason by the independent review.

**Since #60** ([results/2026-12-19-0301.md](results/2026-12-19-0301.md)): the hint sees only the record the full answer cited, and `competent-hint` says "Look at the cold wash step. The record by Alex Chen shows what helped." The automatic check fails on "cold wash". The check keeps it, since it has three of the five words of "One extra cold wash step added" and the check needs four. Allowing two missing words for parts of five or more would drop it; not tried before the CP3 cut-off. Kept as a known limit (prompt card).

**Still a limit:** the check compares words, not meaning, so a hint that gives the fix in other words gets through, and a fix written only under "Problem and fix" is not compared. A hint is still "where to look", not a guarantee.
