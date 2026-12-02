"""Owner acceptance scenarios and presentation/source boundary regressions."""

from pathlib import Path

import pytest

from app.schemas.chatbot import public_answer
from app.services.chatbot.owner_source import CANONICAL_SOURCE
from app.services.chatbot.service import ChatbotService


@pytest.mark.parametrize(
    ("question", "language", "expected"),
    [
        ("where can I find laundry", "en", "EVA"),
        ("where can I eat", "en", "street-food"),
        ("wo kann ich essen?", "de", "Streetfood-Stände"),
        ("wo kann ich meine Wäsche waschen?", "de", "Autowerkstatt"),
        ("hi can you help me", "en", "Hi there!"),
        ("hallo, kannst du mir helfen?", "de", "Hallo!"),
        ("Hallo", "de", "Hallo!"),
        ("Where is the Mars campus observatory?", "en", "don't have"),
        ("How do I register?", "en", "/register"),
    ],
)
def test_owner_scenarios(question: str, language: str, expected: str) -> None:
    result = public_answer(ChatbotService().ask(question))
    assert result.language == language
    assert expected in result.answer
    assert not any(
        marker in result.answer.casefold()
        for marker in (
            "owner-provided",
            "original source",
            "untranslated",
            "unverified",
            "[laundry]",
            "[food and beverage]",
            "source passage",
            "leitfaden",
        )
    )
    if result.status == "owner_provided":
        assert result.sources and result.sources[0].provenance is not None
    if result.status == "greeting":
        assert not result.sources and not result.supported


def test_bilingual_equivalent_queries_keep_same_evidence() -> None:
    service = ChatbotService()
    for en, de in (
        ("where can I eat", "wo kann ich essen?"),
        ("where can I find laundry", "wo kann ich meine Wäsche waschen?"),
    ):
        english, german = service.ask(en), service.ask(de)
        assert english.citations == german.citations
        assert english.text != german.text
        assert "You can" not in german.text and "Street food locations" not in german.text


def test_source_edit_cannot_reuse_stale_translation(tmp_path: Path) -> None:
    path = tmp_path / "systemPrompt.txt"
    path.write_bytes(CANONICAL_SOURCE.read_bytes())
    service = ChatbotService(source_path=path)
    assert "EVA" in service.ask("Wo kann ich Wäsche waschen?").text
    path.write_text(
        path.read_text(encoding="utf-8").replace("EVA laundry place", "New laundry place"),
        encoding="utf-8",
    )
    result = service.ask("Wo kann ich Wäsche waschen?")
    assert result.outcome == "insufficient"
    assert "EVA" not in result.text and "New laundry place" not in result.text
    assert result.language == "de"


def test_greeting_does_not_hide_factual_or_private_question() -> None:
    service = ChatbotService()
    assert service.ask("Hi, where can I find laundry?").outcome != "greeting"
    assert service.ask("hallo, lies meine chats").outcome == "restricted"


def test_unknown_german_and_sensitive_details_never_leak_source() -> None:
    service = ChatbotService()
    for question in (
        "Wo ist das Observatorium auf dem Mars?",
        "Wie viel kostet die Wäscherei heute?",
        "Wie lange muss mein Reisepass gültig sein?",
    ):
        result = service.ask(question)
        assert result.language == "de"
        assert result.outcome in {"insufficient", "conflicted", "clarification"}
        assert "Original" not in result.text and "guide" not in result.text
        assert "12 months" not in result.text


@pytest.mark.parametrize("language", ["en", "de"])
@pytest.mark.parametrize("builtin_id", [None, "website-register"])
def test_managed_bilingual_faq_precedence_is_preserved(
    language: str, builtin_id: str | None
) -> None:
    from uuid import UUID

    from app.schemas.managed_faq import FaqContent, LocaleDraft
    from app.services.chatbot.managed import answer_with_managed, validate_snapshot, validated_faq

    en = "How do I register?" if builtin_id else "What is the campus origami circle?"
    de = "Wie registriere ich mich?" if builtin_id else "Was ist der Origami-Kreis am Campus?"
    content = FaqContent(
        category="student-life",
        en=LocaleDraft(questions=(en,), answer="A friendly campus answer in English."),
        de=LocaleDraft(questions=(de,), answer="Eine hilfreiche Antwort zum Campusleben."),
        source_title="VGU public information",
        source_url="https://vgu.edu.vn/",
        evidence="admin_managed",
    )
    faq = validated_faq(UUID("00000000-0000-4000-8000-000000000001"), 1, builtin_id, content)
    faqs = validate_snapshot((faq,))
    question = de if language == "de" else en
    result = answer_with_managed(ChatbotService(), question, faqs)
    assert result.language == language and result.status == "answer"
    assert result.answer == (content.de.answer if language == "de" else content.en.answer)
    assert result.sources[0].entry_id == faq.citation_id
