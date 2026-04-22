import streamlit as st
import plotly.graph_objects as go
from parser import extract_text
from analyzer import (
    match_skills,
    match_with_jd,
    compute_ats_score,
    generate_feedback
)
from jd_data import JOBS
from analyzer import get_keyword_density
# Inside your "if st.button('Analyze Resume'):" block, after existing output:
# 🎯 Page Config
st.set_page_config(page_title="AI Resume Analyzer", layout="wide")

# 🎯 Title
st.title("📄 AI Resume Analyzer (AI + NLP Powered)")

# 📂 Inputs
uploaded_file = st.file_uploader("Upload Resume", type=["pdf", "docx"])

# 🔥 Job Role Dropdown
job_role = st.selectbox("Select Job Role", list(JOBS.keys()))

# 🔹 Get JD + Skills from file
jd = JOBS[job_role]["description"]
jd_skills = JOBS[job_role]["skills"]

# 📄 Show JD
st.subheader("📄 Job Description")
st.write(jd)
def show_keyword_chart(resume_text: str, jd_skills: list, matched: list):

    density = get_keyword_density(resume_text, jd_skills)

    if not density:
        st.info("No matched keywords found to chart.")
        return

    skills = list(density.keys())
    counts = list(density.values())

    # Color bars: green if matched, grey if somehow present but not matched
    colors = [
        "#1D9E75" if skill in matched else "#B4B2A9"
        for skill in skills
    ]

    fig = go.Figure(go.Bar(
        x=counts,
        y=skills,
        orientation="h",           # horizontal — easier to read skill names
        marker_color=colors,
        text=counts,               # show count on each bar
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Mentions: %{x}<extra></extra>",
    ))

    fig.update_layout(
        title="Keyword Frequency in Your Resume",
        xaxis_title="Times mentioned",
        yaxis_title=None,
        yaxis=dict(autorange="reversed"),   # highest count at top
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="sans-serif", size=13),
        margin=dict(l=10, r=40, t=40, b=30),
        height=max(250, len(skills) * 36),  # scales with number of skills
        showlegend=False,
    )

    # Match the Streamlit theme
    fig.update_xaxes(showgrid=True, gridcolor="rgba(0,0,0,0.06)", zeroline=False)
    fig.update_yaxes(showgrid=False)

    st.plotly_chart(fig, use_container_width=True)
# 🚀 Main Execution
if st.button("Analyze Resume"):
    
    if not uploaded_file:
        st.warning("⚠️ Please upload a resume.")
    
    else:
        with st.spinner("🔍 Analyzing Resume with AI..."):
            
            # 🔹 Extract Resume Text
            text = extract_text(uploaded_file).lower()
            
            # 🔹 Match Skills (Semantic)
            matched, missing = match_skills(text, jd_skills)
            
            # 🔹 Similarity Score
            similarity_score = match_with_jd(text, jd)
            
            # 🔹 Final ATS Score
            final_score = compute_ats_score(matched, jd_skills, similarity_score)

            # 🔹 Feedback
            feedback = generate_feedback(final_score, missing, similarity_score)

        # 🎯 SAFE SCORE
        safe_score = max(0, min(final_score, 100))

        # 🎯 OUTPUT SECTION
        
        # 📊 ATS Score
        st.subheader("🎯 Final ATS Score")
        st.progress(safe_score / 100)
        
        st.write(f"**{safe_score}% Match**")

        # 📈 Skill Match Ratio
        if jd_skills:
            ratio = int((len(matched) / len(jd_skills)) * 100)
            st.subheader("📈 Skill Match Ratio")
            st.write(f"{ratio}% of required skills matched")

        # 📌 JD Skills
        st.subheader("📌 Required Skills for Role")
        st.write(", ".join(jd_skills))

        # 🔥 Better UI Layout
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("✅ Matching Skills")
            st.success(", ".join(matched) if matched else "No strong matches")

        with col2:
            st.subheader("❌ Missing Skills")
            st.error(", ".join(missing) if missing else "None 🎉")
        st.subheader("📊 Keyword Density")
        show_keyword_chart(text, jd_skills, matched)
        # 🤖 AI Feedback
        st.subheader("🤖 AI Feedback")
        for f in feedback:
            st.write("•", f)

        # 📄 Resume Preview
        with st.expander("📃 View Extracted Resume Text"):
            st.write(text[:1500])
