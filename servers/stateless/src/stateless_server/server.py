from mcp.server.fastmcp import FastMCP

from stateless_server.tools.calculator import calculate as _calculate
from stateless_server.tools.weather import get_weather as _get_weather

mcp = FastMCP("stateless-demo-server")


@mcp.tool()
def calculate(expression: str) -> float:
    """Evaluate a basic arithmetic expression (+, -, *, /, parentheses)."""
    return _calculate(expression)


@mcp.tool()
async def get_weather(city: str) -> str:
    """Look up current weather for a city name via Open-Meteo."""
    return await _get_weather(city)


def main() -> None:
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
