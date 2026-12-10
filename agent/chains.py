from langchain_core.output_parsers import StrOutputParser
from .prompts import query_prompt,repair_prompt,semantic_prompt
from pydantic import BaseModel, Field
from typing import Optional
from .config import model


class SemanticCheck(BaseModel):
    """Structured output for the semantic review step."""

    need_change: bool = Field(
        default=False,
        description=(
            "True only if the current query is logically incorrect for the "
            "user's request or produced an unexpected result caused by a "
            "logical error (wrong JOIN, wrong filter, wrong aggregation). "
            "False if the query correctly answers the request, even when the "
            "result is legitimately empty."
        ),
    )
    new_query: Optional[str] = Field(
        default=None,
        description=(
            "The corrected SQLite SELECT statement. Must be filled only when "
            "need_change is True. Must be None when need_change is False. "
            "Do not include explanations, markdown, or a trailing semicolon."
        ),
    )
    
semantic_model = model.with_structured_output(SemanticCheck)
    
query_chain = query_prompt | model | StrOutputParser()
repair_chain = repair_prompt | model | StrOutputParser()
semantic_chain = semantic_prompt | semantic_model