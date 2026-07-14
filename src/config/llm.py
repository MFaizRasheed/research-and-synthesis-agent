from langchain_ollama import ChatOllama
from src.config.settings import settings


llm = ChatOllama(
    model=settings.OLLAMA_MODEL,
    base_url=settings.OLLAMA_BASE_URL,
    temperature=0.2,
    num_predict=2000,
    timeout=300,
)
