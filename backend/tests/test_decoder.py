"""The citation check (architecture.md §3, Part C). Made-up records, no LLM."""

from app import llm
from app.decoder.service import NOT_CITED, answer, check_citations
from app.models import Answer, Hit, Record


def _hit(record_id: int, *contributors: str) -> Hit:
    record = Record(
        id=record_id,
        info_id=record_id,
        status="confirmed",
        procedure=f"Procedure {record_id}",
        contributors=list(contributors),
    )
    return Hit(record=record, score=1.0)


HITS = [_hit(1, "Alex Chen"), _hit(2, "Bea Lin", "Alex Chen")]


def test_valid_citations_pass_and_contributors_are_recomputed() -> None:
    draft = Answer(kind="answered", text="Do X.", cited_record_ids=[2, 1], contributors=["Made Up"])
    checked = check_citations(draft, HITS)
    assert checked.kind == "answered"
    assert checked.cited_record_ids == [2, 1]
    assert checked.contributors == ["Bea Lin", "Alex Chen"]


def test_ids_not_in_hits_are_dropped() -> None:
    checked = check_citations(Answer(kind="answered", text="x", cited_record_ids=[1, 999]), HITS)
    assert checked.cited_record_ids == [1]
    assert checked.contributors == ["Alex Chen"]


def test_duplicate_ids_are_dropped() -> None:
    checked = check_citations(Answer(kind="answered", text="x", cited_record_ids=[1, 1]), HITS)
    assert checked.cited_record_ids == [1]


def test_answer_with_no_valid_citation_becomes_insufficient() -> None:
    for cited in ([], [999]):
        draft = Answer(
            kind="answered", text="Use 50 ng.", cited_record_ids=cited, uncertainties=["u"]
        )
        checked = check_citations(draft, HITS)
        assert checked.kind == "insufficient"
        assert checked.cited_record_ids == [] and checked.contributors == []
        assert "50 ng" not in checked.text
        assert checked.uncertainties == ["u", NOT_CITED]


def test_insufficient_never_carries_citations() -> None:
    draft = Answer(
        kind="insufficient",
        text="No record.",
        cited_record_ids=[1],
        contributors=["Alex Chen"],
        uncertainties=["Nothing matches."],
    )
    checked = check_citations(draft, HITS)
    assert checked.kind == "insufficient"
    assert checked.cited_record_ids == [] and checked.contributors == []
    assert checked.uncertainties == ["Nothing matches."]


# ---- answer(): prompt building and the model call (fake LLM) ----


def _fake() -> llm.FakeClient:
    client = llm.get_llm()
    assert isinstance(client, llm.FakeClient)
    return client


def test_no_hits_means_no_model_call() -> None:
    fake = _fake()
    result = answer("anything", [], hint_mode=False)
    assert result.kind == "insufficient"
    assert fake.calls == []


def test_answer_sends_records_and_runs_the_check() -> None:
    fake = _fake()
    reply = Answer(kind="answered", text="Double the wash.", cited_record_ids=[2, 999])
    fake.queue(reply.model_dump_json())
    result = answer("why clumping?", HITS, hint_mode=False)
    system, user, schema = fake.calls[0]
    assert schema is Answer
    assert "[id 1]" in user and "[id 2]" in user and "why clumping?" in user
    assert "Hint mode" not in system
    assert result.cited_record_ids == [2]
    assert result.contributors == ["Bea Lin", "Alex Chen"]


def test_results_are_sent_to_the_model_but_not_for_a_hint() -> None:
    """#49: a result must reach the model, or it cannot answer from it. A hint leaves results
    out: "Normal colonies with the doubled wash volume" gives the fix away (case clump-hint)."""
    fake = _fake()
    record = HITS[0].record.model_copy(update={"results": ["Yield about 20 ng per microliter"]})
    hits = [Hit(record=record, score=1.0)]
    fake.queue(Answer(kind="insufficient", text="x").model_dump_json())
    answer("why low yield?", hits, hint_mode=False)
    assert "Result (what was measured or seen): Yield about 20" in fake.calls[0][1]
    cited = Answer(kind="answered", text="x", cited_record_ids=[1]).model_dump_json()
    fake.queue(cited)  # the full answer, asked first in hint mode
    fake.queue(cited)  # the hint
    answer("why low yield?", hits, hint_mode=True)
    assert "Result" in fake.calls[1][1] and "Result" not in fake.calls[2][1]


def test_hint_mode_asks_the_full_answer_first_then_the_hint() -> None:
    fake = _fake()
    fake.queue(Answer(kind="answered", text="full", cited_record_ids=[1]).model_dump_json())
    fake.queue(Answer(kind="answered", text="hint", cited_record_ids=[1]).model_dump_json())
    result = answer("q", HITS, hint_mode=True)
    assert "Hint mode is on" not in fake.calls[0][0]
    assert "Hint mode is on" in fake.calls[1][0]
    assert result.text == "hint"
    # Demo record M5: the hint sees only the records the full answer cited.
    assert "[id 1]" in fake.calls[1][1] and "[id 2]" not in fake.calls[1][1]


def test_no_hint_when_the_records_are_not_enough() -> None:
    """Demo record L6: the hint pointed to a record the full answer then called not enough."""
    fake = _fake()
    fake.queue(Answer(kind="insufficient", text="The record has no steps.").model_dump_json())
    result = answer("q", HITS, hint_mode=True)
    assert result.kind == "insufficient" and result.text == "The record has no steps."
    assert len(fake.calls) == 1  # no hint was asked for


def test_fake_backend_cites_the_top_hit_when_nothing_is_queued() -> None:
    _fake()
    result = answer("anything", HITS, hint_mode=False)
    assert result.kind == "answered"
    assert result.cited_record_ids == [1]
    assert result.contributors == ["Alex Chen"]
