import math
import json
import streamlit as st
import plotly.graph_objects as go
from openai import OpenAI

from ap_builder import APBuilder
from story_generator import StoryGenerator

# ── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AP Story Generator",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── AP Model Graph Helpers ──────────────────────────────────────────────────────

NODE_POS = {
    "Avant-garde Social Issues":        ( 0.00,  1.00),
    "Social Issues":                    (-0.87,  0.50),
    "People's Values":                  ( 0.87,  0.50),
    "Technology and Resources":         (-0.87, -0.50),
    "Daily Spaces and User Experience": ( 0.87, -0.50),
    "Institutions":                     ( 0.00, -1.00),
}

NODE_COLORS = {
    "Avant-garde Social Issues":        "#EF5350",
    "Social Issues":                    "#FF7043",
    "People's Values":                  "#66BB6A",
    "Technology and Resources":         "#42A5F5",
    "Daily Spaces and User Experience": "#AB47BC",
    "Institutions":                     "#26A69A",
}

NODE_SHORT = {
    "Avant-garde Social Issues":        "Avant-garde<br>Social Issues",
    "Social Issues":                    "Social<br>Issues",
    "People's Values":                  "People's<br>Values",
    "Technology and Resources":         "Technology &<br>Resources",
    "Daily Spaces and User Experience": "Daily Spaces<br>& UX",
    "Institutions":                     "Institutions",
}


def _clip(text: str, n: int = 280) -> str:
    s = str(text).strip()
    return s[:n] + "…" if len(s) > n else s


def build_ap_graph(model_data: dict) -> go.Figure:
    fig = go.Figure()
    EDGE_OFFSET = 0.14  # pull edge endpoints away from node centres

    # ── Edges ──
    for arrow in model_data.get("arrows", []):
        src, tgt = arrow["source"], arrow["target"]
        if src not in NODE_POS or tgt not in NODE_POS:
            continue

        x0, y0 = NODE_POS[src]
        x1, y1 = NODE_POS[tgt]
        dx, dy = x1 - x0, y1 - y0
        length = math.sqrt(dx * dx + dy * dy)
        if length == 0:
            continue

        ux, uy = dx / length, dy / length
        sx, sy = x0 + ux * EDGE_OFFSET, y0 + uy * EDGE_OFFSET
        ex, ey = x1 - ux * EDGE_OFFSET, y1 - uy * EDGE_OFFSET

        # Arrowhead annotation (draws the full line + head)
        fig.add_annotation(
            x=ex, y=ey,
            ax=sx, ay=sy,
            xref="x", yref="y",
            axref="x", ayref="y",
            showarrow=True,
            arrowhead=2,
            arrowsize=1.2,
            arrowwidth=1.5,
            arrowcolor="#90A4AE",
            text="",
        )

        # Perpendicular-offset midpoint for label + hover
        px, py = -uy * 0.07, ux * 0.07
        mx, my = (sx + ex) / 2 + px, (sy + ey) / 2 + py
        hover = f"<b>{arrow['type']}</b><br>{src} → {tgt}<br><br>{_clip(arrow.get('definition', ''))}"

        # Invisible hover target
        fig.add_trace(go.Scatter(
            x=[mx], y=[my],
            mode="markers",
            marker=dict(size=12, opacity=0),
            hovertext=hover,
            hoverinfo="text",
            showlegend=False,
        ))

        # Small italic edge label
        fig.add_trace(go.Scatter(
            x=[mx], y=[my],
            mode="text",
            text=[f"<i>{arrow['type']}</i>"],
            textfont=dict(size=8, color="#607D8B"),
            hoverinfo="skip",
            showlegend=False,
        ))

    # ── Nodes ──
    for name, (nx_val, ny_val) in NODE_POS.items():
        content = model_data.get("nodes", {}).get(name, "(not generated)")
        hover = f"<b>{name}</b><br><br>{_clip(str(content), 350)}"

        fig.add_trace(go.Scatter(
            x=[nx_val], y=[ny_val],
            mode="markers+text",
            marker=dict(
                size=62,
                color=NODE_COLORS.get(name, "#78909C"),
                line=dict(color="white", width=2),
            ),
            text=[NODE_SHORT[name]],
            textposition="middle center",
            textfont=dict(size=9, color="white", family="Arial Bold"),
            hovertext=hover,
            hoverinfo="text",
            showlegend=False,
        ))

    fig.update_layout(
        showlegend=False,
        hovermode="closest",
        margin=dict(b=20, l=5, r=5, t=50),
        xaxis=dict(
            showgrid=False, zeroline=False, showticklabels=False,
            range=[-1.3, 1.3],
        ),
        yaxis=dict(
            showgrid=False, zeroline=False, showticklabels=False,
            range=[-1.3, 1.3],
            scaleanchor="x", scaleratio=1,
        ),
        plot_bgcolor="white",
        paper_bgcolor="white",
        height=580,
        title=dict(
            text="AP Sociocultural Model — AI-Generated Future Stage  (hover nodes & edges for details)",
            font=dict(size=12, color="#546E7A"),
            x=0.5,
        ),
    )
    return fig


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("Settings")

    api_key = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-...",
        help="Used only during generation. Never stored.",
    )

    st.divider()
    st.markdown("**Generation Parameters**")
    num_agents = st.slider(
        "Expert Agents per Element", 2, 6, 3,
        help="More agents = richer diversity, more API calls.",
    )
    num_iterations = st.slider(
        "Brainstorming Rounds", 1, 5, 3,
        help="More rounds = higher quality, longer wait.",
    )

    st.divider()
    with st.expander("What is the AP Model?"):
        st.markdown("""
**Archaeological Prototyping (AP)** is a sociocultural framework that maps any technology's societal impact as 18 interconnected elements:

- **6 Nodes** — avant-garde issues, social issues, values, technology, daily spaces, institutions
- **12 Directed Arrows** — causal relationships (paradigm shifts, media influence, community formation…)

This system recruits multiple GPT agents to brainstorm each element from different disciplinary perspectives, runs a judge each round, and a final judge selects the best concept — producing a coherent *future world model* that then drives the sci-fi story.
        """)

    with st.expander("Example Themes"):
        st.markdown("""
- Dream Recording
- Neural Interface
- Memory Upload
- Synthetic Empathy
- Digital Immortality
- Emotion Marketplace
- Collective Consciousness
- Biological Printing
        """)

    st.divider()
    st.caption("Built with Streamlit · GPT-4o-mini · AP Research Framework")


