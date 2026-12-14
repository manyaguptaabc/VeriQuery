"""General conversational responses for VeriQuery."""

from src.llm.gemini_client import generate_response


def generate_general_response(user_question: str) -> str:
    """Generate an explanation of VeriQuery's capabilities."""

    if not user_question or not user_question.strip():
        raise ValueError("User question cannot be empty.")

    prompt = f"""
You are VeriQuery, an AI-powered business intelligence assistant.

You can help users with:
- Business data analysis
- Revenue and sales analysis
- Product category performance
- Customer segmentation
- SQL-based analytics using the available database

Explain your capabilities clearly and honestly.
Do not claim to have performed a database query unless one was executed.
Keep the response simple and concise.

User question: {user_question}
"""

    return generate_response(prompt)
