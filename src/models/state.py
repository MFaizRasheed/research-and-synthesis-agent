from typing import TypedDict


class AgentState(TypedDict):
    topic: str

    # planner
    research_plan: str

    # researcher
    search_results: list
    fetched_articles: list  # Full article content
    fetch_full_content: bool  # Whether to fetch full articles
    research_notes: str

    # synthesizer
    synthesized_notes: str

    # writer
    draft_report: str

    # editor
    edited_report: str
    final_report: str
    style_guide: str

    # publisher
    markdown_path: str
    html_path: str
    pdf_path: str
    json_path: str

    # memory
    memory_context: str