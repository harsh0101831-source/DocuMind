from app.rag.llm import generate_answer

context = """
Smishing (SMS Phishing) is the mobile version of phishing.
Attackers send text messages containing malicious links
or fake websites to steal sensitive information.
"""

question = "What is smishing and how does it work?"

answer = generate_answer(question, context)

print("Question:", question)
print("\nDocuMind Answer:\n", answer)