# ── Main ───────────────────────────────────────────────────────────────────────
st.title("Multi-Agent AP Story Generator")
st.markdown("*Generate sci-fi stories grounded in an AI-powered sociocultural world model*")

col_input, col_btn = st.columns([5, 1])
with col_input:
    tech_input = st.text_input(
        "Technology / Theme",
        placeholder="e.g., Dream Recording, Neural Interface, Memory Upload, Synthetic Empathy",
        label_visibility="collapsed",
    )
with col_btn:
    can_run = bool(api_key and tech_input.strip())
    generate_btn = st.button(
        "✨ Generate", type="primary",
        use_container_width=True,
        disabled=not can_run,
    )

if not api_key:
    st.caption("← Enter your OpenAI API key in the sidebar to get started.")
elif not tech_input:
    st.caption("Type a technology or theme above, then click Generate.")


# ── Generation ─────────────────────────────────────────────────────────────────
if generate_btn and can_run:
    client = OpenAI(api_key=api_key)

    with st.status("Building your future world…", expanded=True) as status:

        def log_fn(msg: str):
            status.write(msg)

        ap_builder = APBuilder(
            client,
            num_agents=num_agents,
            num_iterations=num_iterations,
            log_fn=log_fn,
        )
        story_gen = StoryGenerator(client, log_fn=log_fn)

        status.write("**Phase 1 — Building the AP Sociocultural Model**")
        stage3_model = ap_builder.generate_future_stage_multi_agent(
            tech_topic=tech_input.strip()
        )

        status.write("**Phase 2 — Writing the Story**")
        outline = story_gen.generate_outline({"Stage 3": stage3_model})

        status.update(label="Generation complete!", state="complete", expanded=False)

    st.session_state["ap_model"] = stage3_model
    st.session_state["story"]    = outline
    st.session_state["topic"]    = tech_input.strip()


# ── Results ────────────────────────────────────────────────────────────────────
if "ap_model" in st.session_state and "story" in st.session_state:
    st.divider()
    topic    = st.session_state["topic"]
    ap_model = st.session_state["ap_model"]
    story    = st.session_state["story"]

    st.subheader(f"Results: *{topic}*")
    tab_model, tab_story = st.tabs(["AP World Model", "Story"])

    # ── Tab 1: AP Model ──
    with tab_model:
        fig = build_ap_graph(ap_model)
        st.plotly_chart(fig, use_container_width=True)

        col_l, col_r = st.columns(2)

        with col_l:
            st.markdown("#### Node Details")
            for node_name, content in ap_model.get("nodes", {}).items():
                with st.expander(node_name):
                    st.write(content)

        with col_r:
            st.markdown("#### Arrow Details")
            for arrow in ap_model.get("arrows", []):
                label = f"{arrow['type']}  ({arrow['source']} → {arrow['target']})"
                with st.expander(label):
                    st.write(arrow.get("definition", ""))

        st.download_button(
            "Download AP Model (JSON)",
            data=json.dumps({"Stage 3": ap_model}, indent=2, ensure_ascii=False),
            file_name=f"ap_model_{topic.replace(' ', '_')}.json",
            mime="application/json",
        )

    # ── Tab 2: Story ──
    with tab_story:
        for para in story.split("\n\n"):
            if para.strip():
                st.markdown(para.strip())
                st.markdown("")

        st.download_button(
            "Download Story (.txt)",
            data=story,
            file_name=f"story_{topic.replace(' ', '_')}.txt",
            mime="text/plain",
        )
