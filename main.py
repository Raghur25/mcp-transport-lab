import asyncio
import io
import json
import os
import sys
from typing import cast

from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp.types import TextContent, Tool
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam
from openai.types.chat.chat_completion_function_tool_param import (
    ChatCompletionFunctionToolParam,
)
from openai.types.chat.chat_completion_message_function_tool_call import (
    ChatCompletionMessageFunctionToolCall,
)

cast(io.TextIOWrapper, sys.stdout).reconfigure(encoding="utf-8")
load_dotenv()

BASE_URL = os.environ.get("OPENAI_BASE_URL")
API_KEY = os.environ.get("OPENAI_API_KEY")
MODEL = os.environ.get("QWEN_MODEL")
USER_PROMPT = "Convert 1 USD to INR for me."
MCP_URL = os.environ.get("MCP_URL", "http://127.0.0.1:8000/mcp")


def mcp_tool_to_openai_format(tool: Tool) -> ChatCompletionFunctionToolParam:
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description or "",
            "parameters": tool.input_schema,
        },
    }


async def main():
    llm = OpenAI(base_url=BASE_URL, api_key=API_KEY)

    async with (
        streamable_http_client(MCP_URL) as (read, write, *_),
        ClientSession(read, write) as session,
    ):
        await session.initialize()
        tools = [mcp_tool_to_openai_format(t) for t in (await session.list_tools()).tools]

        messages: list[ChatCompletionMessageParam] = [{"role": "user", "content": USER_PROMPT}]
        response = llm.chat.completions.create(model=MODEL, messages=messages, tools=tools)
        choice = response.choices[0].message

        if not choice.tool_calls:
            print("Direct answer:", choice.content)
            return

        messages.append(
            cast(
                ChatCompletionMessageParam,
                {
                    "role": "assistant",
                    "content": choice.content,
                    "tool_calls": [tc.model_dump() for tc in choice.tool_calls],
                },
            )
        )

        for call in choice.tool_calls:
            if not isinstance(call, ChatCompletionMessageFunctionToolCall):
                continue
            args = json.loads(call.function.arguments)
            print(f"Model wants to call: {call.function.name}({args})")
            result = await session.call_tool(call.function.name, arguments=args)
            content = result.content[0]
            text = content.text if isinstance(content, TextContent) else str(content)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": text})

        final = llm.chat.completions.create(model=MODEL, messages=messages)
        print("Final answer:", final.choices[0].message.content)


asyncio.run(main())
