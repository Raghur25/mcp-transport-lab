import sys

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("Currency Server")


@mcp.tool()
def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """Converts an amount from one currency to another. Supports USD, EUR, INR."""
    rates = {"USD": 1, "EUR": 0.9, "INR": 83}
    amount_in_usd = amount / rates[from_currency]
    converted_amount = amount_in_usd * rates[to_currency]
    return f"{amount} {from_currency} = {converted_amount:.2f} {to_currency}"


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "http":
        mcp.run(transport="streamable-http", host="127.0.0.1", port=8000)
    else:
        mcp.run()  # stdio by default
