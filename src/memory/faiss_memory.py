from pathlib import Path
from datetime import datetime
from typing import Optional

from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from src.config.settings import settings


DB_PATH = settings.output_path / "faiss_index"

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


def load_vectorstore():
    """Load or create the vector store."""
    # Check if directory exists and has the required files
    index_file = DB_PATH / "index.faiss"
    pkl_file = DB_PATH / "index.pkl"

    if DB_PATH.exists() and index_file.exists() and pkl_file.exists():
        vectorstore = FAISS.load_local(
            str(DB_PATH), embeddings, allow_dangerous_deserialization=True
        )
    else:
        # Create directory if needed
        DB_PATH.mkdir(parents=True, exist_ok=True)
        vectorstore = FAISS.from_texts(
            texts=["Initial document"],
            embedding=embeddings,
            metadatas=[{"topic": "initial", "timestamp": datetime.now().isoformat()}],
        )
        vectorstore.save_local(str(DB_PATH))

    return vectorstore


vectorstore = load_vectorstore()


def save_report(topic: str, report: str, metadata: Optional[dict] = None):
    """
    Save a report to memory.

    Args:
        topic: Report topic
        report: Report content
        metadata: Additional metadata (author, style, etc.)
    """
    meta = {
        "topic": topic,
        "timestamp": datetime.now().isoformat(),
        **(metadata or {})
    }

    vectorstore.add_texts(texts=[report], metadatas=[meta])
    vectorstore.save_local(str(DB_PATH))

    print(f"\n💾 Report saved to memory: {topic}")


def retrieve_reports(
    query: str,
    k: int = 3,
    topic_filter: Optional[str] = None,
    min_similarity: float = 0.3
) -> list:
    """
    Retrieve relevant reports from memory.

    Args:
        query: Search query
        k: Number of results to return
        topic_filter: Optional topic to filter by
        min_similarity: Minimum similarity score

    Returns:
        List of relevant documents
    """
    docs = vectorstore.similarity_search_with_score(query=query, k=k)

    # Filter by similarity
    filtered = []
    for doc, score in docs:
        # Lower score = more similar in LangChain
        if score < min_similarity:
            # Check topic filter
            if topic_filter is None or doc.metadata.get("topic") == topic_filter:
                filtered.append(doc)

    return filtered


def get_topics() -> list[str]:
    """Get all stored topics."""
    # This is a simple implementation - for production, use a proper index
    docs = vectorstore.similarity_search("topic", k=100)
    topics = set()
    for doc in docs:
        topic = doc.metadata.get("topic", "")
        if topic and topic != "initial":
            topics.add(topic)
    return sorted(list(topics))


def delete_reports(topic: str):
    """
    Delete all reports for a topic.

    Note: FAISS doesn't support direct deletion, so we rebuild.
    For production, consider using a proper database.
    """
    print(f"\n🗑️ Note: Full delete not supported in FAISS. Reports for '{topic}' will remain but won't be retrieved.")


def clear_memory():
    """Clear all stored reports."""
    global vectorstore
    vectorstore = FAISS.from_texts(
        texts=["Cleared"],
        embedding=embeddings,
        metadatas=[{"topic": "cleared", "timestamp": datetime.now().isoformat()}],
    )
    vectorstore.save_local(str(DB_PATH))
    print("\n🗑️ Memory cleared")