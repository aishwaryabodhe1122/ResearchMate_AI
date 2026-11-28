from pprint import pprint

from app.services.rag_service import answer_question

question = "What is the capital of Japan?"

result = answer_question(question)

print("\n========== QUESTION ==========")
print(result["question"])

print("\n========== AI ANSWER ==========")
print(result["answer"])

print("\n========== SOURCES ==========")
pprint(result["sources"])
