"""Petrophysicist Interviewer Guide (Streamlit) - Senior / Lead role.
Run with:  streamlit run interviewer_app.py
Everything you type is saved in 'interviewer_data.json' next to this file.
"""
import json, os
from datetime import datetime
from pathlib import Path
import streamlit as st

DATA_FILE = Path(__file__).parent / "interviewer_data.json"

# (question, [strong-answer signals], [red flags])
QUESTIONS = {
    "Technical": [
        ("Walk me through your end-to-end workflow for a new well, from data QC to net pay.",
         ["Starts with data QC, depth matching, environmental corrections", "Justifies Vsh, porosity and Sw model choices",
          "Calibrates to core/tests and states uncertainty"],
         ["Jumps straight to Archie", "No mention of QC or calibration"]),
        ("How would you evaluate a low-resistivity or laminated pay zone?",
         ["Names causes: laminations, conductive minerals, high Swirr", "Thomas-Stieber, NMR, image logs, triaxial resistivity",
          "Confirms with formation tester"],
         ["Dismisses zone on resistivity alone"]),
        ("How do you build a permeability and saturation-height model with limited core?",
         ["Rock typing (FZI, R35, MICP)", "NMR perm, tester mobility for validation", "FWL from pressure gradients, J-function"],
         ["Single poro-perm trend for all facies"]),
        ("How do you quantify and communicate uncertainty in your results?",
         ["Sensitivity or Monte Carlo, P10/P50/P90", "Identifies key drivers", "Recommends data to reduce risk"],
         ["Gives single deterministic number only"]),
        ("A customer says the software gives a wrong result. How do you troubleshoot?",
         ["Reproduces issue, checks units, curves, zones, parameters", "Separates user error from bug and escalates with evidence",
          "Follows up and documents"],
         ["Blames the user or the software without testing"]),
        ("How do you ensure interpretation consistency across a multi-well project?",
         ["Templates, log normalization, QC checklists", "Peer review and audit trail"],
         ["Relies on individual judgement per well"]),
        ("Where can machine learning help in petrophysics, and where is it risky?",
         ["Synthetic curves, facies, QC automation", "Physics-based validation, bias, explainability"],
         ["Treats ML as a black-box replacement"]),
    ],
    "Behavioral / Leadership": [
        ("Tell me about a workflow you developed or improved. What was the measurable impact?",
         ["Clear baseline, action, quantified result", "Rollout and documentation"], ["Vague, no numbers, no ownership"]),
        ("Describe a time a customer or colleague disagreed with your interpretation.",
         ["Listened, showed evidence, ran sensitivities", "Agreed on next data; stayed professional"], ["Defensive or dismissive"]),
        ("Tell me about mentoring or training someone on a petrophysical workflow.",
         ["Assessed level first", "Hands-on, follow-up support", "Observable growth"], ["No real mentoring examples"]),
        ("Tell me about a time you identified a technical or safety risk.",
         ["STAR structure", "Escalated and mitigated", "Lesson learned"], ["Ignored or hid risk"]),
        ("Describe working with sales, operations and engineering with competing priorities.",
         ["Understands each audience", "Translates results into business decisions"], ["Only talks jargon"]),
        ("How have you driven adoption of a new technology or digital tool?",
         ["Pilot, champions, training, measured results"], ["Mandated change with no buy-in"]),
    ],
}

# Questions the CANDIDATE is likely to ask at the end, with your prepared answers saved
CANDIDATE_QS = [
    "What does success look like in the first 6-12 months?",
    "Which software platforms and workflows does the team support most?",
    "What new technologies or digital initiatives are planned?",
    "How is the team structured and who would I work with day to day?",
    "What training and career development opportunities are there?",
    "What are the biggest challenges facing the team right now?",
    "What are the next steps and timeline for the hiring process?",
]

def load():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            DATA_FILE.rename(DATA_FILE.with_suffix(".bak"))
            st.warning("Saved file was damaged; a backup was kept (.bak) and a fresh file started.")
    return {"candidates": {}, "prepared_answers": {}, "custom_candidate_qs": []}

def save(d):
    tmp = DATA_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, DATA_FILE)

def interview_page(d):
    
    names = list(d["candidates"].keys())
    c1, c2 = st.columns([2, 1])
    new = c2.text_input("New candidate name")
    if c2.button("Add candidate") and new.strip():
        d["candidates"].setdefault(new.strip(), {"ratings": {}, "notes": {}, "overall": ""})
        save(d); st.rerun()
    if not names:
        st.info("Add a candidate on the right to begin. Scores and notes are saved per candidate.")
        return
    name = c1.selectbox("Candidate", names)
    cand = d["candidates"][name]
    cand.setdefault("ratings", {}); cand.setdefault("notes", {}); cand.setdefault("overall", "")

    cols = st.columns(len(QUESTIONS))
    for col, (section, qs) in zip(cols, QUESTIONS.items()):
      with col:
        st.subheader(section)
        for i, (q, good, bad) in enumerate(qs):
            with st.expander(q):
                st.markdown("**Listen for:**\n" + "\n".join(f"- {g}" for g in good))
                st.markdown("**Red flags:**\n" + "\n".join(f"- {b}" for b in bad))
                cand["ratings"][q] = st.slider("Rating (1-5)", 1, 5, cand["ratings"].get(q, 3), key=f"r_{name}_{section}_{i}")
                cand["notes"][q] = st.text_area("Notes", cand["notes"].get(q, ""), key=f"n_{name}_{section}_{i}", height=80)
    cand["overall"] = st.text_area("Overall impression / recommendation", cand["overall"], key=f"o_{name}")
    rated = [cand["ratings"][q] for s in QUESTIONS.values() for q, _, _ in s if q in cand["ratings"]]
    if st.button("Save", type="primary"):
        cand["saved_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        save(d); st.success("Saved.")
    if cand.get("saved_at"):
        st.caption(f"Last saved {cand['saved_at']}")
    if rated:
        st.metric(f"{name}: average", f"{sum(rated)/len(rated):.1f} / 5")

def candidate_page(d):
    st.header("Candidate's questions (end of interview)")
    st.caption("Prepare your answers ahead of time. Add your own questions below.")
    allq = CANDIDATE_QS + d["custom_candidate_qs"]
    for i, q in enumerate(allq):
        d["prepared_answers"][q] = st.text_area(q, d["prepared_answers"].get(q, ""), key=f"cq_{i}", height=90)
    extra = st.text_input("Add another question")
    if st.button("Add question") and extra.strip():
        d["custom_candidate_qs"].append(extra.strip()); save(d); st.rerun()
    if st.button("Save answers", type="primary"):
        save(d); st.success("Saved.")
    st.subheader("Also tell the candidate")
    st.markdown("- Next steps and timeline\n- Who they'll hear from\n- Thank them for their time")

def compare_page(d):
    st.header("Candidate summary")
    rows = []
    for n, c in d["candidates"].items():
        r = list(c.get("ratings", {}).values())
        rows.append({"Candidate": n, "Questions rated": len(r), "Average": round(sum(r)/len(r), 2) if r else None})
    if rows: st.table(rows)
    else: st.info("No candidates yet.")

def main():
    st.set_page_config(page_title="Petrophysicist Interviewer Guide", page_icon="🛢️", layout="wide")
    st.title("🛢️ Petrophysicist Interviewer Guide")
    d = load()
    t1, t2, t3 = st.tabs(["Run an interview", "Candidate's questions", "Summary"])
    with t1: interview_page(d)
    with t2: candidate_page(d)
    with t3: compare_page(d)
    st.caption(f"Data saved to: {DATA_FILE}")

if __name__ == "__main__":
    main()
