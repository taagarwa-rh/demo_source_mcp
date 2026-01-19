import pytest
from fastmcp import FastMCP


@pytest.fixture
def mcp() -> FastMCP:
    from demo_source_mcp.app import mcp

    return mcp


class TestMCP:
    async def test_mcp_config(self, mcp: FastMCP):
        """Test the MCP server configuration."""
        assert mcp.name == "demo_source_mcp"

    async def test_tool_registration(self, mcp: FastMCP):
        """Test tool registration."""
        tools = await mcp.get_tools()

        assert len(tools) == 2
        assert "search" in tools
        assert "get_content" in tools
