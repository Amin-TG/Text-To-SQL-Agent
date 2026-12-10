from .chains import query_chain,repair_chain,semantic_chain
from .db import execute_sql_safely


def text_to_sql(request , max_syntactic_reflection = 3):
    query = query_chain.invoke(request)

    if query == "CANNOT_ANSWER":
        return "[generate] schema cannot answer this request"
    
    result = execute_sql_safely(query)
    if result['status'] == "error":
        print("[repair] syntactic error detected, entering repair loop:")
        for i in range(max_syntactic_reflection):
            query = repair_chain.invoke({"question" : request , "sql" : query})
            result = execute_sql_safely(query)
            print(f"[repair] attempt {i+1}/{max_syntactic_reflection} : " , result['status'])
            if result['status'] != "error":
                break
        else:
            return f"[repair] exhausted after {max_syntactic_reflection} attempts."
                
                
    semantic_review = semantic_chain.invoke({"request" : request , "sql" : query , "result" : result["data"]})

    if semantic_review.need_change:
        print("[semantic] logic mismatch detected, trying corrected query:")
        original_res = result
        result = execute_sql_safely(semantic_review.new_query)
        if result['status'] == "error":
            print("[semantic] corrected query failed to execute, returning original result:")
            return original_res
            
        return result
    
    return result