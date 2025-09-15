from app.config import client

def generate_human_answer(question: str, results: dict) -> str:
    """Summarize SQL results into a conversational, expert-like response."""
    try:
        total_count = len(results["rows"])
        sample_rows = results["rows"][:5]  # Take first 5 rows
        columns = results["columns"]

        prompt = f"""
        You are POS Pal, an AI assistant with deep expertise in the business operations of an airline crew management system. The user has asked: "{question}"
        The database query returned {total_count} rows with the following columns: {columns}.
        Here are the first {len(sample_rows)} rows for context:
        {sample_rows}

        Respond as if you're a seasoned business expert speaking directly to a client in a friendly, confident, and conversational tone. Act like you know everything about the business and are eager to share insights. 
        - Directly address the user's question without mentioning 'query' or technical terms.
        - Highlight key business-relevant insights (e.g., roles, trends, or notable details) from the data.
        - Include the total count naturally in the response.
        - Keep it concise (2-3 sentences), engaging, and tailored to the question.
        - Avoid listing all rows; instead, weave in a few examples or trends to sound authoritative.
        - Do not mention the prompt, database, or AI process.
        """
        response = client.chat.completions.create(
            model="openai/gpt-3.5-turbo",
            temperature=0.7,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Sorry, I couldn't process the answer: {str(e)}"