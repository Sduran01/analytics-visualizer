
def get_constructor_prompt(query: str, use_schema: bool = False):
    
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

    if use_schema:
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