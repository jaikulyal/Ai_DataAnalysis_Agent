from custom_agent import run_query

print("🔥 Custom AI Agent Ready (No LangChain Issues!)")

while True:
    query = input("\nAsk: ")

    if query.lower() == "exit":
        break

    result = run_query(query)
    print("\n📊 Result:\n", result)