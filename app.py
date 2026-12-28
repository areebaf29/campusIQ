"""Streamlit interface for the CampusIQ local RAG prototype."""
from pathlib import Path
import streamlit as st

from campusiq.pdf_loader import load_pdf
from campusiq.chunker import chunk_pages
from campusiq.answer import answer_question

DOCS = Path("data/documents")
st.set_page_config(page_title="CampusIQ", page_icon="🎓", layout="wide")
st.title("CampusIQ")
st.caption("Local-first university knowledge assistant · evidence-grounded prototype")
st.info("Add authorized university PDFs to data/documents. Documents remain local and are excluded from Git.")

if "chunks" not in st.session_state:
    st.session_state.chunks = []

if st.button("Index local PDFs"):
    paths = sorted(DOCS.glob("*.pdf"))
    all_pages = []
    errors = []
    for path in paths:
        try:
            all_pages.extend(load_pdf(path))
        except Exception as exc:
            errors.append(f"{path.name}: {exc}")
    st.session_state.chunks = chunk_pages(all_pages)
    st.success(
        f"Indexed {len(paths) - len(errors)} readable PDF(s), "
        f"{len(all_pages)} text page(s), {len(st.session_state.chunks)} chunk(s)."
    )
    for error in errors:
        st.error(f"Could not read PDF — {error}")
    if not st.session_state.chunks:
        st.warning("No extractable text found. Scanned/image-only PDFs need OCR, which is not included in this prototype.")

question = st.text_input("Ask a question about your indexed university documents")
if st.button("Ask CampusIQ", type="primary", disabled=not question.strip()):
    if not st.session_state.chunks:
        st.warning("No document evidence is indexed. Add PDFs and select Index local PDFs first.")
    else:
        try:
            with st.spinner("Retrieving evidence and generating a grounded answer..."):
                result = answer_question(question, st.session_state.chunks)
            st.markdown("### Answer")
            st.write(result["answer"])
            if result["citations"]:
                st.markdown("### Retrieved evidence cited by the model")
                st.caption(
                    "These page references are checked against retrieved source IDs. "
                    "Citation provenance is validated; semantic entailment is not automatically proven. "
                    "Review the excerpts before relying on an answer."
                )
                for item in result["evidence"]:
                    with st.expander(f"{item['source']} · page {item['page']} · {item['evidence_id']}"):
                        st.write(item["text"])
            if result["abstained"]:
                st.warning("CampusIQ abstained: evidence was insufficient or the response failed citation validation.")
        except Exception as exc:
            st.error(f"CampusIQ could not complete the request: {exc}")

st.caption(
    "Prototype limitations: lexical retrieval; no OCR for scanned PDFs; "
    "citation provenance checks do not establish semantic entailment. "
    "Retrieval thresholds must be calibrated on the assignment benchmark."
)
