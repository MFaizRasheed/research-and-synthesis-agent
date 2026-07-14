"""Tests for agent modules."""

import pytest
from unittest.mock import patch, MagicMock


class TestAgentModules:
    """Test all agent modules are importable."""

    def test_memory_agent_importable(self):
        """Test memory_agent can be imported."""
        from src.agents.memory_agent import memory_agent
        assert callable(memory_agent)

    def test_planner_agent_importable(self):
        """Test planner_agent can be imported."""
        from src.agents.planner import planner_agent
        assert callable(planner_agent)

    def test_researcher_agent_importable(self):
        """Test researcher_agent can be imported."""
        from src.agents.researcher import researcher_agent
        assert callable(researcher_agent)

    def test_synthesizer_agent_importable(self):
        """Test synthesizer_agent can be imported."""
        from src.agents.synthesizer import synthesizer_agent
        assert callable(synthesizer_agent)

    def test_writer_agent_importable(self):
        """Test writer_agent can be imported."""
        from src.agents.writer import writer_agent
        assert callable(writer_agent)

    def test_editor_agent_importable(self):
        """Test editor_agent can be imported."""
        from src.agents.editor import editor_agent
        assert callable(editor_agent)

    def test_publisher_agent_importable(self):
        """Test publisher_agent can be imported."""
        from src.agents.publisher import publisher_agent
        assert callable(publisher_agent)


class TestMemoryAgent:
    """Test memory agent functionality."""

    def test_memory_agent_returns_dict(self, sample_agent_state):
        """Test memory_agent returns a dictionary."""
        from src.agents.memory_agent import memory_agent

        with patch("src.agents.memory_agent.retrieve_reports", return_value=[]):
            result = memory_agent(sample_agent_state)

            assert isinstance(result, dict)
            assert "memory_context" in result


class TestPublisherAgent:
    """Test publisher agent functionality."""

    def test_publisher_agent_creates_markdown(self, sample_agent_state, tmp_path):
        """Test publisher creates markdown file."""
        from src.agents.publisher import publisher_agent

        sample_agent_state["final_report"] = "# Test Report\n\nThis is test content."

        with patch("src.agents.publisher.OUTPUT_DIR", tmp_path):
            result = publisher_agent(sample_agent_state)

            assert "markdown_path" in result
            markdown_file = tmp_path / "report.md"
            assert markdown_file.exists()

    def test_publisher_agent_creates_json(self, sample_agent_state, tmp_path):
        """Test publisher creates JSON file."""
        from src.agents.publisher import publisher_agent

        sample_agent_state["final_report"] = "# Test Report\n\nContent"

        with patch("src.agents.publisher.OUTPUT_DIR", tmp_path):
            result = publisher_agent(sample_agent_state)

            assert "json_path" in result
            json_file = tmp_path / "report.json"
            assert json_file.exists()


class TestWorkflow:
    """Test workflow pipeline."""

    def test_workflow_has_all_nodes(self):
        """Test workflow graph has all required nodes."""
        from src.graph.workflow import graph

        node_names = list(graph.nodes.keys())

        assert "memory" in node_names
        assert "planner" in node_names
        assert "researcher" in node_names
        assert "synthesizer" in node_names
        assert "writer" in node_names
        assert "editor" in node_names
        assert "publisher" in node_names