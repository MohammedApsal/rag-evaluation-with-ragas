"""Extractive PDF answers and local Ragas scoring."""
import asyncio
import math
import os
import re
import threading
from collections import Counter
from dataclasses import dataclass

import pypdfium2 as pdfium
from nltk.stem import PorterStemmer

os.environ["RAGAS_DO_NOT_TRACK"] = "true"
os.environ["HF_HUB_OFFLINE"] = "1"

# Serialize native PDFium calls across Streamlit sessions.
PDF_LOCK = threading.Lock()
STEMMER = PorterStemmer()
STOP = set("""
a an the to from of and be by in on at for under with about that this which it its
have had has there their your my our they you we i he she is was are were been so as if
can could may might should would will shall do does did me please tell give explain
much many how when where what why who whom according document pdf file say says
""".split())


@dataclass(frozen=True)
class Passage:
    page: int
    text: str
    context: str
    terms: list[str]


def terms(text):
    return [STEMMER.stem(word) for word in re.findall(r"\w+", text.casefold())
            if word not in STOP and len(word) <= 70]


def extract_pages(data):
    if len(data) > 10 * 1024 * 1024:
        raise ValueError("Choose a PDF up to 10 MB.")
    if b"%PDF-" not in data[:1024]:
        raise ValueError("Choose a valid, text-based PDF.")
    pages = []
    size = 0
    try:
        with PDF_LOCK, pdfium.PdfDocument(data) as document:
            if len(document) > 100:
                raise ValueError("Choose a PDF with at most 100 pages.")
            for page in document:
                try:
                    text = page.get_textpage()
                    try:
                        size += text.count_chars()
                        if size > 400_000:
                            raise ValueError("This PDF has too much text. Try a shorter section.")
                        pages.append(text.get_text_bounded())
                    finally:
                        text.close()
                finally:
                    page.close()
    except (pdfium.PdfiumError, OSError, RuntimeError) as exc:
        raise ValueError("Unable to open this PDF. Try an unlocked copy with selectable text.") from exc
    if not any(page.strip() for page in pages):
        raise ValueError("No text found. Scanned pages need OCR before upload.")
    return pages


def passages_from_pages(pages):
    passages = []
    for page_num, raw in enumerate(pages, 1):
        blocks = []
        for line in [line.strip() for line in raw.splitlines() if line.strip()]:
            if blocks and len(blocks[-1]) > 36 and not blocks[-1].endswith((".", "!", "?", ":")):
                blocks[-1] += " " + line
            else:
                blocks.append(line)
        sentences = []
        for block in blocks:
            for sentence in re.split(r"(?<=[.!?])\s+", block):
                while len(sentence) > 640:
                    cut = sentence.rfind(" ", 240, 640)
                    if cut < 0:
                        cut = 640
                    sentences.append(sentence[:cut])
                    sentence = sentence[cut:].strip()
                sentences.append(sentence)
        for i, sentence in enumerate(sentences):
            if len(sentence.split()) < 3:
                continue
            context = " ".join(sentences[max(0, i - 1):i + 2])
            passages.append(Passage(page_num, sentence, context, terms(sentence)))
    if not passages:
        raise ValueError("No readable passages found. Try a text-based PDF with complete sentences.")
    return passages


def retrieve(passages, question):
    """Use BM25 with a coverage boost to find up to three distinct extracts."""
    query = set(terms(question))
    if not query:
        raise ValueError("Please include a topic or a specific term from the document.")
    size = len(passages)
    frequency = Counter(term for p in passages for term in query.intersection(p.terms))
    weights = {term: math.log(1 + (size - count + 0.5) / (count + 0.5))
               for term, count in frequency.items()}
    mean_length = max(1, sum(len(p.terms) for p in passages) / size)
    ranked = []
    for passage in passages:
        matches = query.intersection(passage.terms)
        if not matches:
            continue
        counts = Counter(passage.terms)
        penalty = 1.5 * (0.25 + 0.75 * len(passage.terms) / mean_length)
        score = sum(weights[t] * counts[t] * 2.5 / (counts[t] + penalty) for t in matches)
        ranked.append((score * (1 + len(matches) / len(query)), passage))
    ranked.sort(key=lambda item: item[0], reverse=True)
    sources = []
    answers = []
    missing = query.copy()
    for score, passage in ranked:
        if any(p.text == passage.text for p in sources):
            continue
        sources.append(passage)
        if missing.intersection(passage.terms) and score >= ranked[0][0] * .25:
            answers.append(passage)
            missing.difference_update(passage.terms)
        if len(sources) == 3:
            break
    if len(missing) > len(query) * .65:
        answers = []
    return sources, answers


async def evaluate(question, sources, answers, reference, expected_pages):
    from ragas import SingleTurnSample
    from ragas.metrics.collections import QuotedSpansAlignment, RougeScore

    contexts = [p.context for p in sources]
    answer = " ".join(p.text for p in answers)
    scores = {}
    if answers:
        # Normalize internal quotation marks before scoring the quoted extracts.
        punctuation = str.maketrans({c: " " for c in "\"'‘’“”\x60´„‟"})
        quotes = " ".join('"' + p.text.translate(punctuation) + '"' for p in answers)
        alignment = await QuotedSpansAlignment(min_span_words=1).ascore(
            response=quotes, retrieved_contexts=[c.translate(punctuation) for c in contexts])
        scores["Quote alignment"] = alignment.value
        query = " ".join(dict.fromkeys(terms(question)))
        if re.search("[a-z0-9]", query):
            recall = RougeScore(rouge_type="rouge1", mode="recall")
            for label, text in [("Question coverage", answer), ("Retrieval coverage", " ".join(contexts))]:
                result = await recall.ascore(reference=query, response=" ".join(terms(text)))
                scores[label] = result.value
        if reference:
            result = await RougeScore(rouge_type="rougeL", mode="fmeasure").ascore(
                reference=reference, response=answer)
            scores["Reference F1"] = result.value

    if expected_pages and sources:
        from ragas.metrics import IDBasedContextPrecision, IDBasedContextRecall
        sample = SingleTurnSample(retrieved_context_ids=sorted({p.page for p in sources}),
                                  reference_context_ids=expected_pages)
        scores["Page precision"] = await IDBasedContextPrecision().single_turn_ascore(sample)
        scores["Page recall"] = await IDBasedContextRecall().single_turn_ascore(sample)
    return scores


def ask(passages, question, reference="", expected_pages=None):
    sources, answers = retrieve(passages, question)
    scores = asyncio.run(evaluate(question, sources, answers, reference, expected_pages)) if sources else {}
    return {"question": question, "sources": sources, "answers": answers, "scores": scores}

