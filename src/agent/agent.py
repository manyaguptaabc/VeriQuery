"""VeriQuery Agentic AI controller."""

from sqlalchemy import text

from src.llm.gemini_client import generate_response
from src.llm.sql_generator import generate_sql
from src.guardrails.sql_validator import validate_sql
from src.database.connection import readonly_engine
from src.agent.responses import generate_general_response


def understand_question(user_question: str) -> str:
    """Identify the capability required for a user question."""

    if not user_question or not user_question.strip():
        raise ValueError("User question cannot be empty.")

    prompt = f"""
You are the planning component of VeriQuery.

Select exactly one capability:

1. SQL_QUERY:
For questions requiring business data, database queries,
revenue, sales, products, customers or analytics.

2. GENERAL_RESPONSE:
For greetings, questions about VeriQuery, its capabilities,
and general conversational questions.

3. CLARIFICATION:
For incomplete or ambiguous questions that need more details.

Return the capability name and a short reason.

User question: {user_question}
"""

    return generate_response(prompt)


def execute_sql_tool(user_question: str) -> dict:
    """Generate, validate and safely execute a business SQL query."""

    generated_sql = generate_sql(user_question)
    safe_sql = validate_sql(generated_sql)

    with readonly_engine.begin() as connection:
        connection.execute(text("SET TRANSACTION READ ONLY"))
        connection.execute(text("SET LOCAL statement_timeout = '10s'"))

        result = connection.execute(text(safe_sql))
        rows = [dict(row) for row in result.mappings().all()]

    return {
        "question": user_question,
        "sql": safe_sql,
        "results": rows
    }


def run_agent(user_question: str) -> dict:
    """Main controller for the VeriQuery AI agent."""

    if not user_question or not user_question.strip():
        raise ValueError("User question cannot be empty.")

    plan = understand_question(user_question)
    selected_plan = plan.upper()

    if "SQL_QUERY" in selected_plan:
        result = execute_sql_tool(user_question)

        return {
            "question": user_question,
            "capability": "SQL_QUERY",
            "plan": plan,
            "sql": result["sql"],
            "results": result["results"],
            "status": "success"
        }

    if "GENERAL_RESPONSE" in selected_plan:
        answer = generate_general_response(user_question)

        return {
            "question": user_question,
            "capability": "GENERAL_RESPONSE",
            "plan": plan,
            "answer": answer,
            "results": [],
            "status": "success"
        }

    return {
        "question": user_question,
        "capability": "CLARIFICATION",
        "plan": plan,
        "answer": "Could you please provide more details about your question?",
        "results": [],
        "status": "needs_clarification"
    }
