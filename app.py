"""
Colorful Streamlit UI for the multi-agent research system.

Run with:
    uv run streamlit run app.py

Runs the same four steps as pipeline.py (search -> reader -> writer -> critic),
step by step, so the UI can show live progress.
"""

import time

import streamlit as st

from agents import (
    build_search_agent,
    build_reader_agent,
    writer_chain,
    critic_chain,
)

# ---------------------------------------------------------------- page setup
st.set_page_config(page_title="Research Desk", page_icon="🔎", layout="wide")

STEPS = [
    # title, description, emoji, color A, color B
    ("Search", "Finds recent, reliable sources", "🔎", "#7c3aed", "#c084fc"),
    ("Read", "Extracts the key facts", "📖", "#0891b2", "#2dd4bf"),
    ("Write", "Drafts the full report", "✍️", "#e11d6a", "#fb7185"),
    ("Review", "Critic checks the draft", "🧐", "#d97706", "#fbbf24"),
]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Figtree:wght@400;500;600&display=swap');

html, body, .stApp, [data-testid="stMarkdownContainer"], input, button, textarea {
    font-family: 'Figtree', 'Segoe UI', sans-serif;
}
.stApp {
    background:
        radial-gradient(900px 500px at 8% -5%, #e9d5ff 0%, transparent 60%),
        radial-gradient(800px 500px at 100% 0%, #99f6e4 0%, transparent 55%),
        radial-gradient(900px 600px at 50% 110%, #fecdd3 0%, transparent 60%),
        #faf7ff;
    color: #1e1b3a;
}
[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 1.6rem; max-width: 1100px; }
[data-testid="stMarkdownContainer"] { color: #1e1b3a; }

/* ---------- hero ---------- */
.hero {
    border-radius: 26px;
    padding: 2.4rem 2.4rem 2.2rem;
    background: linear-gradient(120deg, #6d28d9 0%, #db2777 55%, #f59e0b 100%);
    box-shadow: 0 18px 40px -14px rgba(109, 40, 217, .55);
    position: relative;
    overflow: hidden;
    margin-bottom: 1.4rem;
}
.hero::after {
    content: ""; position: absolute; right: -60px; top: -60px;
    width: 260px; height: 260px; border-radius: 50%;
    background: rgba(255,255,255,.14);
}
.hero::before {
    content: ""; position: absolute; right: 90px; bottom: -90px;
    width: 200px; height: 200px; border-radius: 50%;
    background: rgba(255,255,255,.10);
}
.hero-title {
    font-family: 'Bricolage Grotesque', 'Segoe UI', sans-serif;
    font-weight: 800; font-size: 3rem; line-height: 1.05;
    letter-spacing: -0.02em; margin: 0; color: #ffffff;
}
.hero-sub { margin: .7rem 0 0; font-size: 1.1rem; color: #ffeefb; max-width: 560px; }

/* ---------- input form ---------- */
[data-testid="stForm"] {
    background: #ffffff; border: 2px solid #ddd6fe; border-radius: 20px;
    padding: 1.2rem 1.4rem; box-shadow: 0 10px 28px -16px rgba(109, 40, 217, .5);
}
[data-testid="stForm"] input {
    font-size: 1.05rem; border-radius: 12px; color: #1e1b3a;
}
[data-testid="stTextInput"] label p { font-weight: 600; color: #4c1d95; }
.stFormSubmitButton button {
    background: linear-gradient(120deg, #7c3aed, #db2777);
    color: #ffffff; border: none; border-radius: 14px;
    padding: .65rem 1.8rem; font-weight: 600; font-size: 1.05rem;
    box-shadow: 0 10px 22px -10px rgba(219, 39, 119, .8);
    transition: transform .15s ease, box-shadow .15s ease;
}
.stFormSubmitButton button:hover {
    transform: translateY(-2px); color: #ffffff;
    box-shadow: 0 14px 26px -10px rgba(219, 39, 119, .9);
}
.stFormSubmitButton button p { color: #ffffff; }

/* ---------- pipeline cards ---------- */
.steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 1.2rem 0; }
@media (max-width: 800px) { .steps { grid-template-columns: repeat(2, 1fr); } }
.step { border-radius: 20px; padding: 1.1rem 1.1rem 1rem; border: 2px solid transparent; min-height: 128px; }
.step .emoji { font-size: 1.7rem; }
.step .name { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; font-size: 1.25rem; margin-top: .25rem; }
.step .desc { font-size: .88rem; margin-top: .15rem; }
.step .badge { display: inline-block; margin-top: .55rem; font-size: .78rem; font-weight: 600;
               padding: .15rem .6rem; border-radius: 999px; }
.step.pending { background: #ffffffcc; }
.step.pending .name, .step.pending .desc { color: #6b6890; }
.step.pending .badge { background: #f1eefb; color: #6b6890; }
.step.running, .step.done { color: #ffffff; }
.step.running .name, .step.done .name { color: #ffffff; }
.step.running .desc, .step.done .desc { color: #ffffffdd; }
.step.running .badge, .step.done .badge { background: #ffffff33; color: #ffffff; }
.step.running { animation: pulse 1.3s ease-in-out infinite; }
@keyframes pulse {
    0%, 100% { transform: translateY(0); box-shadow: 0 0 0 0 rgba(255,255,255,0), 0 14px 26px -14px rgba(30,27,58,.6); }
    50% { transform: translateY(-4px); box-shadow: 0 0 0 5px rgba(255,255,255,.55), 0 20px 30px -14px rgba(30,27,58,.7); }
}
@media (prefers-reduced-motion: reduce) { .step.running { animation: none; } }

/* ---------- result header + stats ---------- */
.topic-banner {
    border-radius: 20px; padding: 1.2rem 1.5rem; margin: 1.6rem 0 1rem;
    background: #1e1b3a; box-shadow: 0 14px 30px -18px rgba(30,27,58,.9);
}
.topic-banner .small { color: #c4b5fd; font-size: .85rem; font-weight: 600; }
.topic-banner .big {
    font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800;
    font-size: 1.7rem; color: #ffffff; margin-top: .15rem;
}
.stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-bottom: 1.2rem; }
.stat { border-radius: 18px; padding: .9rem 1.1rem; }
.stat .num { font-family: 'Bricolage Grotesque', sans-serif; font-weight: 800; font-size: 1.9rem; color: #ffffff; }
.stat .lbl { font-size: .85rem; color: #ffffffe6; font-weight: 500; }

/* ---------- tabs ---------- */
[data-baseweb="tab-list"] { gap: 8px; border-bottom: none; }
button[data-baseweb="tab"] {
    background: #ffffff; border-radius: 999px; padding: .45rem 1.1rem;
    border: 2px solid #ddd6fe; height: auto;
}
button[data-baseweb="tab"] p { font-weight: 600; color: #4c1d95; }
button[data-baseweb="tab"][aria-selected="true"] {
    background: linear-gradient(120deg, #7c3aed, #db2777); border-color: transparent;
}
button[data-baseweb="tab"][aria-selected="true"] p { color: #ffffff; }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none; }
[data-baseweb="tab-panel"] {
    background: #ffffff; border-radius: 22px; padding: 1.6rem 1.9rem;
    margin-top: 1rem; border: 2px solid #f0e9ff;
    box-shadow: 0 16px 34px -22px rgba(109, 40, 217, .6);
}
[data-baseweb="tab-panel"] h1, [data-baseweb="tab-panel"] h2, [data-baseweb="tab-panel"] h3 {
    font-family: 'Bricolage Grotesque', sans-serif; color: #4c1d95;
}
.stDownloadButton button, .stButton button {
    border-radius: 12px; border: 2px solid #7c3aed; color: #6d28d9; font-weight: 600; background: #ffffff;
}
.stDownloadButton button:hover, .stButton button:hover { background: #f5f0ff; color: #5b21b6; border-color: #5b21b6; }
.empty-card {
    border: 2px dashed #c4b5fd; border-radius: 20px; padding: 1.4rem; text-align: center;
    color: #6b6890; background: #ffffff99; margin-top: 1.2rem;
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ------------------------------------------------------------ session state
for key, default in {"result": None, "topic": "", "elapsed": None}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ----------------------------------------------------------------- helpers
def as_text(value) -> str:
    """Chain outputs can be str or message objects; normalise to text."""
    if hasattr(value, "content"):
        return str(value.content)
    return str(value)


def render_steps(placeholder, states):
    """Draw the four pipeline cards. states: list of 'pending'|'running'|'done'."""
    cards = []
    for (title, desc, emoji, c1, c2), state in zip(STEPS, states):
        if state == "pending":
            style = f"border-color:{c1}33;"
            badge = "Waiting"
        else:
            style = f"background:linear-gradient(135deg,{c1},{c2});"
            badge = "Working…" if state == "running" else "Done ✓"
        cards.append(
            f'<div class="step {state}" style="{style}">'
            f'<div class="emoji">{emoji}</div>'
            f'<div class="name">{title}</div>'
            f'<div class="desc">{desc}</div>'
            f'<span class="badge">{badge}</span></div>'
        )
    placeholder.markdown(f'<div class="steps">{"".join(cards)}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------- pipeline
def run_pipeline_with_progress(topic: str, placeholder) -> dict:
    """Same logic as pipeline.run_research_pipeline, with UI progress updates."""
    state = {}
    states = ["pending"] * 4

    def update(i, value):
        states[i] = value
        render_steps(placeholder, states)

    render_steps(placeholder, states)

    # Step 1: search agent
    update(0, "running")
    search_agent = build_search_agent()
    search_result = search_agent.invoke(
        {"messages": [("user", f"search for recent and reliable information on the topic: {topic}")]}
    )
    state["search_result"] = search_result["messages"][-1].content
    update(0, "done")

    # Step 2: reader agent
    update(1, "running")
    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke(
        {
            "messages": [
                (
                    "user",
                    "based on the following search results, extract relevant information "
                    "and summarize it in a structured format. "
                    f"Search Results: {state['search_result'][:1000]}",
                )
            ]
        }
    )
    state["scraped_content"] = reader_result["messages"][-1].content
    update(1, "done")

    # Step 3: writer chain
    update(2, "running")
    research_combined = (
        f"Search Results:\n{state['search_result']}\n\n"
        f"Scraped Content:\n{state['scraped_content']}"
    )
    state["report"] = writer_chain.invoke({"topic": topic, "research": research_combined})
    update(2, "done")

    # Step 4: critic chain
    update(3, "running")
    state["feedback"] = critic_chain.invoke({"report": state["report"], "topic": topic})
    update(3, "done")

    return state


# -------------------------------------------------------------------- hero
st.markdown(
    """
    <div class="hero">
        <p class="hero-title">Research Desk</p>
        <p class="hero-sub">Four AI agents search, read, write and review —
        you just bring the topic.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("research_form", clear_on_submit=False):
    topic_input = st.text_input(
        "What do you want to research?",
        value=st.session_state.topic,
        placeholder="e.g. How solid-state batteries will change electric vehicles",
    )
    submitted = st.form_submit_button("Run research", type="primary")

steps_placeholder = st.empty()

if submitted:
    topic = topic_input.strip()
    if not topic:
        st.warning("Enter a topic to research.")
    else:
        st.session_state.topic = topic
        st.session_state.result = None
        start = time.time()
        try:
            st.session_state.result = run_pipeline_with_progress(topic, steps_placeholder)
            st.session_state.elapsed = time.time() - start
        except Exception as e:  # keep the UI alive on API/key/network errors
            st.error(
                "The research run failed. Check the API keys in your .env file "
                "(Groq and Tavily) and your internet connection, then try again."
            )
            st.exception(e)
elif st.session_state.result:
    render_steps(steps_placeholder, ["done"] * 4)

# ----------------------------------------------------------------- results
result = st.session_state.result
if result:
    report_text = as_text(result["report"])
    feedback_text = as_text(result["feedback"])
    words = len(report_text.split())
    sections = sum(1 for line in report_text.splitlines() if line.lstrip().startswith("#"))
    elapsed = st.session_state.elapsed or 0

    st.markdown(
        f"""
        <div class="topic-banner">
            <div class="small">Report ready</div>
            <div class="big">{st.session_state.topic}</div>
        </div>
        <div class="stats">
            <div class="stat" style="background:linear-gradient(135deg,#7c3aed,#c084fc)">
                <div class="num">{words:,}</div><div class="lbl">words in the report</div></div>
            <div class="stat" style="background:linear-gradient(135deg,#0891b2,#2dd4bf)">
                <div class="num">{sections}</div><div class="lbl">sections</div></div>
            <div class="stat" style="background:linear-gradient(135deg,#e11d6a,#fb7185)">
                <div class="num">{elapsed:.0f}s</div><div class="lbl">total time</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_report, tab_feedback, tab_search, tab_reader = st.tabs(
        ["📄 Report", "🧐 Critic feedback", "🔎 Search results", "📖 Reader summary"]
    )

    with tab_report:
        st.markdown(report_text)
        st.download_button(
            "Download report (.md)",
            data=report_text,
            file_name="research_report.md",
            mime="text/markdown",
        )

    with tab_feedback:
        st.markdown(feedback_text)

    with tab_search:
        st.markdown(as_text(result["search_result"]))

    with tab_reader:
        st.markdown(as_text(result["scraped_content"]))

    if st.button("Start a new topic"):
        st.session_state.result = None
        st.session_state.topic = ""
        st.session_state.elapsed = None
        st.rerun()
else:
    if not submitted:
        st.markdown(
            '<div class="empty-card">Your report will show up here. '
            "Type a topic above and press <b>Run research</b>.</div>",
            unsafe_allow_html=True,
        )