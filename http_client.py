import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.types import TextContent


async def main():
    async with (
        streamable_http_client("http://127.0.0.1:8000/mcp") as (read, write, *_),
        ClientSession(read, write) as session,
    ):
        await session.initialize()
        tools = await session.list_tools()
        print("Tools:", [t.name for t in tools.tools])

        result = await session.call_tool(
            "convert_currency",
            arguments={"amount": 20, "from_currency": "USD", "to_currency": "INR"},
        )
        content = result.content[0]
        if isinstance(content, TextContent):
            print("Result:", content.text)
        else:
            print("Result:", content)


asyncio.run(main())
