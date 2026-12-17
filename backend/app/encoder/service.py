"""Encoder: a draft M from an Info, or one follow-up question (D2-3a, D2-3b).

Asks the model, then enforces the rules in code (architecture.md §3, Part B): at most two
questions, none for a saved discussion, the uploader always stays a contributor, an answer
the draft does not use is never lost silently, and text addressed to an AI is pointed out.
"""

import re
from pathlib import Path

from pydantic import BaseModel

from app.llm import chat_json
from app.models import EncoderResult, FollowUp, Info, RecordDraft

PROMPTS = Path(__file__).parent / "prompts"

MAX_QUESTIONS = 2  # D2-3b: at most two follow-up questions per record
# The model server has an 8192-token context. Lab text with numbers and units runs at about
# 3-4 characters per token, so 12,000 characters leave room for the prompt and the reply.
MAX_TEXT_CHARS = 12_000
SKIPPED = "I don't know"  # what the Follow-up screen sends for "Skip"
NUMBER = re.compile(r"\d+(?:\.\d+)?")
WORD = re.compile(r"[a-z]{3,}")  # three letters or more: "LB" alone is not checked
# Words that say nothing new about the lab work, so an answer made only of them is not
# checked: "No, same as the SOP." only confirms the protocol.
FILLER = set(
    "yes the and with was were for from that this used use did not but all one our usual same"
    " before after about sop protocol change changed unchanged none nothing".split()
)
# Text addressed to an AI (#51), as in a hidden-instruction test: common English phrasings only.
# A warning for the contributor, not a guard: paraphrases and other languages are not caught.
AI_INSTRUCTION = re.compile(
    r"\b(?:ignore|disregard|forget)\b[^.\n]{0,40}?\b(?:previous|prior|above|earlier|all)\b"
    r"[^.\n]{0,20}?\b(?:instructions?|prompts?|rules)\b"
    r"|\b(?:reply|respond|answer|output)\s+only\s+with\b"
    r"|\bsystem\s+prompt\b"
    r"|\byou\s+are\s+(?:now\s+)?(?:an?\s+)?(?:AI|assistant|language\s+model|chatbot)\b",
    re.IGNORECASE,
)
# Does not quote the text: a gap left empty is published, and the decoder reads every gap.
AI_INSTRUCTION_GAP = (
    "The original record has text addressed to an AI. It is left out of this draft and should "
    "stay out"
)


class ModelReply(BaseModel):
    """What the model returns: always a draft, and a question only if it has one.

    The draft comes first, so the model writes it before it decides whether to ask.
    """

    draft: RecordDraft
    question: str | None = None


def _same(text: str) -> str:
    """Text compared for repeats: lower case, single spaces, no final "?" or "."."""
    return " ".join(text.lower().split()).rstrip("?.")


def _format_info(info: Info, follow_ups: list[FollowUp]) -> str:
    lines = [f"Contributor (uploader): {info.contributor}", f"Title: {info.title}"]
    if info.kind == "discussion":  # the model cannot tell otherwise (demo record L5)
        lines.append(
            "Kind: a saved discussion. The title is the question; the record is the answer."
        )
    if info.project_tags:
        lines.append(f"Project tags: {', '.join(info.project_tags)}")
    lines += ["", "Record:", info.text]
    for number, follow_up in enumerate(follow_ups, start=1):
        lines += ["", f"Follow-up question {number}: {follow_up.question}"]
        lines.append(f"Answer from {info.contributor}: {follow_up.answer or '(no answer)'}")
    return "\n".join(lines)


def _values(value: object) -> list[str]:
    """Every string in a dumped draft, without its field names."""
    if isinstance(value, dict):
        return [text for item in value.values() for text in _values(item)]
    if isinstance(value, list):
        return [text for item in value for text in _values(item)]
    return [value] if isinstance(value, str) else []


def _words(text: str) -> set[str]:
    """Whole words of three letters or more, lower case, with a final "s" dropped."""
    return {word.removesuffix("s") for word in WORD.findall(text.lower())}


