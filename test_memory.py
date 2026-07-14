from src.memory.faiss_memory import retrieve_reports

docs = retrieve_reports(query="AI developments")

print()

for doc in docs:
    print("Topic:", doc.metadata.get("topic"))
    print()
    print(doc.page_content[:500])
    print("-" * 80)
