# Lab 6: Math-solving chatbot using LLM (OpenAI)
# Saves conversation to file
# :contentReference[oaicite:1]{index=1}

import os
from openai import OpenAI
from datetime import datetime

# ---------------- CONFIG ----------------
MODEL = "gpt-4.1-mini"   # fast, good for math
LOG_FILE = "lab6_chat_log.txt"
# --------------------------------------

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = (
    "You are a math tutor chatbot. "
    "Solve the user's math problem correctly. "
    "Show clear steps and final answer."
)

def ask_math(question: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question},
        ],
        temperature=0
    )
    return response.choices[0].message.content.strip()

def save_log(question, answer):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"\n[{datetime.now()}]\n")
        f.write(f"Q: {question}\n")
        f.write(f"A:\n{answer}\n")

def main():
    print("Math Chatbot (type 'exit' to quit)\n")

    while True:
        q = input("Question: ")
        if q.lower() == "exit":
            break

        answer = ask_math(q)
        print("\nAnswer:\n", answer, "\n")

        save_log(q, answer)

    print("Session saved to", LOG_FILE)

if __name__ == "__main__":
    main()
