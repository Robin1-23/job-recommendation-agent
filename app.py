import streamlit as st
from src.helper import extract_text_from_pdf, ask_openai
from src.job_api import fetch_linkedin_jobs, fetch_naukri_jobs

# ------------------------------
# PAGE CONFIG & GLOBAL STYLES
# ------------------------------
st.set_page_config(
    page_title="SkillMatch AI",
    page_icon="🤖",
    layout="wide"
)

st.markdown("""
<style>
.main {
    background-color: #0E1117;
    color: white;
}
.card {
    background-color: #111;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #1f1f1f;
    box-shadow: 0px 4px 10px rgba(0,0,0,0.3);
}
.job-card {
    background-color: #0b0b0b;
    padding: 12px;
    border-radius: 8px;
    border-left: 4px solid #4CAF50;
    margin-bottom: 10px;
}
.section-title {
    font-size: 22px;
    font-weight: bold;
    margin-top: 20px;
}
</style>
""", unsafe_allow_html=True)

# ------------------------------
# HEADER
# ------------------------------
st.title("🤖 SkillMatch AI")

st.markdown("""
Upload your resume and get complete AI-powered job preparation:

- Resume summary  
- Skill gaps detection  
- Career roadmap  
- ATS resume match score  
- ATS optimized resume generator  
- Job recommendations  
- Cover letter generator  
- Interview question generator  
""")

# ------------------------------
# FILE UPLOADER
# ------------------------------
uploaded_file = st.file_uploader(
    "📄 Upload your resume (PDF format)",
    type=["pdf"]
)

