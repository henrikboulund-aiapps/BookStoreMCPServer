import asyncio

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent

# Connect to the FastMCP bookstore server running locally
MCP_SERVER_URL = "http://127.0.0.1:8000/mcp"


async def run_agent(user_query: str) -> str:
    # MultiServerMCPClient fetches the tool list from the MCP server
    async with MultiServerMCPClient(
        {
            "bookstore": {
                "url": MCP_SERVER_URL,
                "transport": "streamable_http",
            }
        }
    ) as client:
        tools = client.get_tools()

        # Use a local Ollama model that supports tool/function calling
        llm = ChatOllama(model="llama3.3")

        # create_react_agent wires the LLM and tools into a ReAct loop
        agent = create_react_agent(llm, tools)

        result = await agent.ainvoke(
            {"messages": [{"role": "user", "content": user_query}]}
        )

        return result["messages"][-1].content


if __name__ == "__main__":
    query = "List all books in the bookstore. Then search for any books by Robert."
    print(f"Query: {query}\n")
    answer = asyncio.run(run_agent(query))
    print(f"Answer: {answer}")