"""
app.py
------
AI Interview Bot — Production-Ready, Full 4-Phase Streamlit Application.

Phases:
  🔐 Login           — streamlit-authenticator
  1. Resume Screening — upload, domain detect, skill extract, resume score
  2. Aptitude Test    — 5 quantitative + logical MCQs
  3. Technical Round  — domain-based Q&A + voice + follow-ups
  4. HR Round         — behavioral questions + sentiment analysis
  Final Dashboard     — radar/bar charts + Supabase results storage
"""

import os
import json
import random
import time
import streamlit as st
import streamlit.components.v1 as components

# ── Page config (MUST be first) ───────────────────────────────────────────────
st.set_page_config(
    page_title="AI Interview Bot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "style.css")
    with open(css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# ── Module imports ────────────────────────────────────────────────────────────
from auth import render_login, render_logout, current_user, current_name, is_authenticated
from resume_parser import parse_resume
from domain_detector import detect_domain, domain_label, experience_level
from mcq_generator import generate_aptitude_mcqs, generate_domain_mcqs
from question_generator import generate_questions, generate_followup_question
from evaluator import score_with_detail
from hr_questions import HR_QUESTIONS, evaluate_hr_answer
from voice import voice_available, speak, listen
from database import is_connected, save_interview, fetch_interview_history
from utils.scoring import (
    weighted_overall, overall_label, tech_avg, hr_avg,
    aptitude_pct, generate_strengths, generate_improvements, score_label
)
from utils.helpers import (
    score_bar, verdict_card, chat_q, chat_a, chat_followup,
    metric_card, skill_chips, grad_divider
)

_QUESTIONS_DIR = os.path.join(os.path.dirname(__file__), "data", "questions")


def _load_domain_questions(domain: str) -> list:
    """Load domain Q&A from JSON file; fall back to question_generator if missing."""
    fname = f"{domain}.json" if domain != "general" else None
    if fname:
        path = os.path.join(_QUESTIONS_DIR, fname)
        try:
            with open(path, encoding="utf-8") as f:
                rows = json.load(f)
            # Normalize to match question_generator format
            normalized = []
            for r in rows:
                normalized.append({
                    "question":     r.get("question", ""),
                    "ideal_answer": r.get("ideal_answer", ""),
                    "skill":        r.get("skill", domain),
                })
            return normalized
        except Exception:
            pass
    # Fallback to in-memory question_generator
    return generate_questions([], num_questions=6)




# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════════════════
DEFAULTS = {
    "phase": "screening",
    "resume_data": None,
    "domain": "general",
    "domain_scores": {},
    "exp_level": "Fresher",
    # Aptitude
    "apt_questions": [],
    "apt_answers": {},
    "apt_submitted": False,
    "apt_correct": 0,
    # Technical
    "tech_questions": [],
    "tech_current": 0,
    "tech_results": [],
    "expecting_followup": False,
    "tech_followup_q": None,
    "voice_transcript": "",
    # HR
    "hr_current": 0,
    "hr_results": [],
    # Voice
    "voice_status": None,
    "_last_spoken_idx": -1,
    # DB
    "_interview_saved": False,
}

for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ══════════════════════════════════════════════════════════════════════════════
# ─── AUTHENTICATION GATE ──────────────────────────────────────────────────────
# ══════════════════════════════════════════════════════════════════════════════
if not is_authenticated():
    # Centre the login form
    st.markdown('<div class="login-logo">🤖 AI Interview Bot</div>', unsafe_allow_html=True)
    st.markdown(
        '<p style="text-align:center;color:#6b7280;margin-bottom:2rem">'
        'Production-ready multi-phase interview simulation</p>',
        unsafe_allow_html=True,
    )
    _, col, _ = st.columns([1, 1.2, 1])
    with col:
        render_login()
    st.markdown(
        '<p style="text-align:center;color:#374151;font-size:0.8rem;margin-top:2rem">'
        'Demo: username <b>admin</b> / password <b>admin123</b><br>'
        '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;or username <b>demo</b> / password <b>demo123</b></p>',
        unsafe_allow_html=True,
    )
    st.stop()


# ══════════════════════════════════════════════════════════════════════════════
# ─── SIDEBAR NAVIGATION ───────────────────────────────────────────────────────
# ══════════════════════════════════════════════════════════════════════════════
PHASE_ORDER = ["screening", "aptitude", "technical", "hr", "results"]
PHASE_INFO = {
    "screening":  ("📄", "Resume Screening"),
    "aptitude":   ("📝", "Aptitude Test"),
    "technical":  ("💻", "Technical Round"),
    "hr":         ("🤝", "HR Round"),
    "results":    ("🏆", "Final Dashboard"),
}

with st.sidebar:
    st.markdown(
        f'<div class="user-info">'
        f'<div style="font-size:2rem">👤</div>'
        f'<div class="username">{current_name()}</div>'
        f'<div class="role">@{current_user()}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    st.markdown("**Interview Phases**")
    current_phase = st.session_state.phase
    try:
        cur_idx = PHASE_ORDER.index(current_phase)
    except ValueError:
        cur_idx = 0

    for i, key in enumerate(PHASE_ORDER):
        icon, label = PHASE_INFO[key]
        if i < cur_idx:
            cls, prefix = "done", "✓"
        elif i == cur_idx:
            cls, prefix = "active", "▶"
        else:
            cls, prefix = "pending", str(i + 1)
        st.markdown(
            f'<div class="nav-item {cls}">'
            f'<span>{prefix}{icon}</span><span>{label}</span></div>',
            unsafe_allow_html=True,
        )

    st.markdown('<hr class="grad-divider">', unsafe_allow_html=True)

    # DB status
    db_ok = is_connected()
    db_html = (
        '<span class="db-on">🟢 Supabase connected</span>'
        if db_ok else
        '<span class="db-off">⚪ Local-only mode</span>'
    )
    st.markdown(db_html, unsafe_allow_html=True)
    st.markdown("")
    render_logout()


# ══════════════════════════════════════════════════════════════════════════════
# ─── HEADER & STEPPER ─────────────────────────────────────────────────────────
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="main-header">
  <h1>🤖 AI Interview Bot</h1>
  <p>Smart • Adaptive • Multi-Domain Interview Simulation</p>
</div>
""", unsafe_allow_html=True)

try:
    cur_idx = PHASE_ORDER.index(st.session_state.phase)
except ValueError:
    cur_idx = 0

STEP_LABELS = ["📄 Resume", "📝 Aptitude", "💻 Technical", "🤝 HR", "🏆 Results"]
steps_html = ""
for i, lbl in enumerate(STEP_LABELS):
    if i < cur_idx:
        dot_cls, lbl_cls, dot_inner = "done", "", "✓"
    elif i == cur_idx:
        dot_cls, lbl_cls, dot_inner = "active", "active", str(i + 1)
    else:
        dot_cls, lbl_cls, dot_inner = "", "", str(i + 1)

    conn = ""
    if i < len(STEP_LABELS) - 1:
        conn_cls = "done" if i < cur_idx else ""
        conn = f'<div class="step-connector {conn_cls}"></div>'

    steps_html += f"""
    <div class="step-wrap">
      <div class="step-dot {dot_cls}">{dot_inner}</div>
      <div class="step-label {lbl_cls}">{lbl}</div>
    </div>
    {conn}"""

st.markdown(f'<div class="stepper">{steps_html}</div>', unsafe_allow_html=True)
st.markdown('<hr class="grad-divider">', unsafe_allow_html=True)


# ── Helper: goto ──────────────────────────────────────────────────────────────
def goto(phase: str):
    st.session_state.phase = phase
    st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════
# PHASE 1 — RESUME SCREENING
# ══════════════════════════════════════════════════════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.phase == "screening":

    col_left, col_right = st.columns([1.05, 0.95], gap="large")

    # ── Upload column ─────────────────────────────────────────────────────────
    with col_left:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📄 Upload Your Resume</div>', unsafe_allow_html=True)
        st.caption("Accepted formats: PDF · DOCX")

        uploaded = st.file_uploader(
            "resume_uploader",
            type=["pdf", "docx"],
            label_visibility="collapsed",
            key="resume_upload_widget",
        )

        if uploaded:
            with st.spinner("🔍 Analysing your resume…"):
                data = parse_resume(uploaded)

            if "error" in data:
                st.error(data["error"])
            else:
                st.session_state.resume_data = data

                # Domain + experience
                domain_key, domain_scores = detect_domain(
                    data["skills"], data.get("cleaned_text", "")
                )
                exp_lvl = experience_level(data["skills"], data.get("cleaned_text", ""))
                st.session_state.domain = domain_key
                st.session_state.domain_scores = domain_scores
                st.session_state.exp_level = exp_lvl

                st.success("✅ Resume parsed and analysed!")

                # Row 1: domain + exp
                r1c1, r1c2 = st.columns(2)
                with r1c1:
                    st.markdown("**🎯 Domain Detected:**")
                    st.markdown(
                        f'<span class="domain-badge">{domain_label(domain_key)}</span>',
                        unsafe_allow_html=True,
                    )
                with r1c2:
                    st.markdown("**📊 Experience Level:**")
                    st.markdown(
                        f'<span class="exp-badge">{exp_lvl}</span>',
                        unsafe_allow_html=True,
                    )

                st.markdown("")

                # Skills
                if data["skills"]:
                    st.markdown("**🛠️ Extracted Skills:**")
                    skill_chips(data["skills"])
                else:
                    st.markdown(
                        '<div class="info-box">⚠️ No specific skills detected. '
                        'General questions will be used.</div>',
                        unsafe_allow_html=True,
                    )

        st.markdown('</div>', unsafe_allow_html=True)

    # ── Score column ──────────────────────────────────────────────────────────
    with col_right:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📊 Resume Score</div>', unsafe_allow_html=True)

        data = st.session_state.resume_data
        if data:
            rs = data["resume_score"]
            total = rs["total"]
            color = "#34d399" if total >= 70 else "#f59e0b" if total >= 45 else "#ef4444"

            st.markdown(f"""
            <div style="text-align:center;padding:1rem 0 1.2rem">
              <div style="font-size:3.5rem;font-weight:900;
                background:linear-gradient(135deg,{color},#60a5fa);
                -webkit-background-clip:text;-webkit-text-fill-color:transparent;">
                {total}</div>
              <div style="color:#6b7280;font-size:0.82rem;margin-top:-4px">out of 100</div>
              <span style="background:{color}22;border:1px solid {color}44;
                border-radius:14px;padding:4px 14px;font-size:0.82rem;
                color:{color};font-weight:600;display:inline-block;margin-top:8px;">
                {rs['label']}</span>
            </div>""", unsafe_allow_html=True)

            for cat, pts in rs["breakdown"].items():
                max_pts = {"Skills": 40, "Experience": 30,
                           "Education": 20, "Certifications/Projects": 10}[cat]
                score_bar(cat, pts, max_pts)

            # Domain signal breakdown
            if st.session_state.domain_scores:
                st.markdown("")
                with st.expander("📡 Domain Signal Breakdown"):
                    for d, s in sorted(
                        st.session_state.domain_scores.items(),
                        key=lambda x: x[1], reverse=True
                    ):
                        score_bar(domain_label(d), int(s), max(st.session_state.domain_scores.values()) or 1)

            st.markdown("")
            if st.button(
                "🚀 Start Aptitude Test →", type="primary",
                use_container_width=True, key="go_aptitude"
            ):
                with st.spinner("Generating aptitude questions…"):
                    apt = generate_aptitude_mcqs(num_questions=5)
                st.session_state.apt_questions = apt
                st.session_state.apt_answers = {}
                st.session_state.apt_submitted = False
                st.session_state.apt_start_time = time.time()
                goto("aptitude")
        else:
            st.markdown("""
            <div style="text-align:center;color:#4b5563;padding:3rem 1rem">
              <div style="font-size:3rem;margin-bottom:1rem">📋</div>
              <p>Upload your resume to see<br>your analysis and score.</p>
            </div>""", unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 2 — APTITUDE TEST
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.phase == "aptitude":

    st.markdown('<div class="section-title">📝 Aptitude Test</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="info-box">ℹ️ Answer all 5 questions — a mix of quantitative reasoning and logical thinking. '
        'Click <b>Submit All</b> when done.</div>',
        unsafe_allow_html=True,
    )
    st.markdown("")

    mcqs = st.session_state.apt_questions
    answers = st.session_state.apt_answers
    submitted = st.session_state.apt_submitted

    for i, q in enumerate(mcqs):
        qtype = q.get("type", "quantitative").title()
        st.markdown(f'<div class="glass-card">', unsafe_allow_html=True)
        st.markdown(
            f'<div style="font-size:0.72rem;color:#6b7280;margin-bottom:6px">'
            f'Q{i+1} · {qtype}</div>',
            unsafe_allow_html=True,
        )
        st.markdown(f"**{q['question']}**")

        opts = q["options"]
        opt_list = [f"{k}. {v}" for k, v in opts.items()]

        if submitted:
            chosen = answers.get(i)
            correct = q["answer"]
            for opt_str in opt_list:
                k = opt_str[0]
                if k == correct:
                    st.markdown(f'<span class="mcq-correct">✅ {opt_str}</span>',
                                unsafe_allow_html=True)
                elif chosen and k == chosen:
                    st.markdown(f'<span class="mcq-wrong">❌ {opt_str}</span>',
                                unsafe_allow_html=True)
                else:
                    st.markdown(f'<span style="color:#6b7280">{opt_str}</span>',
                                unsafe_allow_html=True)

            exp_col = "#34d399" if chosen == correct else "#f59e0b"
            st.markdown(
                f'<div style="margin-top:8px;padding:8px 12px;'
                f'background:rgba(52,211,153,0.06);border-left:3px solid {exp_col};'
                f'border-radius:8px;font-size:0.83rem;color:#9ca3af;">'
                f'💡 {q["explanation"]}</div>',
                unsafe_allow_html=True,
            )
        else:
            sel = st.radio(
                f"apt_q_{i}",
                options=opt_list,
                label_visibility="collapsed",
                key=f"apt_radio_{i}",
            )
            if sel:
                answers[i] = sel[0]
                st.session_state.apt_answers = answers

        st.markdown('</div>', unsafe_allow_html=True)

    grad_divider()

    if not submitted:
        remaining_time = 300 - int(time.time() - st.session_state.apt_start_time)
        if remaining_time < 0:
            remaining_time = 0
            
        components.html(f"""
        <div id="timer" style="font-family: sans-serif; font-size: 1.2rem; font-weight: bold; text-align: right; color: #34d399;"></div>
        <script>
        var timeLeft = {remaining_time};
        var elem = document.getElementById('timer');
        var timerId = setInterval(countdown, 1000);
        function countdown() {{
          if (timeLeft <= 0) {{
            clearTimeout(timerId);
            elem.innerHTML = '⏱️ Time Remaining: 00:00';
            elem.style.color = '#ef4444';
          }} else {{
            var m = Math.floor(timeLeft / 60);
            var s = timeLeft % 60;
            elem.innerHTML = '⏱️ Time Remaining: ' + (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s;
            if (timeLeft < 60) elem.style.color = '#ef4444';
            timeLeft--;
          }}
        }}
        countdown();
        </script>
        """, height=40)

        if st.button("📤 Submit All Answers", type="primary",
                     use_container_width=True, key="submit_apt"):
            if time.time() - st.session_state.apt_start_time > 300:
                st.error("⏳ Time is up! Answers submitted after the 5-minute limit are not counted.")
                st.session_state.apt_correct = 0
            else:
                correct = sum(
                    1 for i, q in enumerate(mcqs)
                    if answers.get(i) == q["answer"]
                )
                st.session_state.apt_correct = correct
            st.session_state.apt_submitted = True
            st.rerun()
    else:
        n_correct = st.session_state.apt_correct
        n_total = len(mcqs)
        pct = aptitude_pct(n_correct, n_total)

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="metric-value">{n_correct}/{n_total}</div>'
                        f'<div class="metric-label">Correct Answers</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.markdown(f'<div class="metric-value">{pct}%</div>'
                        f'<div class="metric-label">Aptitude Score</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        with c3:
            lbl = score_label(pct)
            color = "#34d399" if pct >= 80 else "#f59e0b" if pct >= 60 else "#ef4444"
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.markdown(
                f'<div class="metric-value" style="background:linear-gradient(135deg,{color},{color}aa);'
                f'-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;">'
                f'{lbl}</div><div class="metric-label">Result</div>',
                unsafe_allow_html=True,
            )
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("")
        if st.button("💻 Proceed to Technical Interview →",
                     type="primary", use_container_width=True, key="go_technical"):
            domain = st.session_state.domain
            data = st.session_state.resume_data
            with st.spinner("Loading technical questions…"):
                # Try domain JSON first, fallback to skill-based generator
                domain_qs = _load_domain_questions(domain)
                if not domain_qs:
                    domain_qs = generate_questions(
                        data["skills"] if data else [], num_questions=6
                    )
                else:
                    random.shuffle(domain_qs)
                    domain_qs = domain_qs[:6]

            st.session_state.tech_questions = domain_qs
            st.session_state.tech_current = 0
            st.session_state.tech_results = []
            st.session_state.expecting_followup = False
            st.session_state.tech_followup_q = None
            st.session_state._last_spoken_idx = -1
            goto("technical")


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 3 — TECHNICAL INTERVIEW
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.phase == "technical":

    questions = st.session_state.tech_questions
    idx = st.session_state.tech_current
    total = len(questions)

    # ── Voice probe ───────────────────────────────────────────────────────────
    if st.session_state.voice_status is None:
        st.session_state.voice_status = voice_available()

    vs = st.session_state.voice_status
    tts_ok = vs.get("tts", False)
    stt_ok = vs.get("stt", False)

    # ── Header row ────────────────────────────────────────────────────────────
    head_c1, head_c2, head_c3 = st.columns([2, 1, 1])
    with head_c1:
        st.markdown(
            f'<div class="section-title">💻 Technical Interview '
            f'<span style="font-size:0.8rem;color:#6b7280;font-weight:400">'
            f'— {domain_label(st.session_state.domain)}</span></div>',
            unsafe_allow_html=True,
        )
    with head_c2:
        voice_cls = "voice-on" if (tts_ok or stt_ok) else "voice-off"
        voice_txt = "🎙️ Voice Ready" if (tts_ok or stt_ok) else "🔇 Text Only"
        st.markdown(f'<span class="{voice_cls}">{voice_txt}</span>', unsafe_allow_html=True)
    with head_c3:
        st.progress(idx / total if total else 0,
                    text=f"Q {min(idx+1,total)}/{total}")

    # ── Past Q&A history ──────────────────────────────────────────────────────
    for r in st.session_state.tech_results:
        chat_q(f"🤖 Q ({r['skill'].title()})", r["question"])
        chat_a("You", r["user_answer"])
        verdict_card(r["score"], r["label"], r["feedback"],
                     f"Similarity: {r.get('similarity',0):.2f} · Words: {r.get('word_count','—')}")
        if r.get("followup_q"):
            chat_followup(r["followup_q"])
        if r.get("followup_answer"):
            chat_a("You (follow-up)", r["followup_answer"])
        st.markdown("")

    # ── Current question ──────────────────────────────────────────────────────
    if idx < total:
        q_data = questions[idx]
        expecting_followup = st.session_state.expecting_followup

        if not expecting_followup:
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            chat_q(f"🤖 Q{idx+1} ({q_data['skill'].title()})", q_data["question"])

            # Auto-speak question (once per question)
            if tts_ok and idx != st.session_state._last_spoken_idx:
                speak(q_data["question"])
                st.session_state._last_spoken_idx = idx

            # Voice capture
            if stt_ok:
                vc1, vc2 = st.columns([1, 3])
                with vc1:
                    if st.button("🎙️ Voice Answer", key=f"voice_{idx}"):
                        with st.spinner("🎤 Listening… speak now"):
                            res = listen()
                        if res["success"]:
                            st.session_state.voice_transcript = res["text"]
                            st.success(f"Captured ({res['method']}): *{res['text']}*")
                        else:
                            st.error(res["error"])

            user_answer = st.text_area(
                "Your Answer:",
                value=st.session_state.get("voice_transcript", ""),
                height=140,
                key=f"tech_ans_{idx}",
                placeholder="Type your answer here…",
            )
            st.markdown("")

            if st.button("Submit Answer ⟹", type="primary", key=f"sub_tech_{idx}"):
                st.session_state.voice_transcript = ""
                if not user_answer.strip():
                    st.warning("Please provide an answer first.")
                else:
                    with st.spinner("Evaluating…"):
                        result = score_with_detail(user_answer, q_data["ideal_answer"])
                    followup_q = generate_followup_question(q_data["skill"], result["label"])
                    st.session_state.tech_results.append({
                        "question":      q_data["question"],
                        "skill":         q_data["skill"],
                        "user_answer":   user_answer,
                        "ideal_answer":  q_data["ideal_answer"],
                        **result,
                        "followup_q":    followup_q,
                        "followup_answer": "",
                    })
                    st.session_state.tech_followup_q = followup_q
                    st.session_state.expecting_followup = True
                    st.rerun()

            st.markdown('</div>', unsafe_allow_html=True)

        else:
            # Follow-up question
            followup_q = st.session_state.tech_followup_q
            last = st.session_state.tech_results[-1]

            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            chat_q(f"🤖 Q{idx+1} ({last['skill'].title()})", last["question"])
            verdict_card(last["score"], last["label"], last["feedback"])
            chat_followup(followup_q)
            if tts_ok:
                speak("Follow up question: " + followup_q)

            fu_answer = st.text_area(
                "Follow-up answer:",
                height=120,
                key=f"fu_ans_{idx}",
                placeholder="Answer the follow-up question…",
            )

            fc1, fc2 = st.columns(2)
            with fc1:
                if st.button("Submit Follow-up ⟹", key=f"sub_fu_{idx}"):
                    if not fu_answer.strip():
                        st.warning("Please provide a follow-up answer.")
                    else:
                        st.session_state.tech_results[-1]["followup_answer"] = fu_answer
                        st.session_state.expecting_followup = False
                        st.session_state.tech_current += 1
                        if st.session_state.tech_current >= total:
                            goto("hr")
                        else:
                            st.rerun()
            with fc2:
                if st.button("Skip ↷", key=f"skip_fu_{idx}"):
                    st.session_state.expecting_followup = False
                    st.session_state.tech_current += 1
                    if st.session_state.tech_current >= total:
                        goto("hr")
                    else:
                        st.rerun()

            st.markdown('</div>', unsafe_allow_html=True)

    else:
        st.success("✅ Technical round complete!")
        if st.button("🤝 Proceed to HR Round →", type="primary", key="go_hr"):
            st.session_state.hr_current = 0
            st.session_state.hr_results = []
            goto("hr")


# ══════════════════════════════════════════════════════════════════════════════
# PHASE 4 — HR / BEHAVIORAL ROUND
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.phase == "hr":

    hr_idx = st.session_state.hr_current
    hr_total = len(HR_QUESTIONS)

    st.markdown('<div class="section-title">🤝 HR / Behavioral Round</div>', unsafe_allow_html=True)
    st.progress(hr_idx / hr_total, text=f"Question {min(hr_idx+1,hr_total)} of {hr_total}")
    st.markdown("")

    # Past answers
    for r in st.session_state.hr_results:
        chat_q("🤖 Interviewer", r["question"])
        chat_a("You", r["user_answer"])
        verdict_card(r["score"], r["label"], r["feedback"],
                     f"Sentiment: {r.get('sentiment','—')} · Communication: {r.get('communication','—')}")
        if r.get("followup"):
            chat_followup(r["followup"])
        st.markdown("")

    if hr_idx < hr_total:
        q_conf = HR_QUESTIONS[hr_idx]
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        chat_q("🤖 Interviewer", q_conf["question"])
        st.markdown(
            f'<div class="info-box">💡 {q_conf["hint"]}</div>',
            unsafe_allow_html=True,
        )

        vs = st.session_state.voice_status or {}
        if vs.get("tts"):
            speak(q_conf["question"])

        hr_answer = st.text_area(
            "Your answer:",
            height=160,
            key=f"hr_ans_{hr_idx}",
            placeholder="Speak or type your answer clearly and professionally…",
        )

        if st.button("Submit HR Answer ⟹", type="primary", key=f"sub_hr_{hr_idx}"):
            if not hr_answer.strip():
                st.warning("Please provide an answer.")
            else:
                with st.spinner("Evaluating your response…"):
                    ev = evaluate_hr_answer(q_conf["key"], hr_answer)
                st.session_state.hr_results.append({
                    "question":   q_conf["question"],
                    "key":        q_conf["key"],
                    "user_answer": hr_answer,
                    "followup":   q_conf.get("followup", ""),
                    **ev,
                })
                st.session_state.hr_current += 1
                if st.session_state.hr_current >= hr_total:
                    goto("results")
                else:
                    st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    else:
        st.success("✅ HR round complete!")
        if st.button("🏆 View Final Results →", type="primary", key="go_results"):
            goto("results")


# ══════════════════════════════════════════════════════════════════════════════
# FINAL RESULTS DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
elif st.session_state.phase == "results":

    import plotly.graph_objects as go

    # ── Collect scores ────────────────────────────────────────────────────────
    resume_data = st.session_state.resume_data
    rs_score = resume_data["resume_score"]["total"] if resume_data else 0

    apt_correct = st.session_state.apt_correct
    apt_total = len(st.session_state.apt_questions)
    apt_pct_val = aptitude_pct(apt_correct, apt_total)

    tech_results = st.session_state.tech_results
    tech_avg_val = tech_avg(tech_results)
    tech_pct = round(tech_avg_val * 10)

    hr_results = st.session_state.hr_results
    hr_avg_val = hr_avg(hr_results)
    hr_pct = round(hr_avg_val * 10)

    overall = weighted_overall(rs_score, apt_pct_val, tech_avg_val, hr_avg_val)
    o_label = overall_label(overall)
    domain = st.session_state.domain

    # ── Save to Supabase (once) ───────────────────────────────────────────────
    if not st.session_state._interview_saved:
        skills = resume_data["skills"] if resume_data else []
        saved = save_interview(
            username=current_user(),
            domain=domain_label(domain),
            resume_score=rs_score,
            aptitude_score=apt_pct_val,
            technical_score=tech_pct,
            hr_score=hr_pct,
            overall_score=overall,
            skills=skills,
        )
        st.session_state._interview_saved = True
        if saved:
            st.toast("✅ Results saved to database!", icon="💾")

    # ── Header ────────────────────────────────────────────────────────────────
    st.markdown('<div class="section-title">🏆 Final Results Dashboard</div>',
                unsafe_allow_html=True)

    # ── Metric cards ──────────────────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    for col, lbl, val, unit in [
        (c1, "Resume",    rs_score,    "/100"),
        (c2, "Aptitude",  apt_pct_val, "%"),
        (c3, "Technical", tech_pct,    "%"),
        (c4, "HR Round",  hr_pct,      "%"),
        (c5, "Overall",   overall,     "%"),
    ]:
        with col:
            metric_card(lbl, val, unit)

    st.markdown(f"""
    <div style="text-align:center;margin:1.2rem 0 0.5rem;">
      <div style="font-size:1.5rem;font-weight:800;color:#a78bfa">{o_label}</div>
      <div style="color:#6b7280;font-size:0.85rem;margin-top:4px">
        Domain: {domain_label(domain)} · User: {current_name()}
      </div>
    </div>""", unsafe_allow_html=True)

    grad_divider()

    # ── Charts row ────────────────────────────────────────────────────────────
    chart_col1, chart_col2 = st.columns(2, gap="large")

    # Radar chart
    with chart_col1:
        categories = ["Resume", "Aptitude", "Technical", "HR Round"]
        values = [rs_score, apt_pct_val, tech_pct, hr_pct]
        fig_radar = go.Figure(go.Scatterpolar(
            r=values + [values[0]],
            theta=categories + [categories[0]],
            fill="toself",
            fillcolor="rgba(102,126,234,0.2)",
            line=dict(color="#667eea", width=2.5),
            marker=dict(size=8, color="#a78bfa"),
        ))
        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True, range=[0, 100],
                    tickfont=dict(color="#6b7280", size=10),
                    gridcolor="rgba(255,255,255,0.06)",
                ),
                angularaxis=dict(tickfont=dict(color="#c7d2fe", size=11)),
                bgcolor="rgba(0,0,0,0)",
            ),
            showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=40, r=40, t=40, b=40),
            title=dict(text="Performance Radar", font=dict(color="#c7d2fe", size=14)),
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    # Bar chart
    with chart_col2:
        fig_bar = go.Figure(go.Bar(
            x=categories,
            y=values,
            marker=dict(
                color=values,
                colorscale=[[0, "#ef4444"], [0.5, "#f59e0b"], [1, "#34d399"]],
                showscale=False,
            ),
            text=[f"{v}%" for v in values],
            textposition="outside",
            textfont=dict(color="#c7d2fe", size=13, family="Inter"),
        ))
        fig_bar.add_hline(
            y=overall, line_dash="dot",
            line_color="#a78bfa", line_width=1.5,
            annotation_text=f"Overall: {overall}%",
            annotation_font_color="#a78bfa",
        )
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            yaxis=dict(range=[0, 110], gridcolor="rgba(255,255,255,0.05)",
                       tickfont=dict(color="#6b7280")),
            xaxis=dict(tickfont=dict(color="#c7d2fe", size=11)),
            margin=dict(l=20, r=20, t=40, b=20),
            title=dict(text="Phase Scores (%)", font=dict(color="#c7d2fe", size=14)),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    grad_divider()

    # ── Strengths & Improvements ──────────────────────────────────────────────
    str_col, imp_col = st.columns(2, gap="large")
    strengths = generate_strengths(rs_score, apt_pct_val, tech_avg_val, hr_avg_val, domain_label(domain))
    improvements = generate_improvements(rs_score, apt_pct_val, tech_avg_val, hr_avg_val)

    with str_col:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("#### 💪 Strengths")
        for s in strengths:
            st.markdown(f"- ✅ {s}")
        st.markdown('</div>', unsafe_allow_html=True)

    with imp_col:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("#### 🎯 Areas to Improve")
        for imp in improvements:
            st.markdown(f"- 📌 {imp}")
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Detailed tabs ─────────────────────────────────────────────────────────
    grad_divider()
    tab_resume, tab_apt, tab_tech, tab_hr, tab_history = st.tabs(
        ["📄 Resume", "📝 Aptitude", "💻 Technical", "🤝 HR Round", "📈 History"]
    )

    with tab_resume:
        if resume_data:
            st.markdown(f"**Domain:** `{domain_label(domain)}`  **Experience:** `{st.session_state.exp_level}`")
            rs = resume_data["resume_score"]
            score_bar("Resume Score", rs["total"], 100)
            for cat, pts in rs["breakdown"].items():
                mx = {"Skills": 40, "Experience": 30, "Education": 20, "Certifications/Projects": 10}[cat]
                score_bar(cat, pts, mx)
            if resume_data.get("skills"):
                st.markdown("**Detected skills:**")
                skill_chips(resume_data["skills"])

    with tab_apt:
        mcqs = st.session_state.apt_questions
        ans  = st.session_state.apt_answers
        st.markdown(f"**Score: {apt_correct}/{apt_total} ({apt_pct_val}%)**")
        for i, q in enumerate(mcqs):
            ch = ans.get(i, "—")
            cor = q["answer"]
            icon = "✅" if ch == cor else "❌"
            with st.expander(f"{icon} Q{i+1}: {q['question'][:65]}…"):
                st.markdown(f"**Your answer:** {ch}. {q['options'].get(ch,'—')}")
                st.markdown(f"**Correct:** {cor}. {q['options'][cor]}")
                st.markdown(f"💡 {q['explanation']}")

    with tab_tech:
        st.markdown(f"**Average Score: {tech_avg_val:.1f}/10 ({tech_pct}%)**")
        for i, r in enumerate(tech_results):
            with st.expander(f"Q{i+1}: {r['question'][:70]}…"):
                st.markdown(f"**Skill:** `{r['skill'].title()}`")
                st.markdown(f"**Your answer:** {r['user_answer']}")
                st.markdown(f"**Ideal:** {r['ideal_answer']}")
                verdict_card(r["score"], r["label"], r["feedback"])
                if r.get("followup_q"):
                    st.markdown(f"**Follow-up:** {r['followup_q']}")
                if r.get("followup_answer"):
                    st.markdown(f"**Your follow-up:** {r['followup_answer']}")

    with tab_hr:
        st.markdown(f"**Average Score: {hr_avg_val:.1f}/10 ({hr_pct}%)**")
        for i, r in enumerate(hr_results):
            with st.expander(f"Q{i+1}: {r['question'][:70]}…"):
                st.markdown(f"**Your answer:** {r['user_answer']}")
                verdict_card(r["score"], r["label"], r["feedback"])
                c1h, c2h = st.columns(2)
                c1h.markdown(f"**Sentiment:** `{r.get('sentiment','—')}`")
                c2h.markdown(f"**Communication:** `{r.get('communication','—')}`")
                kw = r.get("strengths_found", [])
                if kw:
                    st.markdown(f"**Keywords matched:** {', '.join(kw)}")

    with tab_history:
        history = fetch_interview_history(current_user(), limit=10)
        if history:
            import pandas as pd
            df = pd.DataFrame(history)
            display_cols = ["domain", "resume_score", "aptitude_score",
                            "technical_score", "hr_score", "overall_score", "created_at"]
            display_cols = [c for c in display_cols if c in df.columns]
            df_display = df[display_cols].rename(columns={
                "domain": "Domain",
                "resume_score": "Resume",
                "aptitude_score": "Aptitude",
                "technical_score": "Technical",
                "hr_score": "HR",
                "overall_score": "Overall",
                "created_at": "Date",
            })
            st.dataframe(df_display, use_container_width=True)
        else:
            st.info(
                "No previous interview history found."
                + (" (Supabase not connected)" if not is_connected() else "")
            )

    grad_divider()

    # ── Restart ───────────────────────────────────────────────────────────────
    if st.button("🔄 Start New Interview", type="primary",
                 use_container_width=True, key="restart"):
        for k, v in DEFAULTS.items():
            st.session_state[k] = v
        st.rerun()
