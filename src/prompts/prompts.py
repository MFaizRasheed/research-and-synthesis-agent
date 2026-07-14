planner_prompt = """
You are an expert research planner.

Topic:
{topic}

Create:

1. Main areas to investigate.
2. Important questions.
3. Search strategy.

Return a detailed research plan.
"""


research_prompt = """
You are a professional researcher.

Topic:

{topic}

Research Plan:

{research_plan}

Relevant previous reports:

{memory_context}

Use the research plan to guide your investigation.
Use these previous reports if they are useful, but verify facts with web search.

Produce detailed research notes.
"""


synthesizer_prompt = """
You are an expert research synthesizer.

Previous relevant reports:

{memory_context}

Research Notes:

{research_notes}

Search Results:

{search_results}

Your task is to:
1. Evaluate source credibility - reject spam, low quality blogs, clickbait
2. Prefer trusted sources: Reuters, OpenAI, MIT, Google, Nature, arXiv
3. Extract key takeaways from trusted sources
4. Verify information across multiple sources
5. Synthesize into detailed structured notes

Create detailed synthesized notes with source attribution.
"""

writer_prompt = """
You are an expert technical writer.

Using the notes below, write a professional report.

Sections:

# Introduction

# Major Developments

# Analysis

# Risks

# Future Outlook

# Conclusion

Notes:

{notes}

Return markdown.
"""


editor_prompt = """
You are a professional editor.

Style Guide:
{style_guide}

Review the report below.

Tasks:

1. Apply the style guide requirements (tone, length, formatting)
2. Correct grammar and spelling.
3. Remove duplicated information.
4. Improve clarity and flow.
5. Improve transitions between sections.
6. Keep markdown formatting.
7. Ensure consistent tone throughout.

Report:

{report}

Return the improved markdown report.
"""


editor_review_prompt = """
You are a professional editor.

Style Guide:
{style_guide}

The report has been edited. Now incorporate the following human feedback:

Feedback:
{feedback}

Edited Report:
{report}

Tasks:
1. Apply the feedback to improve the report
2. Maintain the style guide requirements
3. Keep markdown formatting
4. Ensure the final report is improved

Return the final improved markdown report.
"""