# ==============================
# MAIN PROCESSING
# ==============================
if uploaded_file:

    # ------------------------------
    # EXTRACT RESUME TEXT
    # ------------------------------
    with st.spinner("Processing your resume..."):
        resume_text = extract_text_from_pdf(uploaded_file)

    # ------------------------------
    # RESUME SUMMARY
    # ------------------------------
    with st.spinner("Summarizing your resume..."):
        summary = ask_openai(
            f"Summarize this resume highlighting skills, education, and experience:\n\n{resume_text}",
            max_tokens=800
        )

    # ------------------------------
    # SKILL GAPS
    # ------------------------------
    with st.spinner("Finding skill gaps..."):
        gaps = ask_openai(
            f"Analyze this resume and highlight missing skills, certifications, and experiences:\n\n{resume_text}",
            max_tokens=800
        )

    # ------------------------------
    # CAREER ROADMAP
    # ------------------------------
    with st.spinner("Creating career roadmap..."):
        roadmap = ask_openai(
            f"Suggest a future career roadmap based on this resume:\n\n{resume_text}",
            max_tokens=800
        )

    # ------------------------------
    # DISPLAY RESULTS
    # ------------------------------
    st.markdown("---")

    st.markdown("<div class='section-title'>📄 Resume Summary</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='card'>{summary}</div>", unsafe_allow_html=True)

    st.markdown("<div class='section-title'>🛠️ Skill Gaps</div>", unsafe_allow_html=True)
    with st.expander("Click to view Skill Gaps"):
        st.markdown(f"<div class='card'>{gaps}</div>", unsafe_allow_html=True)

    st.markdown("<div class='section-title'>🚀 Career Roadmap</div>", unsafe_allow_html=True)
    with st.expander("Click to view Career Roadmap"):
        st.markdown(f"<div class='card'>{roadmap}</div>", unsafe_allow_html=True)

    st.success("✅ Resume Analysis Completed Successfully!")

    # ------------------------------
    # ATS RESUME MATCH SCORE
    # ------------------------------
    st.markdown("---")
    st.markdown("<div class='section-title'>📊 ATS Resume Match Score</div>", unsafe_allow_html=True)

    ats_job_description = st.text_area(
        "Paste Job Description for ATS Matching",
        height=200,
        placeholder="Paste job description..."
    )

    if st.button("📈 Calculate ATS Match Score"):

        if ats_job_description:
            with st.spinner("Analyzing resume match..."):
                ats_result = ask_openai(
                    f"""
                    Compare this resume with the job description and provide:

                    1. ATS Match Percentage (0–100%)
                    2. Missing Keywords/Skills
                    3. Resume Improvement Suggestions
                    4. ATS Optimization Tips

                    Format clearly.

                    RESUME:
                    {resume_text}

                    JOB DESCRIPTION:
                    {ats_job_description}
                    """,
                    max_tokens=1000
                )

            st.success("ATS Analysis Completed!")
            st.markdown(f"<div class='card'>{ats_result}</div>", unsafe_allow_html=True)

            st.download_button(
                "⬇ Download ATS Report",
                ats_result,
                file_name="ats_report.txt"
            )
        else:
            st.warning("Please paste job description.")

    # ------------------------------
    # ATS FRIENDLY RESUME GENERATOR
    # ------------------------------
    st.markdown("---")
    st.markdown("<div class='section-title'>📄 ATS-Friendly Resume Generator</div>", unsafe_allow_html=True)

    if st.button("✨ Generate ATS Optimized Resume"):

        with st.spinner("Optimizing your resume..."):
            ats_resume = ask_openai(
                f"""
                Rewrite and improve this resume to be ATS-friendly.

                Requirements:
                - Professional formatting
                - Strong action verbs
                - Keyword optimized
                - ATS compatible structure
                - Clear sections: Summary, Skills, Experience, Education, Projects
                - Improve weak areas
                - Include missing skills from gaps

                ORIGINAL RESUME:
                {resume_text}

                SKILL GAPS:
                {gaps}
                """,
                max_tokens=1500
            )

        st.success("ATS Optimized Resume Ready!")
        st.markdown(f"<div class='card'>{ats_resume}</div>", unsafe_allow_html=True)

        st.download_button(
            "⬇ Download ATS Resume",
            ats_resume,
            file_name="ats_optimized_resume.txt"
        )

    # ------------------------------
    # JOB RECOMMENDATIONS
    # ------------------------------
    st.markdown("---")

    if st.button("🚀 Generate Job Recommendations"):

        with st.spinner("Generating job keywords..."):
            keywords = ask_openai(
                f"Suggest best job titles based on this resume summary. Give comma-separated list:\n\n{summary}",
                max_tokens=100
            )

        search_keywords_clean = keywords.replace("\n", "").strip()
        st.success(f"Job keywords: **{search_keywords_clean}**")

        with st.spinner("Fetching jobs..."):
            linkedin_jobs = fetch_linkedin_jobs(search_keywords_clean, rows=50)
            naukri_jobs = fetch_naukri_jobs(search_keywords_clean, rows=50)

        st.markdown("<div class='section-title'>💼 LinkedIn Jobs</div>", unsafe_allow_html=True)

        if linkedin_jobs:
            for job in linkedin_jobs:
                st.markdown(f"""
                <div class='job-card'>
                <b>{job.get('title')}</b> at <i>{job.get('companyName')}</i><br>
                📍 {job.get('location')}<br>
                🔗 <a href="{job.get('link')}" target="_blank">View Job</a>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.warning("No LinkedIn jobs found.")

        st.markdown("<div class='section-title'>💼 Naukri Jobs (India)</div>", unsafe_allow_html=True)

        if naukri_jobs:
            for job in naukri_jobs:
                st.markdown(f"""
                <div class='job-card'>
                <b>{job.get('title')}</b> at <i>{job.get('companyName')}</i><br>
                📍 {job.get('location')}<br>
                🔗 <a href="{job.get('link')}" target="_blank">View Job</a>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.warning("No Naukri jobs found.")

    # ------------------------------
    # AI CAREER TOOLS
    # ------------------------------
    st.markdown("---")
    st.markdown("<div class='section-title'>🤖 AI Career Tools</div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    # COVER LETTER GENERATOR
    with col1:
        st.subheader("📄 Cover Letter Generator")

        job_description = st.text_area("Paste Job Description", height=200)

        if st.button("Generate Cover Letter"):
            if job_description:
                with st.spinner("Writing cover letter..."):
                    cover_letter = ask_openai(
                        f"""
                        Write a professional cover letter based on:

                        RESUME:
                        {resume_text}

                        JOB DESCRIPTION:
                        {job_description}
                        """,
                        max_tokens=1000
                    )

                st.markdown(f"<div class='card'>{cover_letter}</div>", unsafe_allow_html=True)

                st.download_button("⬇ Download", cover_letter)
            else:
                st.warning("Please paste job description.")

    # INTERVIEW QUESTION GENERATOR
    with col2:
        st.subheader("🎯 Interview Question Generator")

        if st.button("Generate Interview Questions"):
            with st.spinner("Generating questions..."):
                interview_questions = ask_openai(
                    f"""
                    Generate interview questions based on this resume:

                    - Technical Questions
                    - Behavioral Questions
                    - Project-based Questions

                    RESUME:
                    {resume_text}
                    """,
                    max_tokens=1000
                )

            st.markdown(f"<div class='card'>{interview_questions}</div>", unsafe_allow_html=True)

            st.download_button("⬇ Download", interview_questions)

# ------------------------------
# FOOTER
# ------------------------------
st.markdown("---")
st.markdown("Built with ❤️ by Robin")
