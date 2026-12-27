"""Interactive PDF workspace. Keep uploaded text in the current session only."""
from html import escape
from pathlib import Path

import streamlit as st

from pdf_qa import ask, extract_pages, passages_from_pages

SAMPLE = Path(__file__).with_name("sample.pdf")
HINTS = {
    "Quote alignment": "Quotes found in the sources",
    "Question coverage": "Question terms in the answer",
    "Retrieval coverage": "Question terms in the sources",
    "Reference F1": "ROUGE-L vs. expected answer",
    "Page precision": "Retrieved pages marked relevant",
    "Page recall": "Expected pages retrieved",
}


def reset_document():
    for key in ("pdf_index", "pdf_result", "sample_active", "pdf_question", "pdf_reference", "pdf_expected"):
        st.session_state.pop(key, None)


def load_sample():
    reset_document()
    st.session_state.sample_active = True


def render_result(result):
    st.html(f'<div class="eval-heading">{escape(result["question"])}</div>')
    if result["answers"]:
        quotes = "".join(
            f'<div class="extract"><div class="page">Page {p.page}</div>“{escape(p.text)}”</div>'
            for p in result["answers"]
        )
        st.html(f'<div class="eval-note">{quotes}</div>')
    else:
        st.warning("Too little matching evidence for an answer. Try a specific phrase from the PDF.")
    if result["scores"]:
        st.html('<div class="eval-heading">Live RAGAS scores</div>')
        cards = []
        for label, value in result["scores"].items():
            cards.append(f"""
                <div class="eval-card">
                  <div class="label">{label}</div><div class="score">{value:.1%}</div>
                  <div class="hint">{HINTS[label]}</div>
                  <div class="track"><div class="fill" style="width:{value * 100}%"></div></div>
                </div>""")
        st.html('<div class="live-scores">' + "".join(cards) + '</div>')
        st.caption("Exact quotes usually score 100% alignment. Check the cited passages for relevance and missing conditions.")
    if result["sources"]:
        with st.expander(f"Retrieved passages ({len(result['sources'])})"):
            for rank, source in enumerate(result["sources"], start=1):
                st.markdown(f"**{rank} · Page {source.page}**")
                st.html(f'<div class="passage">{escape(source.context)}</div>')


def render_live():
    state = st.session_state
    st.html('<div class="eval-sub">Ask a question to see quoted answers, page citations and live RAGAS scores.</div>')
    upload = st.file_uploader("Upload a PDF", type=["pdf"], key="pdf_file",
                              on_change=reset_document, label_visibility="collapsed")
    sample = state.get("sample_active", False)
    if not upload and not sample:
        reset_document()
        st.caption("Text-based PDF · Up to 10 MB, 100 pages and 400,000 characters. Use documents you can share with this server.")
        with st.container(border=True):
            left, right = st.columns([2.4, 1], vertical_alignment="center")
            with left:
                st.html('<div class="eval-heading">Try the sample handbook</div>'
                        '<div class="eval-sub">Explore leave, remote work and travel expenses in a two-page PDF.</div>')
            with right:
                st.button("Use sample PDF", icon=":material/description:", width="stretch", on_click=load_sample)
    if sample or upload:
        if "pdf_index" not in state:
            try:
                with st.spinner("Reading PDF text…"):
                    if upload and upload.size > 10 * 1024 * 1024:
                        raise ValueError("Choose a PDF up to 10 MB.")
                    data = SAMPLE.read_bytes() if sample else upload.getvalue()
                    pages = extract_pages(data)
                    state.pdf_index = (len(pages), passages_from_pages(pages))
            except ValueError as exc:
                st.error(str(exc))
                return
        page_count, passages = state.pdf_index
        if sample:
            left, right = st.columns([3, 1], vertical_alignment="center")
            left.download_button("Sample handbook · 2 pages", SAMPLE.read_bytes(), "sample.pdf",
                                 "application/pdf", icon=":material/download:", type="tertiary")
            right.button("Close sample", on_click=reset_document, width="stretch")
        else:
            st.caption(f"{page_count} pages processed · {len(passages):,} searchable passages")
        with st.form("ask_pdf"):
            question = st.text_input("Ask about this document", key="pdf_question",
                                     value="How many days of annual leave do employees receive?" if sample else "",
                                     placeholder="Ask a specific question using terms from your PDF", max_chars=500)
            with st.expander("Optional reference answer and source pages"):
                reference = st.text_input("Expected answer", max_chars=1200, key="pdf_reference",
                                          placeholder="For ROUGE-L similarity")
                expected = st.multiselect("Expected PDF pages", range(1, page_count + 1),
                                          key="pdf_expected", placeholder="For page precision and recall")
            submitted = st.form_submit_button("Ask & evaluate", icon=":material/search:", type="primary")
        if submitted:
            state.pop("pdf_result", None)
            try:
                with st.spinner("Finding passages and scoring with RAGAS…"):
                    state.pdf_result = ask(passages, question.strip(), reference.strip(), expected)
            except ValueError as exc:
                st.warning(str(exc))
        if "pdf_result" in state:
            render_result(state.pdf_result)
    with st.expander("How live evaluation works"):
        st.write("The app extracts selectable text on the Streamlit server and ranks sentences by keyword matching "
                 "with BM25 and a coverage bonus. It selects up to three excerpts and shows their PDF page numbers. "
                 "English text works best. Scanned images, complex layouts and questions requiring inference may need manual review.")
        st.write("RAGAS checks quoted spans against the retrieved passages. Question and retrieval coverage use "
                 "ROUGE-1 recall on stemmed, filtered question terms against the answer and passages respectively. "
                 "These measure word overlap, not factual correctness.")
        st.write("Provide an expected answer for ROUGE-L F1 or mark relevant pages for RAGAS ID-based context "
                 "precision and recall. These references only affect scoring. They never guide retrieval.")
        st.write("Your PDF is processed in this session without third-party model calls. "
                 "The saved HR benchmarks use separate, previously recorded model evaluations.")

