import os
import time
import requests
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Multi-Agent AI Code Auditor",
    page_icon="🤖",
    layout="wide",
)

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000/api/v1")

st.title("Multi-Agent AI Code Auditor")
st.markdown(
    """
An automated code review pipeline powered by **LangGraph**, **FastAPI**, and **Gemini 3.1 Flash-Lite**.
Specialized sub-agents audit git diffs concurrently for **Security**, **Performance**, and **Documentation** risks.
"""
)

st.divider()

# Sidebar: Inputs
st.sidebar.header("Repository Parameters")
repo_path = st.sidebar.text_input(
    "Git Repository URL or Path",
    value="https://github.com/tiangolo/fastapi.git",
    help="Public GitHub URL or local repository path",
)
target_branch = st.sidebar.text_input(
    "Target Branch",
    value="master",
    help="Base branch to compare against",
)
source_branch = st.sidebar.text_input(
    "Source Branch / Commit (Optional)",
    value="HEAD",
    help="Leave empty for local working diff, or set to 'HEAD' / feature branch name",
)

run_button = st.sidebar.button("Run Multi-Agent Audit", type="primary", use_container_width=True)

# Main Content Zone
if run_button:
    if not repo_path:
        st.error("Please provide a valid repository URL or path.")
    else:
        payload = {
            "repo_path": repo_path,
            "target_branch": target_branch,
            "source_branch": source_branch if source_branch.strip() else None,
        }

        try:
            with st.spinner("Initiating LangGraph agent workflow..."):
                response = requests.post(f"{API_BASE_URL}/reviews/", json=payload, timeout=10)
                
            if response.status_code == 202:
                data = response.json()
                review_id = data["review_id"]
                st.info(f"Job accepted! Review ID: `{review_id}`. Polling sub-agents...")

                # Polling loop
                progress_bar = st.progress(0, text="Security, Performance & Docs agents auditing diff...")
                completed = False
                
                for attempt in range(1, 31):
                    time.sleep(3)
                    progress_bar.progress(min(attempt * 3, 95), text="Agents analyzing changes...")
                    
                    status_res = requests.get(f"{API_BASE_URL}/reviews/{review_id}", timeout=10)
                    if status_res.status_code == 200:
                        review_data = status_res.json()
                        job_status = review_data.get("status")

                        if job_status == "COMPLETED":
                            progress_bar.progress(100, text="Audit completed!")
                            completed = True
                            break
                        elif job_status == "FAILED":
                            st.error(f"Audit failed: {review_data.get('overall_summary')}")
                            completed = True
                            break

                if completed and review_data.get("status") == "COMPLETED":
                    st.success("✨ Multi-Agent Review Complete!")

                    # Summary Zone
                    st.subheader("📋 Executive Summary")
                    st.write(review_data.get("overall_summary", "No summary provided."))

                    # Findings Zone
                    findings = review_data.get("findings", [])
                    st.subheader(f"🔍 Identified Findings ({len(findings)})")

                    if not findings:
                        st.balloons()
                        st.success("No critical security, performance, or documentation issues found!")
                    else:
                        for idx, f in enumerate(findings, 1):
                            severity_color = {
                                "CRITICAL": "🔴",
                                "HIGH": "🟠",
                                "MEDIUM": "🟡",
                                "LOW": "🔵",
                                "INFO": "⚪",
                            }.get(f.get("severity"), "⚪")

                            with st.expander(
                                f"{severity_color} **[{f.get('category')}] {f.get('title')}** — `{f.get('file_path')}`"
                            ):
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.write(f"**Severity:** {f.get('severity')}")
                                    st.write(f"**File Path:** `{f.get('file_path')}`")
                                    if f.get("line_number"):
                                        st.write(f"**Line Number:** `{f.get('line_number')}`")
                                with col2:
                                    st.write(f"**Category:** {f.get('category')}")

                                st.markdown("---")
                                st.markdown(f"**Description:**\n{f.get('description')}")
                                st.markdown(f"**Recommendation:**\n```\n{f.get('recommendation')}\n```")

        except requests.exceptions.RequestException as e:
            st.error(f"Failed to connect to backend API at `{API_BASE_URL}`: {str(e)}")