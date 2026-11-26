import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import TextContent

server_params = StdioServerParameters(command=sys.executable, args=["server.py"])


async def main():
    async with (
        stdio_client(server_params) as (read, write),
        ClientSession(read, write) as session,
    ):
        await session.initialize()
        tools = await session.list_tools()
        print("Tools:", [t.name for t in tools.tools])

        result = await session.call_tool(
            "convert_currency",
            arguments={"amount": 50, "from_currency": "EUR", "to_currency": "INR"},
        )
        content = result.content[0]
        if isinstance(content, TextContent):
            print("Result:", content.text)
        else:
            print("Result:", content)

asyncio.run(main())
