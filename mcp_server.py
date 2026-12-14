from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("shop-tools")
CART = Path(__file__).parent / "shop" / "cart.py"

@mcp.tool()
def read_cart() -> str:
    """Return the cart code."""
    return CART.read_text()

if __name__ == "__main__":
    mcp.run()