"""Decoder: answer a question from search hits, or say what is missing (D3-1, D3-1a, D3-2).

Asks the model, then runs the citation check in code.
"""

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
    return check_citations(chat_json(system, user, Answer, fake_reply=fake), hits)
