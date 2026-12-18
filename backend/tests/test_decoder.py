"""The citation check (architecture.md §3, Part C). Made-up records, no LLM."""

from app import llm
from app.decoder.service import NOT_CITED, answer, check_citations, check_hint
from app.models import Answer, Change, Hit, Record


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


# ---- check_hint(): a hint must not give the fix (D3-1a) ----


def _changed(record_id: int, contributor: str, *changes: str) -> Hit:
    hit = _hit(record_id, contributor)
    hit.record.changes = [Change(what=what) for what in changes]
    return hit


COLD_WASH = _changed(4, "Alex Chen", "One extra cold wash step added, cells kept on ice")
WASH_VOLUME = _changed(1, "Alex Chen", "Wash volume doubled", "Plasmid amount: 50 ng")


def _hint(text: str, cited: int, uncertainties: list[str] | None = None) -> Answer:
    return Answer(
        kind="answered",
        text=text,
        cited_record_ids=[cited],
        contributors=["Alex Chen"],
        uncertainties=uncertainties or [],
    )


def test_the_sentence_that_repeats_a_change_is_dropped() -> None:
    # The competent-hint failure (fail-then-fix cycle 3), as the model wrote it.
    text = (
        "Look at the wash steps. Alex Chen's record shows that adding an extra cold wash "
        "improved efficiency. Check the procedure for any changes to the wash step."
    )
    checked = check_hint(_hint(text, 4), [WASH_VOLUME, COLD_WASH])
    # The dropped sentence named Alex Chen, so whose record to read is added back.
    assert checked.text == (
        "Look at the wash steps. Check the procedure for any changes to the wash step. "
        "The record by Alex Chen shows what helped."
    )
    assert checked.cited_record_ids == [4] and checked.contributors == ["Alex Chen"]


def test_a_hint_with_nothing_safe_left_is_replaced() -> None:
    for text in (
        "Alex Chen added one extra cold wash step.",
        "Add a step. It is an extra cold wash.",  # given away only by the two together
    ):
        checked = check_hint(_hint(text, 4), [COLD_WASH])
        assert "extra" not in checked.text and "cold" not in checked.text
        assert "Alex Chen" in checked.text
        assert not any(ch.isdigit() for ch in checked.text)


def test_a_sentence_with_a_number_is_dropped() -> None:
    text = "Look at the wash volume. Alex Chen used 50 ng of plasmid."
    draft = _hint(text, 1, ["Is 50 ng right for your strain?", "The SOP is not named."])
    checked = check_hint(draft, [WASH_VOLUME])
    assert checked.text == "Look at the wash volume. The record by Alex Chen shows what helped."
    assert checked.uncertainties == ["The SOP is not named."]


def test_no_name_is_added_when_the_kept_text_has_one() -> None:
    text = "Look at the wash volume in Alex Chen's record. Use 50 ng."
    checked = check_hint(_hint(text, 1), [WASH_VOLUME])
    assert checked.text == "Look at the wash volume in Alex Chen's record."


def test_a_hint_that_names_only_the_step_is_kept() -> None:
    text = "Look at the wash volume. Alex Chen's record shows it mattered for cells clumping."
    assert check_hint(_hint(text, 1), [WASH_VOLUME]).text == text


def test_a_hint_with_the_fix_of_another_change_is_replaced() -> None:
    text = "Alex Chen doubled the wash volume."
    assert check_hint(_hint(text, 1), [WASH_VOLUME]).text != text


def test_the_fix_in_another_form_of_the_word_is_dropped() -> None:
    # clump-hint on #60: "double" did not match the change's "doubled".
    text = (
        "Look at the wash volume. Alex Chen's record shows it mattered for cells clumping. "
        "The fix was to double the wash volume."
    )
    checked = check_hint(_hint(text, 1), [WASH_VOLUME])
    assert checked.text == (
        "Look at the wash volume. Alex Chen's record shows it mattered for cells clumping."
    )


def test_the_fix_of_a_hit_that_is_not_cited_is_dropped_too() -> None:
    # 李原誌's #57 review: the hint cites one record but gives another hit's fix.
    text = "Look at the wash steps. Doubling the wash volume helped."
    checked = check_hint(_hint(text, 4), [WASH_VOLUME, COLD_WASH])
    assert checked.text == "Look at the wash steps. The record by Alex Chen shows what helped."


def test_an_uncertainty_that_repeats_a_change_is_dropped() -> None:
    kept = "The record does not say how cold."  # one word of a part only
    leaks = ["One extra cold wash step added.", "Cells were kept on ice."]
    draft = _hint("Look at the wash.", 4, [kept, *leaks])
    checked = check_hint(draft, [COLD_WASH])
    assert checked.text == "Look at the wash."
    assert checked.uncertainties == [kept]


def test_an_insufficient_answer_is_not_changed() -> None:
    draft = Answer(kind="insufficient", text="One extra cold wash step added.")
    assert check_hint(draft, [COLD_WASH]) == draft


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


def test_answer_runs_the_hint_check_in_hint_mode_only() -> None:
    fake = _fake()
    reply = _hint("Alex Chen added one extra cold wash step.", 4).model_dump_json()
    fake.queue(reply, reply)
    full = answer("what helped?", [COLD_WASH], hint_mode=False)
    hint = answer("what helped?", [COLD_WASH], hint_mode=True)
    assert full.text == "Alex Chen added one extra cold wash step."
    assert "extra" not in hint.text and hint.cited_record_ids == [4]


def test_fake_backend_cites_the_top_hit_when_nothing_is_queued() -> None:
    _fake()
    result = answer("anything", HITS, hint_mode=False)
    assert result.kind == "answered"
    assert result.cited_record_ids == [1]
    assert result.contributors == ["Alex Chen"]
