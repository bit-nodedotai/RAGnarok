import pytest

from app.llm.fake import FakeProvider


@pytest.mark.parametrize(
    ("prompt", "expected", "excluded"),
    [
        (
            "Context:\n[1] first.txt\nPrimary passage.\n\n[2] second.txt\nSecondary passage.",
            "Based on first.txt: Primary passage.",
            ("second.txt", "Secondary passage."),
        ),
        (
            (
                "Context:\n"
                "[1] guide.md\nGrounded answer.\n\n"
                "[2] notes.md\nIgnored detail.\n\n"
                "Question: What is the answer?\n\nAnswer:"
            ),
            "Based on guide.md: Grounded answer.",
            ("notes.md", "Ignored detail.", "Question:"),
        ),
    ],
)
def test_fake_provider_uses_first_numbered_block(
    prompt: str,
    expected: str,
    excluded: tuple[str, ...],
) -> None:
    answer = FakeProvider().generate(prompt, api_key=None)

    assert answer == expected
    for text in excluded:
        assert text not in answer


@pytest.mark.parametrize(
    ("prompt", "expected"),
    [
        (
            "Context:\n[1]   notes.txt   \n  Leading and trailing spaces.  ",
            "Based on notes.txt: Leading and trailing spaces.",
        ),
        (
            (
                "Context:\n[1] \tdocs.md\t\n\n"
                "  Line one.\n\tLine   two.\n\nLine three.  \n\nQuestion: Q?"
            ),
            "Based on docs.md: Line one. Line two. Line three.",
        ),
    ],
)
def test_fake_provider_trims_and_normalizes_whitespace(prompt: str, expected: str) -> None:
    answer = FakeProvider().generate(prompt, api_key=None)

    assert answer == expected
