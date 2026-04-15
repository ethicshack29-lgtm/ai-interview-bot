"""
utils/helpers.py
----------------
Reusable Streamlit UI helper functions for consistent styling.
"""

import streamlit as st


def glass_card_start():
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)


def glass_card_end():
    st.markdown('</div>', unsafe_allow_html=True)


def section_title(icon: str, title: str):
    st.markdown(
        f'<div class="section-title">{icon} {title}</div>',
        unsafe_allow_html=True,
    )


def grad_divider():
    st.markdown('<hr class="grad-divider">', unsafe_allow_html=True)


def score_bar(label: str, value: int, max_val: int = 100,
              color: str = "#667eea", color2: str = "#764ba2"):
    pct = int((value / max_val) * 100) if max_val else 0
    st.markdown(f"""
    <div class="score-bar-wrap">
      <div class="score-bar-label">
        <span>{label}</span><span>{value}/{max_val}</span>
      </div>
      <div class="score-bar-bg">
        <div class="score-bar-fill"
             style="width:{pct}%;background:linear-gradient(90deg,{color},{color2})">
        </div>
      </div>
    </div>""", unsafe_allow_html=True)


def verdict_card(score: int, label: str, feedback: str, extra: str = ""):
    cls_map = {
        "Poor": "verdict-poor", "Average": "verdict-avg",
        "Good": "verdict-good", "Excellent": "verdict-exc",
    }
    cls = cls_map.get(label, "verdict-avg")
    extra_html = f"<br><small style='opacity:0.75'>{extra}</small>" if extra else ""
    st.markdown(
        f'<div class="verdict-card {cls}">'
        f'<strong>Score: {score}/10 — {label}</strong>'
        f'<br><em>{feedback}</em>{extra_html}</div>',
        unsafe_allow_html=True,
    )


def chat_q(speaker: str, text: str):
    with st.chat_message("assistant"):
        st.markdown(f'**{speaker}:** {text}')


def chat_a(speaker: str, text: str):
    with st.chat_message("user"):
        st.markdown(f'**{speaker}:** {text}')


def chat_followup(text: str):
    with st.chat_message("assistant"):
        st.markdown(f'🔁 **Follow-up:** {text}')


def metric_card(label: str, value, unit: str = ""):
    st.markdown(f"""
    <div class="metric-card">
      <div class="metric-value">{value}</div>
      <div style="font-size:0.7rem;color:#9fa8da;margin-top:2px">{unit}</div>
      <div class="metric-label">{label}</div>
    </div>""", unsafe_allow_html=True)


def domain_badge(domain_label: str):
    st.markdown(
        f'<span class="domain-badge">{domain_label}</span>',
        unsafe_allow_html=True,
    )


def skill_chips(skills: list):
    chips = "".join(
        f'<span class="skill-chip">{s.title()}</span>' for s in skills
    )
    st.markdown(chips, unsafe_allow_html=True)


def info_box(text: str, icon: str = "ℹ️"):
    st.markdown(
        f'<div class="info-box">{icon} {text}</div>',
        unsafe_allow_html=True,
    )
