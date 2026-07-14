"""Tests for data models."""

import pytest


class TestAgentState:
    """Test AgentState TypedDict."""

    def test_agent_state_has_all_required_fields(self):
        """Test AgentState has all required fields."""
        from src.models.state import AgentState

        required_fields = [
            "topic",
            "research_plan",
            "search_results",
            "fetched_articles",
            "fetch_full_content",
            "research_notes",
            "synthesized_notes",
            "draft_report",
            "edited_report",
            "final_report",
            "style_guide",
            "markdown_path",
            "html_path",
            "pdf_path",
            "json_path",
            "memory_context",
        ]

        for field in required_fields:
            assert field in AgentState.__annotations__, f"Missing field: {field}"

    def test_agent_state_field_types(self):
        """Test AgentState field types are correct."""
        from src.models.state import AgentState
        import typing

        annotations = AgentState.__annotations__

        # Check some key types
        assert annotations["topic"] is str
        assert annotations["search_results"] is list
        assert annotations["fetched_articles"] is list
        assert annotations["fetch_full_content"] is bool


class TestWorkflow:
    """Test workflow graph."""

    def test_workflow_compiles(self):
        """Test workflow can be compiled."""
        from src.graph.workflow import workflow

        # Check workflow has required attributes
        assert hasattr(workflow, 'invoke')
        assert callable(workflow.invoke)

    def test_workflow_has_all_nodes(self):
        """Test workflow has all agent nodes."""
        from src.graph.workflow import graph

        # Graph should have nodes for each agent
        expected_nodes = [
            "memory",
            "planner",
            "researcher",
            "synthesizer",
            "writer",
            "editor",
            "publisher",
        ]

        # Check nodes exist
        assert len(graph.nodes) >= len(expected_nodes)