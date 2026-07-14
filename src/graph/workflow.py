from langgraph.graph import StateGraph, END

from src.models.state import AgentState

from src.agents.memory_agent import memory_agent
from src.agents.planner import planner_agent
from src.agents.researcher import researcher_agent
from src.agents.synthesizer import synthesizer_agent
from src.agents.writer import writer_agent
from src.agents.editor import editor_agent
from src.agents.publisher import publisher_agent


graph = StateGraph(AgentState)

graph.add_node("memory", memory_agent)

graph.add_node("planner", planner_agent)

graph.add_node("researcher", researcher_agent)

graph.add_node("synthesizer", synthesizer_agent)

graph.add_node("writer", writer_agent)

graph.add_node("editor", editor_agent)

graph.add_node("publisher", publisher_agent)

graph.set_entry_point("memory")

graph.add_edge("memory", "planner")

graph.add_edge("planner", "researcher")

graph.add_edge("researcher", "synthesizer")

graph.add_edge("synthesizer", "writer")

graph.add_edge("writer", "editor")

graph.add_edge("editor", "publisher")

graph.add_edge("publisher", END)

workflow = graph.compile()