
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from fastapi.encoders import jsonable_encoder

from src.llm.sql_generator import generate_sql
from src.guardrails.sql_validator import validate_sql
from src.database.connection import readonly_engine


router = APIRouter(
    prefix="/text-to-sql",
    tags=["Text-to-SQL"]
)


class TextToSQLRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=500
    )


class TextToSQLResponse(BaseModel):
    question: str
    generated_sql: str
    results: list[dict]


@router.post("/query", response_model=TextToSQLResponse)
def text_to_sql_query(request: TextToSQLRequest):

    question = request.question.strip()

    if len(question) < 3:
        raise HTTPException(
            status_code=422,
            detail="Please enter a valid business question."
        )

    # Step 1: Generate SQL using Gemini.
    try:
        generated_sql = generate_sql(question)

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="SQL generation failed. Please try again."
        )

    # Step 2: Validate the generated SQL.
    try:
        safe_sql = validate_sql(generated_sql)

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Generated SQL failed security validation."
        )

    # Step 3: Execute using the read-only database connection.
    try:
        with readonly_engine.begin() as connection:

            # Make this transaction read-only.
            connection.execute(
                text("SET TRANSACTION READ ONLY")
            )

            # Limit query execution time to 10 seconds.
            connection.execute(
                text("SET LOCAL statement_timeout = '10s'")
            )

            result = connection.execute(
                text(safe_sql)
            )

            rows = result.mappings().all()

            results = jsonable_encoder(
                [dict(row) for row in rows]
            )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Database query execution failed."
        )

    # Step 4: Return the response.
    return TextToSQLResponse(
        question=question,
        generated_sql=safe_sql,
        results=results
    )
