"""Decoder: answer a question from search hits, or say what is missing (D3-1, D3-1a, D3-2).

Asks the model, then runs the citation check in code, and in hint mode the hint check.
"""

import re
from pathlib import Path

from app.llm import chat_json
from app.models import Answer, Hit, Record

PROMPTS = Path(__file__).parent / "prompts"

NOT_CITED = "The records do not give a source for this answer."


def check_citations(draft: Answer, hits: list[Hit]) -> Answer:
    """The guard against invented sources (04 §4). Runs on every model answer.

    Cited IDs that were not in `hits` are dropped (duplicates too, keeping order), and
    `contributors` is recomputed from the cited records, not taken from the model. An
    `answered` answer with no valid citation left becomes `insufficient`, and an
    `insufficient` answer never carries citations.
    """
    if draft.kind == "insufficient":
        return draft.model_copy(update={"cited_record_ids": [], "contributors": []})
    by_id = {hit.record.id: hit.record for hit in hits}
    cited = list(dict.fromkeys(i for i in draft.cited_record_ids if i in by_id))
    if draft.kind == "answered" and not cited:
        return Answer(
            kind="insufficient",
            text="I could not back an answer with a confirmed record.",
            uncertainties=[*draft.uncertainties, NOT_CITED],
        )
    contributors = list(dict.fromkeys(c for i in cited for c in by_id[i].contributors))
    return draft.model_copy(update={"cited_record_ids": cited, "contributors": contributors})


# Words a change shares with any sentence about it; the rest say what was done.
_COMMON = {
    "a", "an", "the", "one", "of", "to", "in", "on", "at", "for", "from", "with", "by", "and",
    "or", "was", "were", "is", "are", "be", "been", "it", "its", "as", "per", "instead", "than",
}  # fmt: skip


def _stem(word: str) -> str:
    """A rough stem, so "adding", "added" and "add", "steps" and "step", or "doubled" and
    "double" match."""
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[: -len(suffix)]
            break
    return word[:-1] if word.endswith("e") and len(word) >= 4 else word


def _words(text: str) -> set[str]:
    return {_stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in _COMMON}


def _gives_away(text: str, record: Record) -> bool:
    """Whether `text` repeats a change of `record`: the words of one part of it, at least two.

    A change is split at commas and semicolons ("One extra cold wash step added, cells kept on
    ice" has two parts). A part of two or three words must appear whole; a longer one may miss
    one word ("adding an extra cold wash" repeats "One extra cold wash step added"). Naming the
    step alone ("the wash volume") leaves out what was done to it ("doubled"), so it passes.
    """
    found = _words(text)
    for change in record.changes:
        for part in re.split(r"[,;]", change.what):
            words = _words(part)
            may_miss = 1 if len(words) >= 4 else 0
            if len(words) >= 2 and len(words - found) <= may_miss:
                return True
    return False


def check_hint(draft: Answer, hits: list[Hit]) -> Answer:
    """The guard for hint mode (D3-1a), after the citation check: a hint must not give the fix.

    If the text repeats a change of any record in the hits (`_gives_away`), cited or not, or has
    a number, the sentences that do are dropped, so "Look at the wash steps" can stay, and whose
    record to read is added if no contributor is named any more. If nothing is left, or what is
    left still gives it away,
    the text is replaced with a hint written in code that names the people and points to their
    changes, without saying what they were. An uncertainty that repeats a
    change or has a number is dropped. `hint.md` asks for all this too, but Qwen3-4B broke it for
    an added step (fail-then-fix cycle 3) and sometimes states numbers (#49).
    """
    if draft.kind != "answered":
        return draft
    records = [hit.record for hit in hits]  # every hit: a hint may name another hit's fix

    def safe(text: str) -> bool:
        no_number = not re.search(r"\d", text)
        return no_number and not any(_gives_away(text, record) for record in records)

    uncertainties = [u for u in draft.uncertainties if safe(u)]
    if safe(draft.text):
        return draft.model_copy(update={"uncertainties": uncertainties})
    names = " and ".join(draft.contributors)
    sentences = re.split(r"(?<=[.!?])\s+", draft.text.strip())
    text = " ".join(s for s in sentences if safe(s))
    if text and not any(name in text for name in draft.contributors):
        text += f" The record by {names} shows what helped."
    if not text or not safe(text):
        text = (
            f"Look at what {names} changed from the base protocol: their record shows what "
            "helped. Read it, or ask them."
        )
    return draft.model_copy(update={"text": text, "uncertainties": uncertainties})


def _format_record(record: Record, hint_mode: bool = False) -> str:
    lines = [f"[id {record.id}] Procedure: {record.procedure}"]
    if record.based_on:
        lines.append(f"Based on: {record.based_on}")
    lines.append(f"Contributors: {', '.join(record.contributors)}")
    if record.troubleshooting:
        lines.append(f"Problem and fix: {record.troubleshooting}")
    for change in record.changes:
        reason = f" (why: {change.reason})" if change.reason else ""
        lines.append(f"Changed from the base protocol: {change.what}{reason}")
    # #49: without these the model never sees the results. Not in hint mode: a result such as
    # "Normal colonies with the doubled wash volume" gives the fix away (suite case clump-hint).
    for result in [] if hint_mode else record.results:
        lines.append(f"Result (what was measured or seen): {result}")
    for gap in record.gaps:
        lines.append(f"Not recorded: {gap}")
    return "\n".join(lines)


def answer(question: str, hits: list[Hit], hint_mode: bool) -> Answer:
    """Answered with citations, or insufficient. No hits means no model call.

    In hint mode the full answer comes first: if the records are not enough, that is the
    reply, so a hint never sends the person to a record without the answer and never disagrees
    with Show the full answer (demo record L6). The hint prompt alone did not hold this. The
    hint then sees only the records the full answer cited: without their results it picked
    another record (demo record M5).
    """
    if not hits:
        return Answer(
            kind="insufficient",
            text="I could not find a confirmed record about this.",
            uncertainties=["No confirmed record matches the question."],
        )
    all_hits = hits  # check_hint compares every hit (#57), not only the ones the hint sees
    if hint_mode:
        full = answer(question, hits, hint_mode=False)
        if full.kind == "insufficient":
            return full
        hits = [hit for hit in hits if hit.record.id in full.cited_record_ids]
    system = (PROMPTS / "system.md").read_text(encoding="utf-8")
    if hint_mode:
        system += (PROMPTS / "hint.md").read_text(encoding="utf-8")
    records = "\n\n".join(_format_record(hit.record, hint_mode) for hit in hits)
    user = f"Question: {question}\n\nRecords:\n\n{records}"
    # Without a model (LLM_BACKEND=fake), cite the top hit so the API and UI still work.
    top = hits[0].record
    fake = Answer(
        kind="answered",
        text=f"[Fake LLM] See **{top.procedure}**.",
        cited_record_ids=[top.id],
    )
    checked = check_citations(chat_json(system, user, Answer, fake_reply=fake), hits)
    return check_hint(checked, all_hits) if hint_mode else checked
