import streamlit as st
from src.helper import extract_text_from_pdf, ask_openai
from src.job_api import fetch_linkedin_jobs, fetch_naukri_jobs


st.set_page_config(page_title="Job Recommendation Agent", page_icon="🤖", layout="wide")
st.title("🤖 Job Recommendation Agent")
st.markdown("Upload your resume and get personalized job recommendations!")

uploaded_file = st.file_uploader("Upload your resume (PDF format)", type=["pdf"])

if uploaded_file:
    # --- Extract Resume Text ---
    with st.spinner("Processing your resume..."):
        resume_text = extract_text_from_pdf(uploaded_file)

    # --- Resume Summary ---
    with st.spinner("Summarizing your resume..."):
        summary = ask_openai(
            f"Summarize this resume highlighting the skills, education and experience:\n\n{resume_text}",
            max_tokens=800
        )

    # --- Skill Gaps ---
    with st.spinner("Finding skill gaps..."):
        gaps = ask_openai(
            f"Analyze this resume and highlight missing skills, certifications, and experiences needed for better job recommendations:\n\n{resume_text}",
            max_tokens=800
        )

    # --- Roadmap ---
    with st.spinner("Creating future roadmap..."):
        roadmap = ask_openai(
            f"Based on this resume, suggest a future roadmap to improve career prospects (skills to learn, certifications needed, industry exposure):\n\n{resume_text}",
            max_tokens=800
        )

    # ---------------------------------------------------------
    # DISPLAY RESULTS
    # ---------------------------------------------------------

    st.markdown("---")
    st.header("📄 Resume Summary")
    st.markdown(
        f"<div style='background-color: #000000; padding: 15px; border-radius: 10px;'>{summary}</div>",
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.header("🛠️ Skill Gaps & Missing Areas")
    st.markdown(
        f"<div style='background-color: #000000; padding: 15px; border-radius: 10px;'>{gaps}</div>",
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.header("🚀 Future Roadmap & Preparation Strategy")
    st.markdown(
        f"<div style='background-color: #000000; padding: 15px; border-radius: 10px;'>{roadmap}</div>",
        unsafe_allow_html=True
    )

    st.success("✅ Analysis Completed Successfully!")

    # ---------------------------------------------------------
    # JOB RECOMMENDATIONS
    # ---------------------------------------------------------

    if st.button("Generate Job Recommendations"):
        with st.spinner("Generating job recommendations..."):
            keywords = ask_openai(
                f"Based on this resume summary, suggest the best job titles and keywords to search for jobs. "
                f"Give a comma-separated list only, no explanation:\n\n{summary}",
                max_tokens=100
            )

            search_keywords_clean = keywords.replace("\n", "").strip()

            st.success(f"Job keywords generated successfully! **{search_keywords_clean}**")

            with st.spinner("Fetching job recommendations from LinkedIn and Naukri..."):
                linkedin_jobs = fetch_linkedin_jobs(search_keywords_clean, rows=50)
                naukri_jobs = fetch_naukri_jobs(search_keywords_clean, rows=50)

        # ------------------ LinkedIn Jobs ------------------
        st.markdown("---")
        st.header("💼 Top LinkedIn Jobs")

        if linkedin_jobs:
            for job in linkedin_jobs:
                st.markdown(f"**{job.get('title')}** at *{job.get('companyName')}*")
                st.markdown(f"- 📍 {job.get('location')}")
                st.markdown(f"- 🔗 [View Job]({job.get('link')})")
                st.markdown("---")
        else:
            st.warning("No LinkedIn jobs found.")

        # ------------------ Naukri Jobs ------------------
        st.markdown("---")
        st.header("💼 Top Naukri Jobs (India)")

        if naukri_jobs:
            for job in naukri_jobs:
                st.markdown(f"**{job.get('title')}** at *{job.get('companyName')}*")
                st.markdown(f"- 📍 {job.get('location')}")
                st.markdown(f"- 🔗 [View Job]({job.get('link')})")
                st.markdown("---")
        else:
            st.warning("No Naukri jobs found.")
