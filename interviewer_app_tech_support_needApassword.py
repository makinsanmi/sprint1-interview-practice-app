"""Petrophysicist Interviewer Guide - Technical Support & Sales (Streamlit) - Senior / Lead role.
Run with:  streamlit run interviewer_app_tech_support_needApassword.py
Everything you type is saved in 'interviewer_data_tech_support.json' next to this file.
"""
import hashlib, hmac, json, os, secrets, time
from datetime import datetime
from pathlib import Path
import streamlit as st

DATA_FILE = Path(__file__).parent / "interviewer_data_tech_support.json"

# (question, [strong-answer signals], [red flags])
QUESTIONS = {
    "Technical": [
        ("How do you support sales and service delivery technically, from enquiry to job completion?",
         ["Clarifies customer's objective and well data early", "Matches service to the problem, states limits honestly",
          "Stays involved through execution and post-job evaluation"],
         ["Only engages after the sale", "Overpromises on capability"]),
        ("Walk me through how you would help develop a technical job design for a product line.",
         ["Defines objectives, data needs, tool selection", "Considers hole conditions, fluids, lithology, risks",
          "Contingencies and acceptance criteria"],
         ["Generic design with no well-specific inputs"]),
        ("How would you work with a design or technical engineer to optimise a design?",
         ["Shares petrophysical constraints and sensitivities", "Trade-offs between cost, data quality and risk",
          "Documents decisions"],
         ["Works in isolation or defers all decisions"]),
        ("Where would you apply a new, cost-effective technique, and how would you prove its value?",
         ["Names a specific technique and problem it solves", "Pilot or case-study with measurable benefit",
          "Cost-benefit awareness"],
         ["Technology for its own sake"]),
        ("A real-time job shows unexpected data or a tool problem. How do you respond?",
         ["Safe first; stabilises and QC's data", "Rapid root-cause: tool, environment, procedure",
          "Communicates with client and ops, then investigates and records lessons"],
         ["Panics, or delays communication"]),
        ("How would you evaluate the technical viability of a tender in your area?",
         ["Reads requirements vs capability gaps", "Flags risks, assumptions, exclusions",
          "Estimates effort and compares to competitors"],
         ["Accepts all requirements without checking"]),
        ("How do you assess a competitor's technical offering?",
         ["Public papers, specs, case histories", "Honest strengths and weaknesses",
          "Positions our differentiators with evidence"],
         ["Dismisses competition or relies on rumour"]),
        ("What value-added products or services could you add around core petrophysical deliverables?",
         ["Integrated interpretation, digital delivery, QC/automation", "Training, real-time support",
          "Linked to customer pain points"],
         ["No customer-driven ideas"]),
    ],
    "Behavioral / Leadership": [
        ("Tell me about a time you supported a sales opportunity with technical input.",
         ["Understood customer need", "Clear technical message", "Outcome and learning"], ["No concrete example"]),
        ("Describe responding to an incident or failed job. What did you learn?",
         ["Ownership under pressure", "Structured investigation", "Preventive action"], ["Blames others"]),
        ("How do you stay current on new technologies?",
         ["Journals, conferences, vendor and peer networks", "Applies learning to work"], ["Passive or outdated"]),
        ("Tell me about a technical paper or presentation you wrote or reviewed.",
         ["Topic, venue, own contribution", "Peer-review mindset", "Impact on customers or colleagues"], ["Can't explain own role"]),
        ("How active are you in technical societies (SPWLA, SPE, etc.), and what did it bring?",
         ["Specific roles/events", "Networking turned into business or ideas"], ["Name-only membership"]),
        ("Tell me about disagreeing with a customer or colleague on a technical approach.",
         ["Listens, uses evidence", "Reaches agreement, keeps relationship"], ["Defensive or dismissive"]),
    ],
}

# Questions the CANDIDATE is likely to ask at the end, with your prepared answers saved
CANDIDATE_QS = [
    "What does success look like in the first 6-12 months?",
    "How closely will I work with sales, product lines and design engineers?",
    "How much travel or field/real-time support is expected?",
    "What support exists for publishing papers and society participation?",
    "Which new technologies or product lines are a priority?",
    "Who are the main competitors and where do we differentiate?",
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


# ---------------------------------------------------------------- Security guard
# Password lock: first run asks you to create a password; after that it is
# required every time the app is opened. Only a salted hash is stored (never
# the password itself) in 'access_lock.json'. After 5 wrong tries the app
# locks for 5 minutes.
LOCK_FILE = Path(__file__).parent / "access_lock.json"
MAX_TRIES, LOCKOUT_SECONDS, MIN_LEN = 5, 300, 8

def _hash(pw, salt):
    return hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), bytes.fromhex(salt), 200_000).hex()

def _read_lock():
    try:
        return json.loads(LOCK_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None

def _write_lock(cfg):
    tmp = LOCK_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(cfg), encoding="utf-8")
    os.replace(tmp, LOCK_FILE)

def require_login():
    """Stops the app until the correct password is entered."""
    if st.session_state.get("authed"):
        return
    cfg = _read_lock()
    st.subheader("🔒 Interviewer access")
    if not cfg or "hash" not in cfg:
        st.info("First time: create a password to protect candidate data. Keep it safe - it cannot be recovered.")
        p1 = st.text_input("New password (min 8 characters)", type="password")
        p2 = st.text_input("Confirm password", type="password")
        if st.button("Set password", type="primary"):
            if len(p1) < MIN_LEN:
                st.error(f"Password must be at least {MIN_LEN} characters.")
            elif p1 != p2:
                st.error("Passwords do not match.")
            else:
                salt = secrets.token_hex(16)
                _write_lock({"salt": salt, "hash": _hash(p1, salt), "fails": 0, "locked_until": 0})
                st.session_state["authed"] = True
                st.rerun()
        st.stop()
    wait = int(cfg.get("locked_until", 0) - time.time())
    if wait > 0:
        st.error(f"Too many wrong attempts. Try again in {wait // 60 + 1} minute(s).")
        st.stop()
    pw = st.text_input("Password", type="password")
    if st.button("Unlock", type="primary"):
        if hmac.compare_digest(_hash(pw, cfg["salt"]), cfg["hash"]):
            cfg["fails"], cfg["locked_until"] = 0, 0
            _write_lock(cfg)
            st.session_state["authed"] = True
            st.rerun()
        cfg["fails"] = cfg.get("fails", 0) + 1
        if cfg["fails"] >= MAX_TRIES:
            cfg["fails"], cfg["locked_until"] = 0, time.time() + LOCKOUT_SECONDS
            st.error("Too many wrong attempts. Locked for 5 minutes.")
        else:
            st.error(f"Wrong password. {MAX_TRIES - cfg['fails']} attempt(s) left.")
        _write_lock(cfg)
    st.stop()

def main():
    st.set_page_config(page_title="Petrophysicist Interviewer Guide - Technical Support & Sales", page_icon="🛢️", layout="wide")
    st.title("🛢️ Petrophysicist Interviewer Guide - Technical Support & Sales")
    require_login()
    if st.sidebar.button("🔒 Lock now"):
        st.session_state["authed"] = False
        st.rerun()
    d = load()
    t1, t2, t3 = st.tabs(["Run an interview", "Candidate's questions", "Summary"])
    with t1: interview_page(d)
    with t2: candidate_page(d)
    with t3: compare_page(d)
    st.caption(f"Data saved to: {DATA_FILE}")

if __name__ == "__main__":
    main()
