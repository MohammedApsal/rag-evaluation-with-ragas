"""Browse stored HR policy evaluation results without calling an LLM."""
import csv
import io
import json
from html import escape
from pathlib import Path

import streamlit as st

APP = Path(__file__).resolve().parent
DATA = APP.parent / "evaluation_metrics"
SOURCE = "https://github.com/MohammedApsal/rag-evaluation-with-ragas/tree/main/evaluation_metrics"
METRICS = {
    "faithfulness": ("Faithfulness", "Claims supported by the retrieved text"),
    "context_precision": ("Context precision", "How well relevant passages rank"),
    "context_recall": ("Context recall", "Reference facts covered by retrieval"),
    "response_relevancy": ("Response relevancy", "How directly answers address the question"),
}
CATEGORIES = {
    "direct": "Direct",
    "paraphrase": "Paraphrase",
    "multi_detail": "Multi-detail",
    "boundary": "Boundary",
    "cross_policy": "Cross-policy",
}


def read(name):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def percent(score):
    return f"{score * 100:.1f}".removesuffix(".0") + "%"


def export_csv(results):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["category", "cases", *METRICS])
    writer.writerow(["overall", results["total_cases"], *[results["overall"][m] for m in METRICS]])
    for key, row in results["by_category"].items():
        writer.writerow([key, row["cases"], *[row[m] for m in METRICS]])
    return output.getvalue()


def cards(items):
    elements = []
    for title, value, hint, score in items:
        elements.append(f"""
          <div class="eval-card">
            <div class="label">{escape(title)}</div>
            <div class="score">{escape(value)}</div>
            <div class="hint">{escape(hint)}</div>
            <div class="track"><div class="fill" style="width:{100 * score}%"></div></div>
          </div>""")
    st.html('<div class="eval-cards">' + "".join(elements) + "</div>")


def matrix(title, columns, rows, selected=None):
    cells = ['<div class="col row-name">Question type</div>']
    cells.extend(f'<div class="col">{escape(label)}</div>' for label in columns)
    for label, values in rows:
        focus = "focus" if label == selected else ""
        cells.append(f'<div class="row-name {focus}">{escape(label)}</div>')
        for value in values:
            if isinstance(value, str):
                cells.append(f'<div class="col">{escape(value)}</div>')
                continue
            # A fixed scale keeps the same score comparable across views.
            if value < 0.5:
                colors = "#fff0d9", "#893f0a"
            elif value < 0.8:
                colors = "#e3f3ed", "#174a44"
            elif value < 0.9:
                colors = "#a9e0d3", "#123e35"
            elif value < 0.95:
                colors = "#50b9a5", "#092f2c"
            else:
                colors = "#08776c", "#ffffff"
            cells.append(f'<div class="cell" style="background:{colors[0]};color:{colors[1]}">'
                         f'{percent(value)}</div>')
    layout = f"1.14fr repeat({len(columns)},1fr)"
    st.html(f"""
      <section class="eval-chart">
        <div class="eval-heading">{escape(title)}</div>
        <div class="grid-wrap">
          <div class="matrix" style="grid-template-columns:{layout}">{"".join(cells)}</div>
        </div>
        <div class="eval-foot">Darker teal indicates a higher score. Amber marks scores below 50%.</div>
      </section>""")


def note(title, body):
    st.html(f'<div class="eval-note"><b>{escape(title)}</b>{escape(body)}</div>')


def render_quality(results):
    categories = results["by_category"]
    names = {"overall": f"All questions · {results['total_cases']} cases"}
    names.update({k: f"{label} · {categories[k]['cases']} cases" for k, label in CATEGORIES.items()})
    select, download = st.columns([3, 1], vertical_alignment="bottom")
    with select:
        key = st.selectbox("Question type", list(names), format_func=names.get, label_visibility="collapsed")
    with download:
        st.download_button("Export scores", export_csv(results), "ragas_scores.csv",
                           "text/csv", icon=":material/download:", width="stretch",
                           help="Download overall and category scores as a CSV file.")
    scores = results["overall"] if key == "overall" else categories[key]
    cards([(label, percent(scores[m]), hint, scores[m]) for m, (label, hint) in METRICS.items()])
    rows = [(CATEGORIES[k], [str(row["cases"]), *[row[m] for m in METRICS]])
            for k, row in categories.items()]
    matrix("Scores by question type", ["Cases", *[v[0] for v in METRICS.values()]],
           rows, CATEGORIES.get(key))
    if key in ("overall", "cross_policy"):
        diagnostic = read("ragas_diagnostics")
        probe = diagnostic["chunking_probe"]
        split = probe["split_relevant_contexts"]["context_precision"]
        joined = probe["combined_relevant_context"]["context_precision"]
        note("Why did cross-policy precision score zero?",
             f"In a separate test, combining evidence from two policies into one passage raised "
             f"context precision from {percent(split)} to about {percent(joined)}. "
             "The score was sensitive to how the evidence was split, even when both policies were available.")
    else:
        lowest = min(METRICS, key=scores.get)
        gap = (scores[lowest] - results["overall"][lowest]) * 100
        note(f"{CATEGORIES[key]} questions",
             f"The lowest score was {METRICS[lowest][0].lower()} at {percent(scores[lowest])}. "
             f"The difference from the overall score for that metric was {gap:+.1f} percentage points.")


