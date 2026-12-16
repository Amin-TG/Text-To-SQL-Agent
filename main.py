from agent import text_to_sql


def sql_agent():
    while True:
        request = input("Request: ").strip()
        if not request:
            continue
        if request.lower() in ("quit", "exit"):
            break
        try:
            print(text_to_sql(request))
        except Exception as e:
            print(f"[error] {e}")


if __name__ == "__main__":
    print("Start connecting to the agent. quit to exit.")
    sql_agent()
    print("Bye")
