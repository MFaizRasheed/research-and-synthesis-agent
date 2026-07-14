from langchain_core.prompts import ChatPromptTemplate

from src.models.state import AgentState
from src.config.llm import llm
from src.prompts.prompts import evaluator_prompt


chain = ChatPromptTemplate.from_template(evaluator_prompt) | llm


def evaluator_agent(state: AgentState):

    print("\nEvaluator Agent Running...\n")

    response = chain.invoke({"sources": state["search_results"]})

    state["trusted_sources"] = response.content

    return state
