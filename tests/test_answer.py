from unittest.mock import patch

from campusiq.answer import answer_question, ABSTENTION
from campusiq.chunker import Chunk


def test_abstains_when_no_relevant_evidence():
    result = answer_question("unrelated topic", [Chunk("handbook.pdf", 1, "admissions process")])
    assert result["abstained"] is True
    assert result["answer"] == ABSTENTION
    assert result["citations"] == []


@patch("campusiq.answer.generate", return_value="Applications open in June [S1].")
def test_accepts_only_valid_retrieved_page_citation(_generate):
    chunk = Chunk("handbook.pdf", 3, "Applications open in June.")
    result = answer_question("When do applications open?", [chunk], min_score=0.01)
    assert result["abstained"] is False
    assert len(result["citations"]) == 1
    assert result["citations"][0]["source"] == "handbook.pdf"
    assert result["citations"][0]["page"] == 3
    assert result["citations"][0]["evidence_id"] == "S1"
    assert result["evidence"][0]["text"] == chunk.text


@patch("campusiq.answer.generate", return_value="Applications open in June. [S9]")
def test_abstains_on_fabricated_citation_id(_generate):
    result = answer_question(
        "When do applications open?",
        [Chunk("handbook.pdf", 3, "Applications open in June.")],
        min_score=0.01,
    )
    assert result["abstained"] is True
    assert result["citations"] == []


@patch("campusiq.answer.generate", return_value="Applications open in June.")
def test_abstains_when_answer_has_no_citation(_generate):
    result = answer_question(
        "When do applications open?",
        [Chunk("handbook.pdf", 3, "Applications open in June.")],
        min_score=0.01,
    )
    assert result["abstained"] is True


@patch("campusiq.answer.generate", return_value="Applications open in June [S1]. The fee is ₹500.")
def test_abstains_when_any_sentence_is_uncited(_generate):
    result = answer_question(
        "When do applications open?",
        [Chunk("handbook.pdf", 3, "Applications open in June.")],
        min_score=0.01,
    )
    assert result["abstained"] is True
