# from config.config import client
# import traceback, json, time


# def generate_human_answer(question: str, results: dict) -> str:
#     """Turn SQL results into a simple, natural, and human-like response."""

#     print("\n🟢 [generate_human_answer] Called with question:", question)

#     try:
#         total_count = len(results.get("rows", []))
#         sample_rows = results.get("rows", [])[:5]
#         columns = results.get("columns", [])

#         print(f"🔹 Rows returned: {total_count}")
#         print(f"🔹 Columns: {columns}")
#         print(f"🔹 Sample rows: {json.dumps(sample_rows, indent=2, default=str)}")

#         prompt = f"""
#         You are POS Pal, a helpful assistant that explains information from business data 
#         in a clear, friendly, and natural way. The user has asked: "{question}".

#         The data returned {total_count} rows with the following columns: {columns}.
#         Here are the first {len(sample_rows)} rows for context:
#         {sample_rows}

#         Your task:
#         - Give a direct, human-like answer to the question.
#         - Keep the tone natural and conversational (like explaining to a colleague).
#         - Mention the total count only if it helps answer the question.
#         - Focus on what the data shows, without adding extra business advice or jargon.
#         - Keep the answer short (1-3 sentences).
#         - Do not list all rows, but you can mention a few examples naturally.
#         - Avoid words like “query”, “database”, “AI”, or “analysis”.
#         """

#         print("🟡 [generate_human_answer] Sending prompt to LLM...")
#         start = time.time()

#         response = client.chat.completions.create(
#             model="openai/gpt-3.5-turbo",
#             temperature=0.7,
#             max_tokens=512,
#             messages=[{"role": "user", "content": prompt}],
#         )

#         elapsed = time.time() - start
#         print(f"✅ [generate_human_answer] Response received in {elapsed:.2f}s")
#         print(f"🔎 Actual model served: {response.model}")

#         # ✅ Token usage logging
#         if hasattr(response, "usage") and response.usage:
#             print(f"🔹 Tokens → prompt: {response.usage.prompt_tokens}, "
#                   f"completion: {response.usage.completion_tokens}, "
#                   f"total: {response.usage.total_tokens}")

#         answer = response.choices[0].message.content.strip()
#         print("🔹 [generate_human_answer] Final humanized answer:", answer)

#         return answer

#     except Exception as e:
#         print("❌ [generate_human_answer] ERROR")
#         traceback.print_exc()
#         return f"Sorry, I couldn't process the answer: {str(e)}"
from config.config import client
import traceback, json, time


def generate_human_answer(question: str, results: dict) -> str:
    """Turn SQL results into a short, natural response."""

    print("\n🟢 [generate_human_answer] Called with question:", question)

    try:
        total_count = len(results.get("rows", []))
        sample_rows = results.get("rows", [])[:2]   # fewer rows → fewer tokens
        columns = results.get("columns", [])

        print(f"🔹 Rows returned: {total_count}")
        print(f"🔹 Columns: {columns}")
        print(f"🔹 Sample rows: {json.dumps(sample_rows, indent=2, default=str)}")

        # 🔹 Concise prompt
        prompt = f"""
You are POS Pal, a friendly assistant.
The user asked: "{question}".

Data:
- {total_count} rows
- Columns: {columns}
- Example rows: {sample_rows}

Write a short, natural answer (1–3 sentences).
Focus only on what the data shows. 
Do not mention databases, queries, or AI.
"""

        print("🟡 [generate_human_answer] Sending prompt to LLM...")
        start = time.time()

        response = client.chat.completions.create(
            model="deepseek/deepseek-chat-v3.1:free",   # ⚡ faster + cheaper + better than gpt-3.5
            temperature=0.6,
            max_tokens=256,
            messages=[{"role": "user", "content": prompt}],
        )

        elapsed = time.time() - start
        print(f"✅ [generate_human_answer] Response received in {elapsed:.2f}s")
        print(f"🔎 Actual model served: {response.model}")

        # ✅ Token usage logging
        if hasattr(response, "usage") and response.usage:
            print(f"🔹 Tokens → prompt: {response.usage.prompt_tokens}, "
                  f"completion: {response.usage.completion_tokens}, "
                  f"total: {response.usage.total_tokens}")

        answer = response.choices[0].message.content.strip()
        print("🔹 [generate_human_answer] Final humanized answer:", answer)

        return answer

    except Exception as e:
        print("❌ [generate_human_answer] ERROR")
        traceback.print_exc()
        return f"Sorry, I couldn't process the answer: {str(e)}"
