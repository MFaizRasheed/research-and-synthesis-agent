from src.memory.faiss_memory import save_report, retrieve_reports


save_report(
    topic="AI developments",
    report="""
OpenAI released GPT-OSS.
Google improved Gemini.
Anthropic expanded Claude.
""",
)

print("\nREPORT SAVED\n")

docs = retrieve_reports(query="OpenAI")

print("SIMILAR REPORTS FOUND\n")

for doc in docs:
    print("Metadata:", doc.metadata)
    print("Topic:", doc.metadata.get("topic", "Unknown"))
    print("Content:")
    print(doc.page_content)
    print("-" * 50)
