from .config import db
from sqlalchemy.exc import SQLAlchemyError

def execute_sql_safely(query):
    """
    Executing queries via the LangChain database tool, including error catching and handling.
    """
    try:
        results = db.run(query)
        return {"status": "success", "data": results}
    except SQLAlchemyError as e:
        return {"status": "error", "message": str(e)}