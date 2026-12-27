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
    for path in paths:
        all_pages.extend(load_pdf(path))
    st.session_state.chunks = chunk_pages(all_pages)
    st.success(f"Indexed {len(paths)} PDF(s), {len(all_pages)} text page(s), {len(st.session_state.chunks)} chunk(s).")
question = st.text_input("Ask a question about your indexed university documents")
if st.button("Ask CampusIQ", type="primary", disabled=not question.strip()):
    if not st.session_state.chunks:
        st.warning("No document evidence is indexed. Add PDFs and select Index local PDFs first.")
    else:
        with st.spinner("Retrieving evidence and generating a grounded answer..."):
            result = answer_question(question, st.session_state.chunks)
        st.markdown("### Answer")
        st.write(result["answer"])
        if result["citations"]:
            st.markdown("### Retrieved source pages")
            for item in result["citations"]:
                st.write(f"- {item['source']} · page {item['page']} · retrieval score {item['score']}")
        if result["abstained"]:
            st.caption("CampusIQ abstained because retrieved evidence did not meet the configured threshold.")
st.caption("Prototype limitation: lexical retrieval is used initially; embedding-based retrieval and calibrated thresholds require evaluation.")
