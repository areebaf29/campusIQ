from campusiq.answer import answer_question, ABSTENTION
from campusiq.chunker import Chunk


def test_abstains_when_no_relevant_evidence():
    result = answer_question("unrelated topic", [Chunk("handbook.pdf", 1, "admissions process")])
    assert result["abstained"] is True
    assert result["answer"] == ABSTENTION
    assert result["citations"] == []
