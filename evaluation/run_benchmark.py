"""Run the 25-question benchmark against a local PDF corpus.

This reports retrieval/abstention and citation-location metrics. It deliberately
does not claim semantic answer accuracy; fill manual_correct after reviewing outputs.
"""
import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from campusiq.answer import answer_question
from campusiq.chunker import chunk_pages
from campusiq.pdf_loader import load_pdf

REQUIRED = {"question_id", "question", "expected_behavior", "expected_source", "expected_page", "category"}


def read_questions(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing CSV columns: {', '.join(sorted(missing))}")
        rows = [row for row in reader if (row.get("question_id") or "").strip()]
    if len(rows) != 25:
        raise ValueError(f"Expected 25 populated questions; found {len(rows)}.")
    ids = [row["question_id"].strip() for row in rows]
    if len(set(ids)) != 25:
        raise ValueError("Question IDs must be unique.")
    category_counts = {
        category: sum(row["category"].strip().lower() == category for row in rows)
        for category in ("answerable", "unanswerable")
    }
    if category_counts != {"answerable": 15, "unanswerable": 10}:
        raise ValueError(
            "The assignment benchmark requires exactly 15 answerable and 10 unanswerable questions; "
            f"found {category_counts}."
        )
    for row in rows:
        if not row["question"].strip():
            raise ValueError(f"{row['question_id']}: question is blank.")
        if row["category"].strip().lower() not in {"answerable", "unanswerable"}:
            raise ValueError(f"{row['question_id']}: category must be answerable or unanswerable.")
        if not row["expected_behavior"].strip():
            raise ValueError(f"{row['question_id']}: expected_behavior/rubric is blank.")
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--questions", type=Path, default=Path(__file__).with_name("questions_template.csv"))
    parser.add_argument("--documents", type=Path, default=ROOT / "data" / "documents")
    parser.add_argument("--output", type=Path, default=ROOT / "evaluation" / "results" / "benchmark_results.csv")
    parser.add_argument("--model", default="campusiq")
    args = parser.parse_args()

    rows = read_questions(args.questions)
    pdfs = sorted(args.documents.glob("*.pdf"))
    if not pdfs:
        raise SystemExit(f"No PDF files found in {args.documents}. Add authorized text-based PDFs first.")

    pages = []
    for pdf in pdfs:
        pages.extend(load_pdf(pdf))
    chunks = chunk_pages(pages)
    if not chunks:
        raise SystemExit("No extractable PDF text found. Scanned PDFs require OCR, not included here.")

    results = []
    for row in rows:
        result = answer_question(row["question"], chunks, model=args.model)
        citations = result["citations"]
        cited_pages = "; ".join(f"{item['source']}#p{item['page']}" for item in citations)
        expected_source = row["expected_source"].strip()
        expected_page = row["expected_page"].strip()
        expected_page_match = ""
        if expected_source and expected_page:
            expected_page_match = str(any(
                item["source"] == expected_source and str(item["page"]) == expected_page
                for item in citations
            ))
        results.append({
            "question_id": row["question_id"],
            "category": row["category"].strip().lower(),
            "abstained": str(result["abstained"]),
            "expected_page_cited": expected_page_match,
            "cited_pages": cited_pages,
            "answer": result["answer"],
            "manual_correct": "",
            "review_notes": "",
        })

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)

    answerable = [r for r in results if r["category"] == "answerable"]
    unanswerable = [r for r in results if r["category"] == "unanswerable"]
    coverage = sum(r["abstained"] == "False" for r in answerable) / len(answerable)
    abstention = sum(r["abstained"] == "True" for r in unanswerable) / len(unanswerable)
    page_checks = [r for r in results if r["expected_page_cited"]]
    page_match = (
        sum(r["expected_page_cited"] == "True" for r in page_checks) / len(page_checks)
        if page_checks else None
    )
    print(f"Questions evaluated: {len(results)}")
    print(f"Answerable coverage (not correctness): {coverage:.1%}")
    print(f"Unanswerable abstention rate: {abstention:.1%}")
    print(
        "Expected source-page citation hit rate: "
        + (f"{page_match:.1%}" if page_match is not None else "not measured (expected_source/page missing)")
    )
    print(f"Results written to: {args.output}")
    print("Review every answer and fill manual_correct/review_notes before reporting answer accuracy.")


if __name__ == "__main__":
    main()