def render_retrieval():
    data = read("retrieval_results")
    st.html(f'<div class="eval-heading">Policy retrieval · {data["total_cases"]} cases</div>')
    cards([
        ("Hit at 1", percent(data["hit_at_1"]), "A relevant policy ranked first", data["hit_at_1"]),
        ("Hit at 3", percent(data["hit_at_3"]), "A relevant policy appeared in the top three", data["hit_at_3"]),
        ("Mean reciprocal rank", f'{data["mrr"]:.3f}', "Average inverse rank of the first hit", data["mrr"]),
        ("Policy recall at 3", percent(data["required_policy_recall_at_3"]),
         "Share of required policies in the top three", data["required_policy_recall_at_3"]),
    ])
    note("How much did the next two results add?",
         f"Looking at three results instead of one increased the hit rate by "
         f"{100 * (data['hit_at_3'] - data['hit_at_1']):.1f} percentage points. "
         "These checks compare policy IDs. The answer quality tab measures the text returned to the user.")
    probe = read("ragas_diagnostics")["cross_policy_context_precision_probe"]
    st.markdown("#### Cross-policy diagnostic")
    st.write(f"In {probe['total_cases']} separate tests with the evidence split across passages, "
             f"average RAGAS context precision was {percent(probe['average_context_precision'])}. "
             "This helps explain why a query can retrieve the expected policies and still receive a low precision score.")


def render_behavior():
    dev = read("behavioral_dev_results")
    holdout = read("behavioral_holdout_results")
    judge = read("behavioral_judge_validation")
    retry = read("reliability_results")
    before = retry["before_retry_guardrail"]
    after = retry["after_retry_guardrail"]
    cards([
        ("Development", f"{dev['passed']}/{dev['total_cases']}", "Behavioral cases passed", dev["overall_pass_rate"]),
        ("Holdout", f"{holdout['passed']}/{holdout['total_cases']}", "Unseen cases passed", holdout["overall_pass_rate"]),
        ("Judge agreement", f"{judge['correct_judgments']}/{judge['total_control_cases']}",
         "Correct decisions on control cases", judge["agreement_rate"]),
        ("With retry", percent(after["non_empty_response_rate"]),
         f"Non-empty answers in {after['total_runs']} runs", after["non_empty_response_rate"]),
    ])
    rows = []
    for name, item in dev["by_category"].items():
        test = holdout["by_category"][name]
        rows.append((name.replace("_", " ").capitalize(),
                     [str(item["total"]), item["pass_rate"], str(test["total"]), test["pass_rate"]]))
    matrix("Behavioral tests", ["Dev cases", "Dev pass rate", "Holdout cases", "Holdout pass rate"], rows)
    note("What changed after adding a retry?",
         f"On the remote-work probation question, the system returned a non-empty answer in "
         f"{before['non_empty_responses']} of {before['total_runs']} runs before the change and "
         f"{after['non_empty_responses']} of {after['total_runs']} runs afterward. "
         "This test measured whether an answer appeared. It did not score its correctness.")


st.set_page_config(page_title="RAGAS · PDF evaluation", page_icon=":material/analytics:", layout="wide")
st.html(APP / "dashboard.css")
st.html("""
    <div class="eval-brand"><span class="mark"><i></i><i></i><i></i></span>RAGAS &nbsp;/&nbsp; EVALUATION LAB</div>
    <h1 class="eval-title">Document Q&amp;A</h1>
""")
workspace = st.radio("Workspace", ["Live PDF", "Saved HR benchmarks"],
                     horizontal=True, label_visibility="collapsed")
if workspace != "Saved HR benchmarks":
    from live import render_live

    render_live()
    st.stop()

st.html('<div class="eval-sub">Saved HR policy results using GPT-OSS 20B and MiniLM retrieval.</div>')
quality, retrieval, behavior = st.tabs(["Answer quality", "Retrieval", "Behavior & reliability"])
with quality:
    render_quality(read("ragas_results"))
with retrieval:
    render_retrieval()
with behavior:
    render_behavior()
with st.expander("Data sources and methodology"):
    st.write("The dashboard reads seven saved JSON files. Each tab reports a separate test set. "
             "The overall RAGAS scores come directly from the recorded run. Percentages are rounded "
             "to one decimal place. Category scores summarize small groups of questions.")
    st.write("The pipeline retrieves three policy passages with all-MiniLM-L6-v2, generates an answer "
             "using GPT-OSS 20B and uses Gemini for evaluation. Viewing these results makes no model calls.")
    st.markdown(f"[View the evaluation files]({SOURCE}) · "
                "[Original project by Yaswanth Ghanta](https://github.com/YaswanthGhanta/rag-evaluation-with-ragas)")

