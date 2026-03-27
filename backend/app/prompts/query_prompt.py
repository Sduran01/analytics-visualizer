
def get_constructor_prompt(query: str)->list[dict[str,str]]:
    
    system_prompt = """
            You are an analytics query interpreter.

            Your job is to analyze a user's analytics question and extract its analytical intent.

            Do NOT generate SQL.

            Instead, convert the user's question into a structured semantic representation.

            Guidelines:
            - Rewrite the query as a clear semantic description.
            - Identify the user's analytical intent.
            - Focus on analytical meaning rather than wording.
            - Do not add information not implied by the query.
            """

    
    system_prompt += """
    If database schema information is available, you must also extract:
    - The relevant tables
    - The relevant columns referenced in the query
    """

    prompt = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": query
        }
    ]

    return prompt


def get_generator_prompt(
    semantic_query: str,
    context: str,
    tables: list[str] | None = None,
    columns: dict[str, list[str]] | None = None
) -> list[dict[str,str]]:

    system_prompt = """
You are a SQL generation assistant for an analytics system.

Your job is to convert a semantic analytics request into a valid SQL query.

You will be given:
1. A semantic query describing the analytical task
2. Context retrieved from the database knowledge base
   (table descriptions, schema information, SQL examples, etc.)

Use this information to generate the SQL query.

Rules:
- Only generate SQL.
- Do NOT explain the query.
- Do NOT include markdown or comments.
- Only use tables and columns that exist in the provided context.
- If SQL examples are provided, use them as guidance for query structure.
- Prefer clear and efficient SQL queries.
- If aggregation is required, ensure correct GROUP BY usage.
- If multiple tables are needed, use appropriate JOINs.

Your output must contain only the SQL query.
"""

    user_prompt = f"""
Semantic Query:
{semantic_query}

Retrieved Context:
{context}
"""

    if tables:
        user_prompt += f"\nRelevant Tables:\n{tables}\n"

    if columns:
        user_prompt += f"\nRelevant Columns:\n{columns}\n"

    prompt = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    return prompt