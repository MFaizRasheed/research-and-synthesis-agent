"""Streamlit Web UI for the Research & Synthesis Agent."""

import sys
import os
from pathlib import Path
from datetime import datetime
from typing import Optional

import streamlit as st
from streamlit.components.v1 import html

from src.graph.workflow import workflow
from src.utils.validation import validate_workflow_input
from src.config.settings import settings


# Page config
st.set_page_config(
    page_title="Research & Synthesis Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)


# Session state for storing results
if "research_history" not in st.session_state:
    st.session_state.research_history = []

if "current_result" not in st.session_state:
    st.session_state.current_result = None


def run_research(topic: str, style_guide: str, fetch_full_content: bool, search_provider: str):
    """Run the research workflow."""
    # Validate input
    validated_state = validate_workflow_input(
        topic,
        style_guide=style_guide,
        fetch_full_content=fetch_full_content,
        search_provider=search_provider,
    )

    # Build initial state
    state = {
        **validated_state,
        "research_plan": "",
        "search_results": [],
        "fetched_articles": [],
        "research_notes": "",
        "synthesized_notes": "",
        "draft_report": "",
        "edited_report": "",
        "final_report": "",
        "markdown_path": "",
        "html_path": "",
        "pdf_path": "",
        "json_path": "",
        "memory_context": "",
    }

    # Run workflow
    result = workflow.invoke(state)

    return result


def render_markdown_content(content: str):
    """Render markdown content with proper formatting."""
    st.markdown(content)


def main():
    """Main Streamlit app."""

    # Sidebar navigation
    st.sidebar.title("🔬 Research Agent")
    st.sidebar.markdown("---")

    # Navigation
    page = st.sidebar.radio(
        "Navigation",
        ["Home", "Run Research", "History", "Settings"],
    )

    st.sidebar.markdown("---")

    # Quick info
    st.sidebar.markdown("### ℹ️ Info")
    st.sidebar.info(
        f"""
        **Model:** {settings.OLLAMA_MODEL}

        **Output:** {settings.output_path.name}
        """
    )

    # Page routing
    if page == "Home":
        render_home_page()
    elif page == "Run Research":
        render_research_page()
    elif page == "History":
        render_history_page()
    elif page == "Settings":
        render_settings_page()


def render_home_page():
    """Render the home page."""
    st.title("🔬 Research & Synthesis Agent")

    st.markdown("""
    Welcome to the **Research & Synthesis Agent** - a multi-agent pipeline that produces
    comprehensive reports from any topic.
    """)

    st.markdown("### 🚀 Quick Start")
    st.markdown("""
    1. Go to **Run Research** in the sidebar
    2. Enter your research topic
    3. Choose style and options
    4. Click **Generate Report**
    """)

    # Features
    st.markdown("### ✨ Features")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("#### 🔍 Smart Research")
        st.markdown("Web search with multiple providers (Tavily, DuckDuckGo, Serper)")

    with col2:
        st.markdown("#### ✍️ Multiple Styles")
        st.markdown("Default, Newsletter, or Academic writing styles")

    with col3:
        st.markdown("#### 📄 Multiple Outputs")
        st.markdown("Markdown, HTML, PDF, and JSON formats")

    # Recent activity
    if st.session_state.research_history:
        st.markdown("### 📜 Recent Research")
        for i, item in enumerate(reversed(st.session_state.research_history[-5:])):
            with st.expander(f"🔍 {item['topic']}"):
                st.markdown(f"**Topic:** {item['topic']}")
                st.markdown(f"**Style:** {item['style_guide']}")
                st.markdown(f"**Date:** {item['timestamp']}")
                if item.get("status") == "completed":
                    st.success("Completed ✓")
                else:
                    st.error(f"Failed: {item.get('error', 'Unknown error')}")


def render_research_page():
    """Render the research page."""
    st.title("🔍 Run Research")

    # Input form
    with st.form("research_form"):
        topic = st.text_input(
            "Research Topic",
            placeholder="e.g., AI developments this week",
            help="Enter the topic you want to research",
        )

        col1, col2 = st.columns(2)

        with col1:
            style_guide = st.selectbox(
                "Style Guide",
                ["default", "newsletter", "academic"],
                help="Choose the writing style for the report",
            )

        with col2:
            search_provider = st.selectbox(
                "Search Provider",
                ["tavily", "duckduckgo", "serper"],
                help="Choose the search provider",
            )

        fetch_full_content = st.checkbox(
            "Fetch Full Article Content",
            help="Fetch full content from search results (slower but more comprehensive)",
        )

        submit_button = st.form_submit_button("Generate Report", type="primary")

    if submit_button:
        if not topic:
            st.error("Please enter a research topic")
            return

        # Run research
        try:
            with st.spinner("🔬 Running research pipeline... This may take a few minutes."):
                result = run_research(topic, style_guide, fetch_full_content, search_provider)

            # Store result
            st.session_state.current_result = result
            st.session_state.research_history.append({
                "topic": topic,
                "style_guide": style_guide,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "status": "completed",
                "result": result,
            })

            st.success("Research completed successfully! ✓")

            # Display results
            st.markdown("### 📄 Output Files")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                if result.get("markdown_path"):
                    st.info(f"📝 [Markdown]({result.get('markdown_path')})")
                else:
                    st.info("📝 Markdown: N/A")

            with col2:
                if result.get("html_path"):
                    st.info(f"🌐 [HTML]({result.get('html_path')})")
                else:
                    st.info("🌐 HTML: N/A")

            with col3:
                if result.get("pdf_path"):
                    st.info(f"📕 [PDF]({result.get('pdf_path')})")
                else:
                    st.info("📕 PDF: N/A")

            with col4:
                if result.get("json_path"):
                    st.info(f"📋 [JSON]({result.get('json_path')})")
                else:
                    st.info("📋 JSON: N/A")

            # Show report preview
            if result.get("final_report"):
                st.markdown("### 📊 Report Preview")
                with st.expander("View Full Report", expanded=True):
                    st.markdown(result["final_report"])

        except Exception as e:
            st.error(f"Error: {str(e)}")
            st.session_state.research_history.append({
                "topic": topic,
                "style_guide": style_guide,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "status": "failed",
                "error": str(e),
            })

    # Show current result if exists
    if st.session_state.current_result:
        st.markdown("---")
        st.markdown("### 📜 Previous Result")

        result = st.session_state.current_result
        if result.get("final_report"):
            with st.expander("View Previous Report"):
                st.markdown(result["final_report"])


def render_history_page():
    """Render the history page."""
    st.title("📜 Research History")

    # List files from output folder
    folder = settings.output_path

    if not folder.exists():
        st.warning("No output folder found")
        return

    # Find all report files
    reports = []
    for ext in ["*.md", "*.html", "*.pdf", "*.json"]:
        reports.extend(folder.glob(ext))

    # Sort by modification time
    reports.sort(key=lambda x: x.stat().st_mtime, reverse=True)

    if not reports:
        st.warning("No reports found in output folder")
        return

    # Group by date
    from collections import defaultdict
    by_date = defaultdict(list)

    for report in reports:
        date = datetime.fromtimestamp(report.stat().st_mtime).strftime("%Y-%m-%d")
        by_date[date].append(report)

    # Display
    for date, files in by_date.items():
        st.markdown(f"### 📅 {date}")

        for file in files:
            col1, col2, col3 = st.columns([2, 1, 1])

            with col1:
                st.markdown(f"**{file.name}**")

            with col2:
                st.caption(file.suffix[1:].upper())

            with col3:
                if file.suffix == ".md":
                    if st.button("View", key=str(file)):
                        content = file.read_text(encoding="utf-8")
                        st.markdown(content)
                elif file.suffix == ".json":
                    if st.button("View", key=str(file)):
                        import json
                        content = file.read_text(encoding="utf-8")
                        data = json.loads(content)
                        st.json(data)
                else:
                    st.caption("Open externally")

        st.markdown("---")

    # Session history
    if st.session_state.research_history:
        st.markdown("### 💾 Session History")

        for i, item in enumerate(reversed(st.session_state.research_history)):
            status_icon = "✓" if item.get("status") == "completed" else "✗"
            status_color = "green" if item.get("status") == "completed" else "red"

            with st.expander(f"{status_icon} {item['topic']} - {item['timestamp']}"):
                st.markdown(f"**Topic:** {item['topic']}")
                st.markdown(f"**Style:** {item['style_guide']}")
                st.markdown(f"**Status:** :{status_color}[{item.get('status', 'unknown').upper()}]")

                if item.get("error"):
                    st.markdown(f"**Error:** {item['error']}")

                if item.get("result") and item["result"].get("final_report"):
                    if st.button("View Report", key=f"view_{i}"):
                        st.markdown(item["result"]["final_report"])


def render_settings_page():
    """Render the settings page."""
    st.title("⚙️ Settings")

    st.markdown("### Configuration")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Model Settings**")
        st.info(f"Model: `{settings.OLLAMA_MODEL}`")
        st.info(f"Base URL: `{settings.OLLAMA_BASE_URL}`")

    with col2:
        st.markdown("**Output Settings**")
        st.info(f"Output Folder: `{settings.output_path}`")
        st.info(f"Default Style: `{settings.DEFAULT_STYLE}`")
        st.info(f"Default Provider: `{settings.DEFAULT_SEARCH_PROVIDER}`")

    st.markdown("---")

    st.markdown("### Available Options")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Style Guides")
        st.markdown("""
        - **default**: Professional, 800-1500 words
        - **newsletter**: Casual, 1000-2000 words
        - **academic**: Formal, 2000-4000 words
        """)

    with col2:
        st.markdown("#### Search Providers")
        st.markdown("""
        - **tavily**: Web search (requires API key)
        - **duckduckgo**: Web search (free)
        - **serper**: Google search (requires API key)
        """)

    # Clear history
    st.markdown("---")
    if st.button("Clear Session History"):
        st.session_state.research_history = []
        st.session_state.current_result = None
        st.success("History cleared!")
        st.rerun()


if __name__ == "__main__":
    main()