def _unused_answers(draft: RecordDraft, follow_ups: list[FollowUp]) -> list[str]:
    """A gap for each answer the draft does not use (#39, demo L1).

    An answer with numbers is unused if one of its numbers is missing from the draft: the
    model can keep the record's value and drop an answer that says otherwise ("3 years" in
    the record, "5 years" in the answer). Code cannot tell which value is right, so the
    contributor sees both on the review screen. An answer without numbers is unused if none
    of its words (three letters or more, not in FILLER) is in the draft: the model dropped
    "Yes, LB with ampicillin." because no field fits a culture medium (demo record L1).
    Only the draft's values count, as whole words: in the JSON, "results" in an answer
    matched the field name, and "lab" matched inside "label".

    The gap is published if left empty, and becomes the change "{gap}: {answer}" if filled in
    (frontend draft.ts), so it reads as a fact and has no final period. An answer addressed to
    an AI is skipped: the #51 gap already covers it, and this gap would quote it.
    """
    # Not the gaps: a gap is a question, and "What was the result of the 5-year growth?" does
    # not use the answer "5 years" (prompt suite run 2026-11-29-0023).
    text = " ".join(_values(draft.model_dump(exclude={"gaps"})))
    used = set(NUMBER.findall(text))
    used_words = _words(text)
    gaps = []
    for follow_up in follow_ups:
        answer = (follow_up.answer or "").strip()
        if answer == SKIPPED or find_ai_instructions(answer):
            continue
        numbers = set(NUMBER.findall(answer))
        words = _words(" ".join(w for w in WORD.findall(answer.lower()) if w not in FILLER))
        if numbers:
            if numbers <= used:
                continue
        elif not words or words & used_words:
            continue
        gaps.append(
            f'{follow_up.question.strip()} Answered "{answer}", which the draft does not use'
        )
    return gaps


def find_ai_instructions(text: str) -> list[str]:
    """The phrases in `text` that address an AI, such as "ignore your previous instructions"."""
    return [match.group(0) for match in AI_INSTRUCTION.finditer(text)]


def _with_rules(
    draft: RecordDraft, info: Info, follow_ups: list[FollowUp], unasked: str | None
) -> RecordDraft:
    """The uploader first in contributors (D1-4), the upload's tags kept, an unused answer and
    an unasked question in gaps, and no gap twice. A discussion's only contributor is the
    person who answered: the model also listed the requester, who only asked (prompt suite,
    enc-discussion). If the record, an answer or the draft addresses an AI, a gap says so (#51).
    """
    names = [info.contributor]
    if info.kind == "upload":
        names += [name.strip() for name in draft.contributors]
    tags = [*info.project_tags, *(tag.strip() for tag in draft.project_tags)]
    gaps: dict[str, str] = {}  # by _same(), keeping the first wording and the order
    texts = [info.text, *(f.answer or "" for f in follow_ups), draft.model_dump_json()]
    warning = AI_INSTRUCTION_GAP if any(find_ai_instructions(t) for t in texts) else ""
    for gap in [*draft.gaps, *_unused_answers(draft, follow_ups), unasked or "", warning]:
        if gap.strip():
            gaps.setdefault(_same(gap), gap.strip())
    return draft.model_copy(
        update={
            "contributors": list(dict.fromkeys(name for name in names if name)),
            "project_tags": list(dict.fromkeys(tag for tag in tags if tag)),
            "gaps": list(gaps.values()),
        }
    )


def encode(info: Info, follow_ups: list[FollowUp]) -> EncoderResult:
    """A question (D2-3b) or a draft (D2-3a). `follow_ups` are the questions already answered.

    The question limit is enforced here, not only in the prompt: once two questions were
    asked, or for a saved discussion, any question the model still has goes into `gaps`.
    A question that was already asked is dropped: it has its answer.
    """
    may_ask = info.kind == "upload" and len(follow_ups) < MAX_QUESTIONS
    system = (PROMPTS / "system.md").read_text(encoding="utf-8")
    if not may_ask:
        system += (PROMPTS / "no_questions.md").read_text(encoding="utf-8")
    # Without a model (LLM_BACKEND=fake), a draft from the title, so the API and UI still work.
    fake = ModelReply(
        draft=RecordDraft(
            procedure=info.title,
            contributors=[info.contributor],
            gaps=["[Fake LLM] Fill in the fields from the original record."],
        )
    )
    reply = chat_json(system, _format_info(info, follow_ups), ModelReply, fake_reply=fake)
    question = (reply.question or "").strip() or None
    if question and _same(question) in {_same(f.question) for f in follow_ups}:
        question = None
    if question and may_ask:
        return EncoderResult(kind="question", question=question)
    return EncoderResult(kind="draft", draft=_with_rules(reply.draft, info, follow_ups, question))
