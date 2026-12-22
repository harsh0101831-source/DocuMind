from app.rag.pipeline import ask_question

question = "What is smishing and how does it work?"

result = ask_question(question)

print("\nQuestion:", question)
print("\nDocuMind Answer:\n", result["answer"])

print("\nSources:")

for source in result["sources"]:
    print(
        source["document"],
        "| Page:", source["page"]
    )
