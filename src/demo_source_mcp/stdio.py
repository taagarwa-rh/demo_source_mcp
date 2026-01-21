import logging

from fastmcp import FastMCP

from demo_source_mcp.app import search, get_content

logger = logging.getLogger(__name__)

mcp = FastMCP("demo_source_mcp")

mcp.add_tool(search)
mcp.add_tool(get_content)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(name)s - %(message)s")
    mcp.run()
